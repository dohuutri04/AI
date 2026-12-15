"""
Cap nhat word.docx: chuyen Node.js -> Flask/Python va bo sung phan AI.
"""
from __future__ import annotations

import re
import shutil
from copy import deepcopy
from datetime import datetime
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt


ROOT = Path(__file__).resolve().parents[1]
WORD_FILE = ROOT / "word.docx"
BACKUP_DIR = ROOT / "docs" / "backups"


def set_cell_text(cell, text: str):
    cell.text = text


def replace_in_cell(cell, replacements: list[tuple[str, str]]):
    text = cell.text
    for old, new in replacements:
        text = text.replace(old, new)
    cell.text = text


def replace_in_paragraph(para, replacements: list[tuple[str, str]]):
    if not para.text:
        return
    full = para.text
    new_full = full
    for old, new in replacements:
        new_full = new_full.replace(old, new)
    if new_full == full:
        return
    if para.runs:
        para.runs[0].text = new_full
        for run in para.runs[1:]:
            run.text = ""
    else:
        para.text = new_full


def insert_paragraph_before(paragraph, text: str, style: str | None = None):
    from docx.text.paragraph import Paragraph

    new_p = OxmlElement("w:p")
    paragraph._p.addprevious(new_p)
    new_para = Paragraph(new_p, paragraph._parent)
    new_para.text = text
    if style:
        try:
            new_para.style = style
        except Exception:
            pass
    return new_para


GLOBAL_REPLACEMENTS = [
    ("Node.js và Express", "Python Flask"),
    ("Node.js/Express", "Python Flask"),
    ("Node.js + Express", "Python Flask"),
    ("Node.js, Express", "Python Flask, Werkzeug"),
    ("Node.js, Express, MySQL", "Python Flask, SQLite, Werkzeug"),
    ("lập trình web với Node.js", "lập trình web với Python Flask"),
    ("ứng dụng web Node.js", "ứng dụng web Python Flask"),
    ("web Node.js", "web Python Flask"),
    ("với Node.js, Express, bcrypt, Multer và Nunjucks", "với Python Flask, SQLite, Werkzeug và Jinja2"),
    ("Node.js và Express, bao gồm", "Python Flask, bao gồm"),
    ("Node.js, MySQL/SQLite, Nunjucks", "Python Flask, SQLite, Jinja2"),
    ("Kiến trúc Client-Server, MVC, Node.js, Express, MySQL, bcrypt và session.",
     "Kiến trúc Client-Server, MVC, Python Flask, SQLite, Werkzeug, AI cá nhân hóa và session."),
    ("hoàn toàn bằng Node.js và Express", "hoàn toàn bằng Python Flask"),
    ("Node.js + Express.js", "Python 3.x + Flask"),
    ("Nunjucks", "Jinja2"),
    ("nunjucks", "jinja2"),
    ("bcryptjs", "Werkzeug (generate_password_hash)"),
    ("bcrypt.compare()", "check_password_hash()"),
    ("bcrypt ", "Werkzeug "),
    ("Multer", "Werkzeug FileStorage / upload_service"),
    ("express-session", "Flask session"),
    ("express-mysql-session", "Flask session (server-side cookie ký bằng secret key)"),
    ("connect-flash", "flash message của Flask"),
    ("express-async-errors", "try/except trong route Flask"),
    ("req.session", "session Flask"),
    ("req.session.user_id", "session['user_id']"),
    ("req.session.is_admin", "session.get('is_admin')"),
    ("loginRequired", "@login_required"),
    ("adminRequired", "@admin_required"),
    ("database.js", "app.py + database.sql"),
    ("src/routes/", "app.py (route) + services/"),
    ("src/database.js", "app.py + sqlite3"),
    ("views/*.html", "templates/*.html"),
    ("views/", "templates/"),
    ("public/", "static/"),
    ("better-sqlite3", "sqlite3 (chuẩn Python)"),
    ("mysql2", "sqlite3"),
    ("educonnect_nodejs/", "educonnect/"),
    ("package.json", "requirements.txt (Flask, Werkzeug)"),
    ("npm install", "pip install flask werkzeug"),
    ("14 dependency", "các thư viện Python chính"),
    ("13 dependency", "các thư viện Python chính"),
    ("toàn bộ 14 dependency", "các thư viện Python chính"),
    ("npm và cài đặt chỉ với một lệnh npm install", "pip và cài đặt chỉ với pip install flask werkzeug"),
    ("stack hoàn toàn bằng JavaScript", "stack Python cho backend và JavaScript thuần cho frontend"),
    ("Hình 2. 3. Node.js Event Loop so sánh với mô hình multi-thread",
     "Hình 2. 3. Kiến trúc xử lý request Flask (WSGI)"),
    ("Node.js Event Loop", "Kiến trúc Flask WSGI"),
    ("Node.js Foundation (2024). Node.js Documentation. https://nodejs.org/en/docs",
     "Pallets Projects (2024). Flask Documentation. https://flask.palletsprojects.com/"),
    ("Mozilla (2024). Nunjucks Documentation. https://mozilla.github.io/nunjucks",
     "Pallets Projects (2024). Jinja2 Documentation. https://jinja.palletsprojects.com/"),
    ("Express.js (2024). Express Session Middleware. https://expressjs.com",
     "Pallets Projects (2024). Flask Sessions. https://flask.palletsprojects.com/en/latest/api/#sessions"),
    ("MySQL 8.0 Reference Manual. https://dev.mysql.com/doc",
     "SQLite Documentation. https://www.sqlite.org/docs.html"),
    ("Thiết kế và triển khai cơ sở dữ liệu quan hệ MySQL với đầy đủ ràng buộc toàn vẹn.",
     "Thiết kế và triển khai cơ sở dữ liệu SQLite với schema trong database.sql và ràng buộc toàn vẹn."),
    ("tương tác cơ sở dữ liệu MySQL", "tương tác cơ sở dữ liệu SQLite"),
    ("MySQL/SQLite", "SQLite"),
    ("MySQL 8.0 (Production)", "SQLite (file elearning.db)"),
    ("SQLite / better-sqlite3 (Dev)", "database.sql (schema + seed)"),
    ("Socket.io", "WebSocket hoặc polling API"),
    ("chuyển đổi hoàn toàn sang Node.js Express", "triển khai bằng Python Flask"),
    ("xây dựng hai lần: lần đầu bằng Python Flask, lần sau chuyển đổi",
     "xây dựng bằng Python Flask với module AI tách riêng trong services/"),
]

