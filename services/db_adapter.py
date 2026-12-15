import json
import os
import re
import sqlite3
from datetime import date, datetime
from decimal import Decimal

try:
    import pyodbc
except ImportError:
    pyodbc = None


CONFIG_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "mssql_config.json")
DEFAULT_SQLITE_DB = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "elearning.db")


def _normalize_value(val):
    if isinstance(val, datetime):
        return val.strftime("%Y-%m-%d %H:%M:%S")
    if isinstance(val, date):
        return val.strftime("%Y-%m-%d")
    if isinstance(val, Decimal):
        return float(val)
    return val


class DictRow:
    """Row wrapper tương thích hoàn toàn với sqlite3.Row (truy cập theo key, index và dict(row))."""

    def __init__(self, columns, values):
        self._columns = list(columns)
        self._values = [_normalize_value(v) for v in values]
        self._map = {col: val for col, val in zip(self._columns, self._values)}

    def keys(self):
        return self._columns

    def __getitem__(self, key):
        if isinstance(key, (int, slice)):
            return self._values[key]
        return self._map[key]

    def get(self, key, default=None):
        return self._map.get(key, default)

    def __contains__(self, key):
        return key in self._map

    def __iter__(self):
        return iter(self._values)

    def __len__(self):
        return len(self._values)

    def __repr__(self):
        return f"DictRow({self._map})"


def load_db_config(db_path_override=None):
    """Xác định backend CSDL: ưu tiên SQLite nếu test truyền đường dẫn DB tạm."""
    if db_path_override and os.path.abspath(db_path_override) != os.path.abspath(DEFAULT_SQLITE_DB):
        return {"backend": "sqlite", "sqlite_path": db_path_override}

    env_backend = os.environ.get("DB_BACKEND", "").strip().lower()
    cfg = {}
    if os.path.exists(CONFIG_PATH):
        try:
            with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                cfg = json.load(f) or {}
        except Exception:
            cfg = {}

    backend = env_backend or str(cfg.get("backend", "sqlite")).strip().lower()
    if backend != "mssql":
        return {"backend": "sqlite", "sqlite_path": db_path_override or DEFAULT_SQLITE_DB}

    return {
        "backend": "mssql",
        "server": os.environ.get("MSSQL_SERVER", cfg.get("server", r".\SQLEXPRESS")),
        "database": os.environ.get("MSSQL_DATABASE", cfg.get("database", "EduConnect")),
        "driver": os.environ.get("MSSQL_DRIVER", cfg.get("driver", "ODBC Driver 17 for SQL Server")),
        "trusted_connection": os.environ.get("MSSQL_TRUSTED_CONNECTION", str(cfg.get("trusted_connection", True))).lower() in ("1", "true", "yes"),
        "trust_server_certificate": os.environ.get("MSSQL_TRUST_CERT", str(cfg.get("trust_server_certificate", True))).lower() in ("1", "true", "yes"),
        "username": os.environ.get("MSSQL_USER", cfg.get("username", "")),
        "password": os.environ.get("MSSQL_PASSWORD", cfg.get("password", "")),
    }


def _replace_double_quoted_literals(sql):
    """Chuyển "..." ngoài chuỗi '...' thành '...' cho chuẩn T-SQL."""
    out = []
    i = 0
    n = len(sql)
    in_single = False
    while i < n:
        ch = sql[i]
        if ch == "'":
            out.append(ch)
            if in_single and i + 1 < n and sql[i + 1] == "'":
                out.append("'")
                i += 2
                continue
            in_single = not in_single
            i += 1
        elif ch == '"' and not in_single:
            j = i + 1
            buf = []
            while j < n and sql[j] != '"':
                buf.append(sql[j])
                j += 1
            if j < n:
                inner = "".join(buf).replace("'", "''")
                out.append(f"N'{inner}'")
                i = j + 1
            else:
                out.append(ch)
                i += 1
        else:
            out.append(ch)
            i += 1
    return "".join(out)


