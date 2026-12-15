import os
import re
import sqlite3
import sys

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

import pyodbc
from services.db_adapter import DEFAULT_SQLITE_DB, load_db_config


TABLE_ORDER = [
    ("users", True),
    ("categories", True),
    ("courses", True),
    ("lessons", True),
    ("lesson_materials", True),
    ("lesson_exercises", True),
    ("enrollments", True),
    ("reviews", True),
    ("contacts", True),
    ("password_resets", True),
    ("wallet_transactions", True),
    ("delete_requests", True),
    ("deposit_requests", True),
    ("lesson_progress", False),
    ("lesson_study_plans", True),
    ("lesson_quiz_attempts", True),
    ("course_files", True),
    ("course_teachers", True),
    ("course_teacher_invitations", True),
    ("teacher_job_posts", True),
    ("teacher_applications", True),
    ("teacher_application_attachments", True),
    ("teacher_application_read_states", False),
    ("student_rank_history", True),
    ("user_evaluations", True),
    ("ai_notifications", True),
    ("course_prerequisites", True),
    ("training_programs", True),
    ("program_courses", True),
    ("course_interests", True),
    ("lesson_study_tracking", False),
    ("learner_monitoring_logs", True),
    ("user_home_settings", False),
    ("home_study_tasks", True),
    ("lesson_notes", False),
]


def _build_conn_str(cfg, database=None):
    db_name = database or cfg["database"]
    parts = [
        f"DRIVER={{{cfg['driver']}}}",
        f"SERVER={cfg['server']}",
        f"DATABASE={db_name}",
    ]
    if cfg["trusted_connection"]:
        parts.append("Trusted_Connection=yes")
    else:
        parts.append(f"UID={cfg['username']}")
        parts.append(f"PWD={cfg['password']}")
    if cfg["trust_server_certificate"]:
        parts.append("TrustServerCertificate=yes")
    return ";".join(parts) + ";"


def main():
    cfg = load_db_config()
    if cfg["backend"] != "mssql":
        cfg["backend"] = "mssql"
        cfg.setdefault("server", r".\SQLEXPRESS")
        cfg.setdefault("database", "EduConnect")
        cfg.setdefault("driver", "ODBC Driver 17 for SQL Server")
        cfg.setdefault("trusted_connection", True)
        cfg.setdefault("trust_server_certificate", True)

    # 1. Tạo database EduConnect nếu chưa có
    master_conn = pyodbc.connect(_build_conn_str(cfg, database="master"), autocommit=True)
    master_conn.cursor().execute(
        f"IF DB_ID(N'{cfg['database']}') IS NULL CREATE DATABASE [{cfg['database']}]"
    )
    master_conn.close()

    # 2. Chạy database_mssql.sql để tạo toàn bộ bảng
    mssql_conn = pyodbc.connect(_build_conn_str(cfg), autocommit=False)
    schema_path = os.path.join(ROOT_DIR, "database_mssql.sql")
    with open(schema_path, "r", encoding="utf-8") as f:
        schema_sql = f.read()

    filtered_lines = [
        ln for ln in schema_sql.splitlines()
        if not re.match(r"^\s*(IF\s+DB_ID|CREATE\s+DATABASE|USE\s+\[|BEGIN\s*$|END\s*$)", ln, re.IGNORECASE)
    ]
    cur = mssql_conn.cursor()
    for batch in re.split(r"(?im)^\s*GO\s*$", "\n".join(filtered_lines)):
        stmt = batch.strip()
        if stmt:
            cur.execute(stmt)
    mssql_conn.commit()
    # Đảm bảo cột original_price cho phép NULL hoặc giá trị mặc định khi migrate dữ liệu cũ
    try:
        cur.execute("ALTER TABLE dbo.courses ALTER COLUMN original_price FLOAT NULL")
        cur.execute("ALTER TABLE dbo.courses ALTER COLUMN price FLOAT NULL")
        mssql_conn.commit()
    except Exception:
        pass

    # 3. Copy dữ liệu từ elearning.db (SQLite) sang SQL Server
    if not os.path.exists(DEFAULT_SQLITE_DB):
        print("Không tìm thấy elearning.db, chỉ khởi tạo schema trống.")
        mssql_conn.close()
        return

    sq_conn = sqlite3.connect(DEFAULT_SQLITE_DB)
    sq_conn.row_factory = sqlite3.Row
    existing_sqlite_tables = {
        r[0] for r in sq_conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
    }

    migrated_counts = {}
    for table_name, has_identity in TABLE_ORDER:
        if table_name not in existing_sqlite_tables:
            continue
        existing_count = cur.execute(f"SELECT COUNT(*) FROM dbo.{table_name}").fetchone()[0]
        if existing_count > 0:
            migrated_counts[table_name] = f"skip (đã có {existing_count} dòng)"
            continue

        rows = sq_conn.execute(f"SELECT * FROM {table_name}").fetchall()
        if not rows:
            migrated_counts[table_name] = 0
            continue

        target_cols = {
            r[0]
            for r in cur.execute(
                "SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_NAME=?",
                (table_name,),
            ).fetchall()
        }
        cols = [c for c in rows[0].keys() if c in target_cols]
        col_list = ", ".join(f"[{c}]" for c in cols)
        placeholders = ", ".join(["?"] * len(cols))
        insert_sql = f"INSERT INTO dbo.{table_name} ({col_list}) VALUES ({placeholders})"

        seen_emails = set()
        seen_slugs = set()
        if has_identity:
            cur.execute(f"SET IDENTITY_INSERT dbo.{table_name} ON")
        inserted = 0
        skipped_fk = 0
        for r in rows:
            row_dict = {c: r[c] for c in cols}
            if table_name == "users" and "email" in row_dict and row_dict["email"]:
                low = str(row_dict["email"]).strip().lower()
                if low in seen_emails:
                    local, _, dom = str(row_dict["email"]).partition("@")
                    row_dict["email"] = f"{local}+dup{row_dict.get('id', 'x')}@{dom}" if dom else f"{local}_dup{row_dict.get('id', 'x')}"
                seen_emails.add(str(row_dict["email"]).strip().lower())
            if table_name in ("courses", "categories", "training_programs") and "slug" in row_dict and row_dict["slug"]:
                low_s = str(row_dict["slug"]).strip().lower()
                if low_s in seen_slugs:
                    row_dict["slug"] = f"{row_dict['slug']}-{row_dict.get('id', 'x')}"
                seen_slugs.add(str(row_dict["slug"]).strip().lower())
            if table_name == "courses":
                if row_dict.get("price") is None:
                    row_dict["price"] = 0.0
                if row_dict.get("original_price") is None:
                    row_dict["original_price"] = 0.0
            if "created_at" in row_dict and row_dict["created_at"] is None:
                row_dict["created_at"] = "2024-01-01 00:00:00"
            vals = [row_dict[c] for c in cols]
            try:
                cur.execute(insert_sql, tuple(vals))
                inserted += 1
            except pyodbc.IntegrityError as ie:
                if "547" in str(ie):
                    skipped_fk += 1
                else:
                    raise
        if has_identity:
            cur.execute(f"SET IDENTITY_INSERT dbo.{table_name} OFF")
        mssql_conn.commit()
        migrated_counts[table_name] = f"{inserted}" + (f" (bỏ qua {skipped_fk} orphan FK)" if skipped_fk else "")

    sq_conn.close()
    mssql_conn.close()
    print("MIGRATION_COMPLETED:")
    for tbl, cnt in migrated_counts.items():
        print(f"  - {tbl}: {cnt}")


if __name__ == "__main__":
    main()