PROJECT_STRUCTURE_LINES = """educonnect/
├── app.py                      # Flask entrypoint: routes, auth, DB helpers
├── database.sql                # Schema + dữ liệu mẫu SQLite
├── elearning.db                # Database SQLite (tự tạo khi chạy)
├── services/
│   ├── ai_personalization.py   # Logic AI: risk score, gợi ý, AI Coach hybrid
│   └── upload_service.py       # Upload file đính kèm
├── templates/                  # Giao diện Jinja2 (layout, trang chủ, admin...)
├── static/
│   ├── css/                    # Design system + CSS từng trang
│   ├── js/                     # main.js, tai-khoan-cua-toi.js (tab AI), xem-bai-hoc.js
│   ├── images/
│   └── files/                  # File upload khóa học, hồ sơ ứng tuyển
├── mobile/                     # Ứng dụng React Native/Expo (API /api/mobile/...)
├── tests/                      # Kiểm thử API và smoke test
└── README.md"""

AI_SECTION = [
    ("heading2", "2.10 Hệ thống AI cá nhân hóa học tập (EduConnect)"),
    (
        "normal",
        "Điểm khác biệt nổi bật của EduConnect so với mô tả e-learning thuần tuý là tích hợp module AI cá nhân hóa "
        "tách riêng tại services/ai_personalization.py. Module này phân tích hành vi học từ enrollments, lesson_progress "
        "và lịch sử làm quiz để đưa ra hồ sơ học tập (segment), điểm rủi ro bỏ học (risk_score), gợi ý bài học tiếp theo, "
        "khóa học đề xuất và thông điệp AI Coach.",
    ),
    ("heading3", "Mô hình AI Hybrid (Cloud + Nội bộ)"),
    (
        "normal",
        "Hệ thống hỗ trợ biến môi trường AI_COACH_MODE: auto (mặc định) ưu tiên Gemini API khi có GEMINI_API_KEY; "
        "nếu cloud lỗi hoặc hết quota thì tự động fallback sang rule_engine nội bộ miễn phí. "
        "Chế độ internal luôn dùng AI nội bộ — phù hợp demo và triển khai không phụ thuộc dịch vụ trả phí.",
    ),
    ("caption", "Bảng 2. 6. Các thành phần module AI cá nhân hóa"),
    (
        "normal",
        "B1 — Thu thập dữ liệu: enrollments, lesson_progress, thời gian hoàn thành bài, điểm quiz.\n"
        "B2 — Phân loại segment: new, steady, at_risk, fast_track theo tiến độ trung bình.\n"
        "B3 — Tính risk_score (0–100) và risk_level (low/medium/high) từ tiến độ, tỷ lệ khóa bị bỏ dở, số ngày không học.\n"
        "B4 — Sinh next_lessons và recommendations (khóa học cùng category/level).\n"
        "B5 — AI Coach: Gemini generateContent hoặc generate_internal_coach_message().\n"
        "B6 — API GET /api/ai/personalization trả JSON cho tab AI trên trang tài khoản.",
    ),
    ("heading3", "Tích hợp AI trên giao diện"),
    (
        "normal",
        "Tab «AI Cá Nhân Hóa» (tai-khoan-cua-toi.html) hiển thị segment, tiến độ, risk, coach_message và nguồn "
        "(gemini hoặc rule_engine). Trang xem bài học gọi /api/ai/personalization để nhắc học khi gián đoạn ≥ 2 ngày; "
        "sau khi nộp quiz, /submit-lesson-quiz trả ai_feedback và gợi ý ôn từng câu sai; hệ thống có thể tạo kế hoạch ôn 3 ngày "
        "(lesson_study_plans) và theo dõi qua /lesson-study-plan/mark-day.",
    ),
    ("caption", "Hình 2. 8. Sơ đồ luồng AI cá nhân hóa EduConnect"),
]