def _replace_two_arg_max(sql):
    """Chuyển MAX(a, b) (2 tham số kiểu SQLite) thành (CASE WHEN a > b THEN a ELSE b END)."""
    pattern = re.compile(r"\bMAX\s*\(", re.IGNORECASE)
    pos = 0
    result = []
    while True:
        m = pattern.search(sql, pos)
        if not m:
            result.append(sql[pos:])
            break
        result.append(sql[pos:m.start()])
        start_args = m.end()
        depth = 1
        i = start_args
        comma_idx = None
        in_sq = False
        while i < len(sql) and depth > 0:
            c = sql[i]
            if c == "'":
                in_sq = not in_sq
            elif not in_sq:
                if c == "(":
                    depth += 1
                elif c == ")":
                    depth -= 1
                    if depth == 0:
                        break
                elif c == "," and depth == 1 and comma_idx is None:
                    comma_idx = i
            i += 1
        if depth == 0 and comma_idx is not None:
            arg1 = sql[start_args:comma_idx].strip()
            arg2 = sql[comma_idx + 1:i].strip()
            result.append(f"(CASE WHEN ({arg1}) > ({arg2}) THEN ({arg1}) ELSE ({arg2}) END)")
            pos = i + 1
        else:
            result.append(sql[m.start():start_args])
            pos = start_args
    return "".join(result)


def _convert_limit_offset(sql):
    """Chuyển LIMIT N [OFFSET M] sang TOP N hoặc OFFSET ... FETCH NEXT ... cho T-SQL (hỗ trợ cả subquery lồng nhau)."""
    # 1) Xử lý mọi `LIMIT N` nằm bên trong subquery (...) bằng bộ đếm ngoặc cân bằng
    limit_pat = re.compile(r"\s+LIMIT\s+(\d+)(?=\s*\))", re.IGNORECASE)
    while True:
        m = limit_pat.search(sql)
        if not m:
            break
        lim = int(m.group(1))
        # Tìm dấu '(' mở của subquery chứa LIMIT này
        pos = m.start()
        depth = 0
        in_sq = False
        open_idx = -1
        i = pos - 1
        while i >= 0:
            c = sql[i]
            if c == "'":
                in_sq = not in_sq
            elif not in_sq:
                if c == ")":
                    depth += 1
                elif c == "(":
                    if depth == 0:
                        open_idx = i
                        break
                    depth -= 1
            i -= 1
        if open_idx == -1:
            break
        sub_head = sql[open_idx + 1:m.start()]
        sub_head_top = re.sub(
            r"^\s*(SELECT(?:\s+DISTINCT)?)\s+",
            lambda sm: f"{sm.group(1)} TOP ({lim}) ",
            sub_head,
            count=1,
            flags=re.IGNORECASE,
        )
        sql = sql[:open_idx + 1] + sub_head_top + sql[m.end():]

    # 2) Trường hợp LIMIT N OFFSET M ở cuối câu lệnh chính
    m_off = re.search(r"\s+LIMIT\s+(\d+)\s+OFFSET\s+(\d+)\s*;?\s*$", sql, re.IGNORECASE)
    if m_off:
        lim = int(m_off.group(1))
        off = int(m_off.group(2))
        core = sql[:m_off.start()].rstrip()
        if not re.search(r"\bORDER\s+BY\b", core, re.IGNORECASE):
            core += " ORDER BY (SELECT NULL)"
        return f"{core} OFFSET {off} ROWS FETCH NEXT {lim} ROWS ONLY"

    # 3) Trường hợp LIMIT N ở cuối câu lệnh ngoài cùng
    m_lim = re.search(r"\s+LIMIT\s+(\d+)\s*;?\s*$", sql, re.IGNORECASE)
    if m_lim:
        lim = int(m_lim.group(1))
        core = sql[:m_lim.start()].rstrip()
        core = re.sub(
            r"^\s*(SELECT(?:\s+DISTINCT)?)\s+",
            lambda m: f"{m.group(1)} TOP ({lim}) ",
            core,
            count=1,
            flags=re.IGNORECASE,
        )
        return core
    return sql


def _translate_ddl_for_mssql(sql):
    stripped = sql.strip()
    # PRAGMA table_info(table)
    m_pragma = re.match(r"^PRAGMA\s+table_info\s*\(\s*(\w+)\s*\)\s*;?$", stripped, re.IGNORECASE)
    if m_pragma:
        tbl = m_pragma.group(1)
        return (
            f"SELECT ORDINAL_POSITION - 1 AS cid, COLUMN_NAME AS name "
            f"FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_NAME=N'{tbl}'"
        )

    # CREATE TABLE IF NOT EXISTS ...
    m_ct = re.match(r"^CREATE\s+TABLE\s+IF\s+NOT\s+EXISTS\s+(\w+)\s*\((.*)\)\s*;?$", stripped, re.IGNORECASE | re.DOTALL)
    if m_ct:
        tbl = m_ct.group(1)
        body = m_ct.group(2)
        body = re.sub(r"\bINTEGER\s+PRIMARY\s+KEY\s+AUTOINCREMENT\b", "INT IDENTITY(1,1) PRIMARY KEY", body, flags=re.IGNORECASE)
        body = re.sub(r"\bDATETIME\b", "DATETIME2", body, flags=re.IGNORECASE)
        body = re.sub(r"\bREAL\b", "FLOAT", body, flags=re.IGNORECASE)
        # Cột TEXT trong UNIQUE/PK cần NVARCHAR(255) thay vì MAX
        lines = []
        for line in body.split(","):
            if re.search(r"\b(PRIMARY\s+KEY|UNIQUE)\b", line, re.IGNORECASE):
                line = re.sub(r"\bTEXT\b", "NVARCHAR(255)", line, flags=re.IGNORECASE)
            else:
                line = re.sub(r"\bTEXT\b", "NVARCHAR(MAX)", line, flags=re.IGNORECASE)
            lines.append(line)
        body = ",".join(lines)
        body = re.sub(r"\bINTEGER\b", "INT", body, flags=re.IGNORECASE)
        body = _replace_double_quoted_literals(body)
        return f"IF OBJECT_ID(N'dbo.{tbl}', N'U') IS NULL CREATE TABLE dbo.{tbl} ({body})"

    # ALTER TABLE tbl ADD COLUMN col ...
    m_alt = re.match(r"^ALTER\s+TABLE\s+(\w+)\s+ADD\s+COLUMN\s+(\w+)\s+(.*)$", stripped, re.IGNORECASE | re.DOTALL)
    if m_alt:
        tbl, col, rest = m_alt.group(1), m_alt.group(2), m_alt.group(3)
        rest = re.sub(r"\bTEXT\b", "NVARCHAR(MAX)", rest, flags=re.IGNORECASE)
        rest = re.sub(r"\bDATETIME\b", "DATETIME2", rest, flags=re.IGNORECASE)
        rest = re.sub(r"\bREAL\b", "FLOAT", rest, flags=re.IGNORECASE)
        rest = re.sub(r"\bINTEGER\b", "INT", rest, flags=re.IGNORECASE)
        rest = _replace_double_quoted_literals(rest)
        return f"IF COL_LENGTH(N'dbo.{tbl}', N'{col}') IS NULL ALTER TABLE dbo.{tbl} ADD {col} {rest}"

    return None