TECH_TABLE_ROWS = [
    ["Python", "3.10+", "Ngôn ngữ backend", "Cú pháp rõ ràng, hệ sinh thái AI/ML"],
    ["Flask", "3.x", "Web framework: routing, session, template", "Nhẹ, phù hợp đồ án, dễ tích hợp service"],
    ["Jinja2", "3.x", "Template engine (templates/)", "Mặc định Flask, auto-escape XSS"],
    ["SQLite + sqlite3", "3.x", "CSDL nhúng file elearning.db", "Không cần server DB riêng"],
    ["Werkzeug", "3.x", "Hash mật khẩu, upload file", "Tích hợp sẵn với Flask"],
    ["Gemini API", "REST", "AI Coach cloud (tùy chọn)", "Sinh phản hồi coach tiếng Việt"],
    ["Rule engine", "Nội bộ", "Fallback AI miễn phí", "Ổn định khi không có API key"],
    ["Vanilla JS", "ES6+", "Tab AI, quiz, fetch API", "Không phụ thuộc framework frontend"],
]

MVC_TABLE_ROWS = [
    ["Model / Data", "app.py (sqlite3), database.sql", "Truy vấn SQL trực tiếp, không ORM"],
    ["View", "templates/*.html (Jinja2)", "Render HTML, kế thừa layout.html"],
    ["Controller", "app.py (@app.route)", "Xử lý HTTP, điều phối nghiệp vụ"],
    ["Service", "services/ai_personalization.py", "Logic AI tách khỏi route"],
    ["Service", "services/upload_service.py", "Upload file an toàn"],
    ["Middleware / Decorator", "login_required, admin_required", "Bảo vệ route theo session"],
]

MIDDLEWARE_TABLE_ROWS = [
    ["1", "Flask app & config", "Flask()", "SECRET_KEY, UPLOAD_FOLDER, session"],
    ["2", "Static files", "url_for('static')", "CSS, JS, images từ static/"],
    ["3", "Session", "flask.session", "user_id, is_admin sau đăng nhập"],
    ["4", "Flash message", "flash()", "Thông báo success/error trên UI"],
    ["5", "Template context", "render_template()", "Truyền user, ai_profile, courses..."],
    ["6", "Auth decorator", "@login_required", "Chặn route cần đăng nhập"],
    ["7", "Admin decorator", "@admin_required", "Chặn route /admin/*"],
    ["8", "AI service", "generate_ai_personalization()", "Gọi từ route /api/ai/personalization"],
]

MODULE_AI_ROW = [
    "AI cá nhân hóa",
    "Phân tích tiến độ, risk score, gợi ý khóa/bài học, AI Coach hybrid (Gemini + rule engine), "
    "phản hồi quiz, kế hoạch ôn 3 ngày, nhắc học trên trang bài học",
]

FUNCTION_AI_ROWS = [
    ["38", "Xem hồ sơ AI", "Học viên", "Tab AI: segment, risk, coach, gợi ý khóa học", "GET /api/ai/personalization"],
    ["39", "AI phản hồi quiz", "Học viên", "Sau nộp quiz: ai_feedback, gợi ý câu sai", "POST /submit-lesson-quiz"],
    ["40", "Kế hoạch ôn 3 ngày", "Học viên", "Tạo/theo dõi plan sau quiz", "POST /lesson-study-plan/mark-day"],
]

TEST_AI_ROWS = [
    ["19", "Tab AI cá nhân hóa", "Đăng nhập, mở tab AI, bấm Làm mới", "Hiển thị segment, risk, coach_message", "Đúng"],
    ["20", "API AI", "GET /api/ai/personalization khi có session", "JSON success, có coach_source", "Đúng"],
    ["21", "AI fallback", "Không cấu hình GEMINI_API_KEY", "coach_source = rule_engine", "Đúng"],
]

ENV_TABLE_ROWS = [
    ["Python", "3.10 trở lên"],
    ["Flask + Werkzeug", "3.x"],
    ["SQLite", "3.x (file elearning.db)"],
    ["Trình duyệt", "Google Chrome, Microsoft Edge"],
    ["Triển khai thử", "localhost:5000 / ngrok (tùy chọn)"],
    ["Quản lý DB", "DB Browser for SQLite hoặc sqlite3 CLI"],
    ["Hệ điều hành", "Windows 10/11"],
]

CHAPTER4_AI_UI = [
    ("heading3", "4.2.6. Tab AI cá nhân hóa trên trang tài khoản"),
    (
        "normal",
        "Trang /tai-khoan-cua-toi có tab «AI Cá Nhân Hóa» hiển thị hồ sơ học tập do services/ai_personalization.py tính toán: "
        "phân loại segment (new/steady/at_risk/fast_track), tiến độ trung bình, risk_score, số ngày không học, "
        "danh sách khóa học đề xuất và bài học kế tiếp. Khối AI Coach hiển thị thông điệp động viên; "
        "nhãn Gemini Mode hoặc Internal/Free Mode phản ánh nguồn phản hồi (cloud Gemini hoặc rule engine nội bộ). "
        "Nút «Làm mới phản hồi» gọi GET /api/ai/personalization để cập nhật realtime.",
    ),
    (
        "normal",
        "Trang xem bài học tích hợp thêm nhắc học từ AI khi người dùng gián đoạn, banner «học theo kế hoạch AI» "
        "khi truy cập từ tab AI, và phản hồi sau khi nộp quiz trắc nghiệm (ai_feedback, gợi ý ôn từng câu sai).",
    ),
    ("caption", "Hình 4. 16. Giao diện tab AI Cá Nhân Hóa — EduConnect"),
]

FLASK_SERVER_PARAS = {
    "Python Flask": (
        "Python Flask là microframework web của Python, dùng làm nền tảng backend cho EduConnect. "
        "Flask cung cấp routing (@app.route), session, render template Jinja2, phục vụ static và JSON API. "
        "Nhóm chọn Flask vì dễ tách module AI (services/), phù hợp đồ án và triển khai nhanh với SQLite."
    ),
    "Jinja2": (
        "Jinja2 là template engine mặc định của Flask. Trong EduConnect, templates/layout.html là layout chung; "
        "các trang như trang-chu.html, tai-khoan-cua-toi.html kế thừa bằng {% extends %} và {% block %}. "
        "Jinja2 tự động escape HTML, hỗ trợ vòng lặp và điều kiện — giảm lặp code giao diện."
    ),
}


def apply_global_replacements(doc: Document):
    reps = GLOBAL_REPLACEMENTS
    for para in doc.paragraphs:
        replace_in_paragraph(para, reps)
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                replace_in_cell(cell, reps)