def translate_sql_for_mssql(sql):
    """Chuyển đổi câu SQL phong cách SQLite sang T-SQL (SQL Server)."""
    ddl = _translate_ddl_for_mssql(sql)
    if ddl is not None:
        return ddl

    out = _replace_double_quoted_literals(sql)
    out = _replace_two_arg_max(out)

    # datetime('now', '-7 days')
    out = re.sub(
        r"datetime\s*\(\s*'now'\s*,\s*'(-?\d+)\s+days?'\s*\)",
        lambda m: f"DATEADD(DAY, {int(m.group(1))}, GETDATE())",
        out,
        flags=re.IGNORECASE,
    )
    # datetime(expr)
    out = re.sub(r"\bdatetime\s*\(", "TRY_CONVERT(DATETIME2, ", out, flags=re.IGNORECASE)
    # strftime('%Y-%m', col)
    out = re.sub(
        r"strftime\s*\(\s*'%Y-%m'\s*,\s*([^)]+)\)",
        lambda m: f"FORMAT({m.group(1).strip()}, 'yyyy-MM')",
        out,
        flags=re.IGNORECASE,
    )
    # substr(col, 1, 10)
    out = re.sub(
        r"substr\s*\(\s*([^,]+)\s*,\s*(\d+)\s*,\s*(\d+)\s*\)",
        lambda m: f"SUBSTRING(CONVERT(NVARCHAR(40), {m.group(1).strip()}, 120), {m.group(2)}, {m.group(3)})",
        out,
        flags=re.IGNORECASE,
    )
    # TRIM(col) -> LTRIM(RTRIM(ISNULL(col, '')))
    out = re.sub(
        r"\bTRIM\s*\(\s*([^)]+)\)",
        lambda m: f"LTRIM(RTRIM(ISNULL({m.group(1).strip()}, N'')))",
        out,
        flags=re.IGNORECASE,
    )

    # INSERT OR IGNORE -> TRY/CATCH bỏ qua lỗi trùng khóa 2627/2601
    m_ignore = re.match(r"^\s*INSERT\s+OR\s+IGNORE\s+INTO\s+(.*)$", out, re.IGNORECASE | re.DOTALL)
    if m_ignore:
        inner = m_ignore.group(1).strip().rstrip(";")
        return (
            "BEGIN TRY "
            f"INSERT INTO {inner}; "
            "END TRY "
            "BEGIN CATCH "
            "IF ERROR_NUMBER() NOT IN (2627, 2601) THROW; "
            "END CATCH"
        )

    # INSERT OR REPLACE INTO course_prerequisites (course_id, prerequisite_course_id, is_mandatory) VALUES (?,?,?)
    m_replace = re.match(
        r"^\s*INSERT\s+OR\s+REPLACE\s+INTO\s+(\w+)\s*\(([^)]+)\)\s*VALUES\s*\(([^)]+)\)\s*;?\s*$",
        out,
        re.IGNORECASE | re.DOTALL,
    )
    if m_replace:
        tbl = m_replace.group(1)
        cols = [c.strip() for c in m_replace.group(2).split(",")]
        vals = [v.strip() for v in m_replace.group(3).split(",")]
        if tbl == "course_prerequisites" and len(cols) == 3:
            return (
                f"MERGE dbo.course_prerequisites AS t "
                f"USING (SELECT {vals[0]} AS course_id, {vals[1]} AS prerequisite_course_id, {vals[2]} AS is_mandatory) AS s "
                f"ON (t.course_id = s.course_id AND t.prerequisite_course_id = s.prerequisite_course_id) "
                f"WHEN MATCHED THEN UPDATE SET is_mandatory = s.is_mandatory "
                f"WHEN NOT MATCHED THEN INSERT (course_id, prerequisite_course_id, is_mandatory) "
                f"VALUES (s.course_id, s.prerequisite_course_id, s.is_mandatory);"
            )

    # ON CONFLICT(...) DO UPDATE SET ...
    m_conflict = re.match(
        r"^\s*INSERT\s+INTO\s+(\w+)\s*\(([^)]+)\)\s*VALUES\s*\(([^)]+)\)\s*ON\s+CONFLICT\s*\(([^)]+)\)\s*DO\s+UPDATE\s+SET\s+(.*)$",
        out,
        re.IGNORECASE | re.DOTALL,
    )
    if m_conflict:
        tbl = m_conflict.group(1).strip()
        cols = [c.strip() for c in m_conflict.group(2).split(",")]
        vals = [v.strip() for v in m_conflict.group(3).split(",")]
        keys = [k.strip() for k in m_conflict.group(4).split(",")]
        updates = m_conflict.group(5).strip().rstrip(";")

        # Thay thế excluded.col bằng src.col và cột đích trong CASE/MAX thành target.col
        src_select = ", ".join(f"{v} AS {c}" for c, v in zip(cols, vals))
        on_cond = " AND ".join(f"target.{k} = src.{k}" for k in keys)
        updates_tsql = re.sub(r"\bexcluded\.(\w+)", r"src.\1", updates, flags=re.IGNORECASE)
        for c in cols:
            if c not in keys:
                updates_tsql = re.sub(
                    rf"(?<!src\.)(?<!target\.)\b{re.escape(c)}\b(?=\s*[>)=,])",
                    f"target.{c}",
                    updates_tsql,
                )
        insert_cols = ", ".join(cols)
        insert_vals = ", ".join(f"src.{c}" for c in cols)
        return (
            f"MERGE dbo.{tbl} AS target "
            f"USING (SELECT {src_select}) AS src "
            f"ON ({on_cond}) "
            f"WHEN MATCHED THEN UPDATE SET {updates_tsql} "
            f"WHEN NOT MATCHED THEN INSERT ({insert_cols}) VALUES ({insert_vals});"
        )

    out = _convert_limit_offset(out)
    return out