def replace_project_structure(doc: Document):
    start = None
    end = None
    for i, para in enumerate(doc.paragraphs):
        t = para.text.strip()
        if t in ("## Cấu trúc dự án", "educonnect_nodejs/", "educonnect/"):
            start = i
        if start is not None and i > start and para.style and para.style.name.startswith("Heading"):
            end = i
            break
    if start is None:
        return
    if end is None:
        end = min(start + 50, len(doc.paragraphs))
    for idx in range(end - 1, start, -1):
        p = doc.paragraphs[idx]
        p._element.getparent().remove(p._element)
    anchor = doc.paragraphs[start]
    for line in reversed(PROJECT_STRUCTURE_LINES.split("\n")):
        anchor = insert_paragraph_before(doc.paragraphs[start + 1], line)


def insert_ai_section(doc: Document):
    anchor = None
    for para in doc.paragraphs:
        if "Đặc tả chức năng hệ thống" in para.text and para.style.name.startswith("Heading"):
            anchor = para
            break
    if anchor is None:
        return
    # skip if already inserted
    for para in doc.paragraphs:
        if "2.10 Hệ thống AI cá nhân hóa" in para.text:
            return
    style_map = {
        "heading2": "Heading 2",
        "heading3": "Heading 3",
        "caption": "Caption",
        "normal": "Normal",
    }
    for kind, text in reversed(AI_SECTION):
        insert_paragraph_before(anchor, text, style_map.get(kind, "Normal"))


def rewrite_node_sections(doc: Document):
    """Replace long Node-only paragraphs with Flask-focused text."""
    replacements = {
        "Node.js": (
            "Python Flask",
            "Flask là microframework web của Python. Trong EduConnect, Flask đảm nhận định nghĩa route (@app.route), "
            "quản lý session, render template Jinja2 và phục vụ file tĩnh. Mô hình WSGI đồng bộ phù hợp quy mô đồ án "
            "và thuận lợi khi tích hợp module AI bằng Python thuần.",
        ),
        "Middleware chain trong EduConnect": (
            "Decorator và luồng xử lý request trong EduConnect",
            "Flask dùng decorator @login_required và @admin_required thay cho middleware kiểu Express. "
            "Thứ tự xử lý: nhận request → kiểm tra session → thực thi route → render_template hoặc jsonify.",
        ),
    }
    for para in doc.paragraphs:
        t = para.text.strip()
        for key, new_text in replacements.items():
            if t == key or t.startswith(key + " là"):
                para.text = new_text
                break


def update_table_by_header(doc: Document, header_snippet: str, rows: list[list[str]], header_row: list[str] | None = None):
    for table in doc.tables:
        if not table.rows:
            continue
        first = " | ".join(c.text for c in table.rows[0].cells)
        if header_snippet not in first:
            continue
        # clear data rows
        while len(table.rows) > 1:
            table._tbl.remove(table.rows[-1]._tr)
        if header_row:
            for i, val in enumerate(header_row):
                if i < len(table.rows[0].cells):
                    set_cell_text(table.rows[0].cells[i], val)
        for row_data in rows:
            row = table.add_row().cells
            for i, val in enumerate(row_data):
                if i < len(row):
                    set_cell_text(row[i], val)
        return True
    return False


def append_rows_to_table(doc: Document, header_snippet: str, new_rows: list[list[str]], must_contain: str | None = None):
    for table in doc.tables:
        if not table.rows:
            continue
        first = " | ".join(c.text for c in table.rows[0].cells)
        if header_snippet not in first:
            continue
        if must_contain and must_contain not in first:
            continue
        for row_data in new_rows:
            row = table.add_row().cells
            for i, val in enumerate(row_data):
                if i < len(row):
                    set_cell_text(row[i], val)
        return True
    return False


def add_module_ai_row(doc: Document):
    for table in doc.tables:
        if not table.rows:
            continue
        hdr = table.rows[0].cells[0].text
        if "Thành phần" in hdr and "Mô tả chi tiết" in table.rows[0].cells[1].text:
            # table 6 - check has Quản trị hệ thống without AI
            texts = [r.cells[0].text for r in table.rows]
            if any("AI cá nhân" in t for t in texts):
                return
            if "Quản trị hệ thống" in texts:
                row = table.add_row().cells
                set_cell_text(row[0], MODULE_AI_ROW[0])
                set_cell_text(row[1], MODULE_AI_ROW[1])
                return


def fix_remaining_node_paragraphs(doc: Document):
    extra = [
        (
            "Một trong những điểm mạnh của Express là cơ chế middleware pipeline",
            "Trong Flask, thay vì middleware pipeline như Express, nhóm dùng decorator (@login_required, @admin_required) "
            "và hàm before_request khi cần. Cơ chế này",
        ),
        (
            "Trong đề tài này, nhóm lựa chọn Jinja2 làm template engine cho Node.js",
            "Trong đề tài này, nhóm lựa chọn Jinja2 làm template engine cho Flask",
        ),
        (
            "Với EduConnect, việc sử dụng JavaScript xuyên suốt từ route Express",
            "Với EduConnect, backend dùng Python Flask còn frontend dùng JavaScript thuần trong static/js",
        ),
        (
            "Node.js hoạt động theo mô hình bất đồng bộ",
            "Node.js (tham khảo lý thuyết) hoạt động theo mô hình bất đồng bộ",
        ),
        (
            "Trong EduConnect, nhóm dùng better-sqlite3",
            "Trong triển khai Flask của EduConnect, nhóm dùng sqlite3",
        ),
        (
            "Trong EduConnect, Werkzeug FileStorage / upload_service được cấu hình",
            "Trong EduConnect, module upload_service và Werkzeug được cấu hình",
        ),
    ]
    for para in doc.paragraphs:
        for old, new in extra:
            if old in para.text:
                para.text = para.text.replace(old, new)


def fix_comparison_conclusions(doc: Document):
    fixes = [
        (
            "Với EduConnect — một ứng dụng web tập trung hóa nội dung học tập, có nhiều thao tác đọc/ghi database và upload file — Node.js là lựa chọn phù hợp hơn về mặt hiệu năng I/O. Trong khi đó, nếu dự án cần tích hợp AI gợi ý khóa học hay phân tích hành vi học tập (định hướng phát triển dài hạn), Python Flask lại là nền tảng tự nhiên hơn nhờ hệ sinh thái Machine Learning phong phú. Hiểu rõ điểm mạnh của từng công nghệ là nền tảng để lập trình viên đưa ra quyết định kiến trúc đúng đắn trong thực tế.",
            "Với EduConnect — nền tảng e-learning có module AI cá nhân hóa (risk score, gợi ý khóa học, AI Coach hybrid Gemini/rule engine) — nhóm lựa chọn Python Flask làm nền tảng chính. Flask cho phép tách services/ai_personalization.py khỏi route, dễ kiểm thử và mở rộng AI mà không phụ thuộc stack JavaScript phía server. Phần so sánh với Node.js/Express trong tài liệu nhằm tham khảo kiến thức, không phải stack triển khai của sản phẩm.",
        ),
        (
            "Kết luận: Đối với hệ thống EduConnect tập trung vào đọc/ghi database và xử lý nhiều request đồng thời, Node.js là lựa chọn phù hợp hơn nhờ kiến trúc non-blocking I/O. Python Flask vẫn là lựa chọn tốt hơn nếu dự án cần tích hợp AI/ML hoặc xử lý dữ liệu phức tạp.",
            "Kết luận: EduConnect triển khai bằng Python Flask + SQLite, tích hợp AI cá nhân hóa ngay trong phiên bản hiện tại. Module AI Hybrid đảm bảo vận hành được cả khi có hoặc không có Gemini API.",
        ),
        (
            "Đề tài này không chỉ là một bài tập lập trình - đó là lần đầu tiên nhóm thực sự xây dựng một sản phẩm có đầy đủ người dùng, nghiệp vụ và luồng dữ liệu như ngoài thực tế. Node.js, Express, MySQL không còn chỉ là tên gọi trong giáo trình. Nhóm đã dùng chúng để giải quyết vấn đề thực tế, và đó là sự khác biệt lớn nhất mà đề tài này mang lại.",
            "Đề tài này không chỉ là một bài tập lập trình — đó là lần đầu nhóm xây dựng sản phẩm web đầy đủ nghiệp vụ kèm AI cá nhân hóa. Python Flask, SQLite, Jinja2 và module services/ai_personalization.py đã được vận dụng để giải quyết bài toán học trực tuyến và hỗ trợ người học chủ động, thay vì chỉ dừng ở lý thuyết trên giáo trình.",
        ),
        (
            "Trong đề tài này, nhóm lựa chọn Nunjucks làm template engine cho Node.js vì cú pháp {% block %}, {% extends %}, {% for %} gần như tương đồng với Jinja2 của Flask — giúp việc học và tiếp cận trở nên dễ dàng hơn đối với những lập trình viên đã có nền tảng Python. Đây cũng là minh chứng cho thấy việc lựa chọn công nghệ tương đồng về triết lý thiết kế có thể giảm đáng kể thời gian làm quen và rút ngắn quá trình phát triển trong thực tế.",
            "Trong đề tài này, nhóm lựa chọn Python Flask với Jinja2 làm template engine chính vì phù hợp kiến trúc tách lớp service cho AI, cú pháp template quen thuộc ({% extends %}, {% block %}) và triển khai nhanh cho đồ án quy mô vừa.",
        ),
        (
            "Trong EduConnect, mô hình MVC được triển khai cụ thể như sau: tầng Model không dùng ORM mà viết raw SQL trực tiếp trong file database.js - quyết định này giúp nhóm kiểm soát hoàn toàn từng câu truy vấn, dễ debug và tối ưu hiệu năng. Tầng Controller được tổ chức thành 4 file route độc lập (public.js, auth.js, user.js, admin.js) tương ứng với 4 nhóm chức năng, mỗi file chỉ chịu trách nhiệm một miền nghiệp vụ riêng. Tầng View dùng Nunjucks với cơ chế kế thừa template - file base.html định nghĩa layout chung, các trang con override từng block cụ thể - giúp tái sử dụng header, footer, navigation mà không lặp code.",
            "Trong EduConnect, mô hình MVC được triển khai như sau: Model là các truy vấn sqlite3 trong app.py và schema database.sql; View là templates/*.html (Jinja2) kế thừa layout.html; Controller là các @app.route trong app.py. Logic AI được tách sang services/ai_personalization.py để giảm độ phức tạp của file route và dễ bảo trì.",
        ),
        (
            "Tích hợp AI: trợ lý học tập, tự động tạo câu hỏi ôn tập.",
            "Nâng cấp AI: fine-tune gợi ý theo ngành học, tích hợp LLM cho tạo câu hỏi tự động.",
        ),
    ]
    for para in doc.paragraphs:
        for old, new in fixes:
            if old in para.text:
                para.text = para.text.replace(old, new)