class DBCursor:
    """Wrapper thống nhất cho cursor của SQLite và pyodbc (SQL Server)."""

    def __init__(self, raw_cursor, backend, raw_conn):
        self._cur = raw_cursor
        self._backend = backend
        self._raw_conn = raw_conn
        self.lastrowid = getattr(raw_cursor, "lastrowid", None)

    def _wrap_row(self, row):
        if row is None:
            return None
        if self._backend == "sqlite":
            return row
        cols = [d[0] for d in (self._cur.description or [])]
        return DictRow(cols, list(row))

    def fetchone(self):
        return self._wrap_row(self._cur.fetchone())

    def fetchall(self):
        rows = self._cur.fetchall()
        if self._backend == "sqlite":
            return rows
        cols = [d[0] for d in (self._cur.description or [])]
        return [DictRow(cols, list(r)) for r in rows]

    def __iter__(self):
        return iter(self.fetchall())


class DBConnection:
    """Wrapper thống nhất cho connection của SQLite và pyodbc (SQL Server)."""

    def __init__(self, raw_conn, backend):
        self._conn = raw_conn
        self.backend = backend

    def execute(self, sql, params=()):
        if self.backend == "sqlite":
            cur = self._conn.execute(sql, params)
            return DBCursor(cur, "sqlite", self._conn)

        tsql = translate_sql_for_mssql(sql)
        cur = self._conn.cursor()
        param_tuple = tuple(params) if params is not None else ()
        cur.execute(tsql, param_tuple)
        wrapped = DBCursor(cur, "mssql", self._conn)
        # Nếu là INSERT thông thường, lấy SCOPE_IDENTITY() cho lastrowid
        if re.match(r"^\s*INSERT\s+INTO\b", tsql, re.IGNORECASE):
            try:
                id_cur = self._conn.cursor()
                id_cur.execute("SELECT CAST(SCOPE_IDENTITY() AS INT)")
                id_row = id_cur.fetchone()
                wrapped.lastrowid = int(id_row[0]) if id_row and id_row[0] is not None else None
            except Exception:
                wrapped.lastrowid = None
        return wrapped

    def executescript(self, sql_script):
        if self.backend == "sqlite":
            return self._conn.executescript(sql_script)
        cur = self._conn.cursor()
        for batch in re.split(r"(?im)^\s*GO\s*$", sql_script):
            stmt = batch.strip()
            if stmt:
                cur.execute(stmt)
        return cur

    def commit(self):
        self._conn.commit()

    def rollback(self):
        self._conn.rollback()

    def close(self):
        self._conn.close()


def open_db_connection(db_path_override=None):
    cfg = load_db_config(db_path_override=db_path_override)
    if cfg["backend"] == "mssql":
        if pyodbc is None:
            raise RuntimeError("Chưa cài đặt pyodbc. Chạy: pip install pyodbc")
        parts = [
            f"DRIVER={{{cfg['driver']}}}",
            f"SERVER={cfg['server']}",
            f"DATABASE={cfg['database']}",
        ]
        if cfg["trusted_connection"]:
            parts.append("Trusted_Connection=yes")
        else:
            parts.append(f"UID={cfg['username']}")
            parts.append(f"PWD={cfg['password']}")
        if cfg["trust_server_certificate"]:
            parts.append("TrustServerCertificate=yes")
        conn_str = ";".join(parts) + ";"
        raw = pyodbc.connect(conn_str, autocommit=False)
        return DBConnection(raw, "mssql")

    raw = sqlite3.connect(cfg["sqlite_path"])
    raw.row_factory = sqlite3.Row
    return DBConnection(raw, "sqlite")