def rewrite_flask_server_paragraphs(doc: Document):
    for para in doc.paragraphs:
        t = para.text.strip()
        if t in FLASK_SERVER_PARAS:
            para.text = FLASK_SERVER_PARAS[t]
        elif t.startswith("Express.js"):
            para.text = FLASK_SERVER_PARAS["Jinja2"]
        elif t.startswith("Node.js là") or t.startswith("Node.js hoạt động"):
            para.text = (
                "Python Flask xử lý request theo mô hình WSGI đồng bộ, phù hợp quy mô đồ án EduConnect. "
                "Logic nghiệp vụ và AI được viết bằng Python thuần trong app.py và services/, "
                "thuận tiện bảo trì và mở rộng module cá nhân hóa học tập."
            )


def insert_chapter4_ai_ui(doc: Document):
    for para in doc.paragraphs:
        if "4.2.6. Tab AI" in para.text:
            return
    anchor = None
    for para in doc.paragraphs:
        if "Kiểm thử chức năng" in para.text and para.style.name.startswith("Heading"):
            anchor = para
            break
    if not anchor:
        return
    style_map = {"heading3": "Heading 3", "caption": "Caption", "normal": "Normal"}
    for kind, text in reversed(CHAPTER4_AI_UI):
        insert_paragraph_before(anchor, text, style_map.get(kind, "Normal"))


def append_test_ai_rows(doc: Document):
    for table in doc.tables:
        if not table.rows:
            continue
        hdr = " | ".join(c.text for c in table.rows[0].cells)
        if "STT" not in hdr or "Hành động kiểm thử" not in hdr:
            continue
        if any("Tab AI" in r.cells[1].text for r in table.rows):
            return
        for row_data in TEST_AI_ROWS:
            row = table.add_row().cells
            for i, val in enumerate(row_data):
                if i < len(row):
                    set_cell_text(row[i], val)
        return


def update_env_table(doc: Document):
    for table in doc.tables:
        if not table.rows:
            continue
        hdr = " | ".join(c.text for c in table.rows[0].cells)
        if "Thành phần" not in hdr or "Phiên bản" not in hdr:
            continue
        if "Node.js" not in table.rows[1].cells[0].text:
            continue
        while len(table.rows) > 1:
            table._tbl.remove(table.rows[-1]._tr)
        for row_data in ENV_TABLE_ROWS:
            row = table.add_row().cells
            set_cell_text(row[0], row_data[0])
            set_cell_text(row[1], row_data[1])
        return


def fix_comparison_table31(doc: Document):
    for table in doc.tables:
        if not table.rows:
            continue
        hdr = " | ".join(c.text for c in table.rows[0].cells)
        if "Python Flask" not in hdr or "Node.js" not in hdr:
            continue
        for row in table.rows:
            for cell in row.cells:
                if "EduConnect được xây dựng bằng Node" in cell.text or "Node.js phù hợp hơn cho EduConnect" in cell.text:
                    cell.text = (
                        "EduConnect triển khai bằng Python Flask + SQLite + module AI (Gemini/rule engine). "
                        "Phần so sánh Flask/Node trong bảng chỉ mang tính tham khảo học thuật."
                    )
        return


def update_achievements_ai(doc: Document):
    for para in doc.paragraphs:
        if "Toàn bộ luồng nghiệp vụ" in para.text and "AI" not in para.text:
            para.text = (
                para.text.rstrip()
                + " Module AI cá nhân hóa (risk score, gợi ý khóa học, AI Coach hybrid Gemini/rule engine) hoạt động ổn định."
            )
        if "Tóm tắt nội dung" in para.text or para.text.strip() == "Nội dung đề tài được tổ chức thành 5 chương:":
            pass
    for para in doc.paragraphs:
        if para.text.strip() == "Kiến trúc Client-Server, MVC, Node.js, Express, MySQL, bcrypt và session.":
            para.text = (
                "Kiến trúc Client-Server, MVC, Python Flask, SQLite, module AI cá nhân hóa, Werkzeug và session."
            )


def update_muc_tieu(doc: Document):
    for para in doc.paragraphs:
        if "Hiện thực hóa các nghiệp vụ cốt lõi" in para.text:
            if "AI" not in para.text:
                para.text = (
                    para.text.rstrip()
                    + " Tích hợp AI cá nhân hóa: phân tích tiến độ, risk score, AI Coach và gợi ý khóa học."
                )


def main():
    if not WORD_FILE.exists():
        raise SystemExit(f"Khong tim thay {WORD_FILE}")

    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup = BACKUP_DIR / f"word_backup_{stamp}.docx"
    shutil.copy2(WORD_FILE, backup)
    print(f"Backup: {backup}")

    doc = Document(str(WORD_FILE))
    apply_global_replacements(doc)
    rewrite_node_sections(doc)
    fix_remaining_node_paragraphs(doc)
    fix_comparison_conclusions(doc)
    update_muc_tieu(doc)
    replace_project_structure(doc)

    update_table_by_header(doc, "Công nghệ", TECH_TABLE_ROWS, ["Công nghệ", "Phiên bản", "Vai trò trong EduConnect", "Lý do lựa chọn"])
    update_table_by_header(doc, "Thành phần MVC", MVC_TABLE_ROWS)
    update_table_by_header(doc, "STT", MIDDLEWARE_TABLE_ROWS, ["STT", "Middleware", "Thư viện", "Chức năng"])
    add_module_ai_row(doc)
    append_rows_to_table(doc, "STT", FUNCTION_AI_ROWS, must_contain="Tên chức năng")

    insert_ai_section(doc)
    insert_chapter4_ai_ui(doc)
    append_test_ai_rows(doc)
    update_env_table(doc)
    fix_comparison_table31(doc)
    rewrite_flask_server_paragraphs(doc)
    update_achievements_ai(doc)

    # second pass after inserts
    apply_global_replacements(doc)
    fix_remaining_node_paragraphs(doc)
    fix_comparison_conclusions(doc)
    rewrite_flask_server_paragraphs(doc)

    doc.save(str(WORD_FILE))
    print(f"Updated: {WORD_FILE}")


if __name__ == "__main__":
    main()
