import json
from datetime import datetime, timedelta

# =============================================================================
# LEARNING ECOSYSTEM SERVICE
# -----------------------------------------------------------------------------
# Quản lý toàn bộ nghiệp vụ mở rộng của EduConnect:
# 1) Nâng hạng học viên (XP, Ranks, Upgrade)
# 2) Đánh giá người dùng (Độ tin cậy & Chất lượng)
# 3) Bảng xếp hạng người dùng (Leaderboard)
# 4) Theo dõi hoạt động, cảnh báo 3 lần & AI tự động block
# 5) Môn học cần học, tiên quyết, sắp xếp ưu tiên theo số lượng & quan tâm
# 6) Đề xuất chương trình đào tạo khác khi học xong hết
# 7) Bắt buộc xem tài liệu & video trước khi làm bài
# 8) Cơ chế giám sát người học (heartbeat, focus score, tab switch, idle)
# 9) Chức năng học tập khi về nhà (Home Study Mode, streak, tasks, synced notes)
# =============================================================================

RANKS = [
    {"key": "bronze", "name": "Đồng", "badge": "🥉", "min_xp": 0, "min_courses": 0, "min_reliability": 0, "color": "#b45309"},
    {"key": "silver", "name": "Bạc", "badge": "🥈", "min_xp": 250, "min_courses": 0, "min_reliability": 40, "color": "#64748b"},
    {"key": "gold", "name": "Vàng", "badge": "🥇", "min_xp": 700, "min_courses": 1, "min_reliability": 55, "color": "#d97706"},
    {"key": "platinum", "name": "Bạch Kim", "badge": "💠", "min_xp": 1400, "min_courses": 2, "min_reliability": 65, "color": "#0284c7"},
    {"key": "diamond", "name": "Kim Cương", "badge": "💎", "min_xp": 2500, "min_courses": 3, "min_reliability": 75, "color": "#7c3aed"},
    {"key": "master", "name": "Tinh Anh", "badge": "👑", "min_xp": 4000, "min_courses": 4, "min_reliability": 85, "color": "#dc2626"},
]
RANK_INDEX = {r["key"]: idx for idx, r in enumerate(RANKS)}


def parse_dt(value):
    if not value:
        return None
    if isinstance(value, datetime):
        return value
    text = str(value).strip()
    if not text:
        return None
    try:
        return datetime.fromisoformat(text.replace("Z", "+00:00"))
    except Exception:
        pass
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d"):
        try:
            return datetime.strptime(text, fmt)
        except Exception:
            continue
    return None


def _safe_add_column(conn, table, column_def):
    try:
        conn.execute(f"ALTER TABLE {table} ADD COLUMN {column_def}")
    except Exception:
        pass


def ensure_learning_ecosystem_tables(conn):
    """Khởi tạo các bảng và cột mở rộng một cách idempotent."""
    # Mở rộng bảng users
    _safe_add_column(conn, "users", "student_rank TEXT DEFAULT 'bronze'")
    _safe_add_column(conn, "users", "rank_points INTEGER DEFAULT 0")
    _safe_add_column(conn, "users", "bonus_xp INTEGER DEFAULT 0")
    _safe_add_column(conn, "users", "reliability_score REAL DEFAULT 80")
    _safe_add_column(conn, "users", "quality_score REAL DEFAULT 75")
    _safe_add_column(conn, "users", "is_blocked INTEGER DEFAULT 0")
    _safe_add_column(conn, "users", "blocked_reason TEXT DEFAULT ''")
    _safe_add_column(conn, "users", "blocked_at DATETIME DEFAULT NULL")
    _safe_add_column(conn, "users", "inactivity_warnings INTEGER DEFAULT 0")
    _safe_add_column(conn, "users", "last_activity_at DATETIME DEFAULT NULL")
    _safe_add_column(conn, "users", "last_warning_at DATETIME DEFAULT NULL")
    _safe_add_column(conn, "users", "active_program_id INTEGER DEFAULT NULL")

    # Mở rộng bảng courses
    _safe_add_column(conn, "courses", "interest_count INTEGER DEFAULT 0")
    _safe_add_column(conn, "courses", "is_locked INTEGER DEFAULT 0")

    # Bảng tiến độ bài học & quiz (đảm bảo tồn tại)
    conn.execute("""CREATE TABLE IF NOT EXISTS lesson_progress (
        user_id INTEGER,
        lesson_id INTEGER,
        completed_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (user_id, lesson_id)
    )""")
    conn.execute("""CREATE TABLE IF NOT EXISTS lesson_quiz_attempts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        lesson_id INTEGER NOT NULL,
        course_id INTEGER NOT NULL,
        total_questions INTEGER NOT NULL,
        correct_answers INTEGER NOT NULL,
        score_pct INTEGER NOT NULL,
        passed INTEGER DEFAULT 0,
        weak_points TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )""")
    conn.execute("""CREATE TABLE IF NOT EXISTS lesson_study_plans (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        lesson_id INTEGER NOT NULL,
        course_id INTEGER NOT NULL,
        score_pct INTEGER NOT NULL,
        plan_json TEXT NOT NULL,
        progress_json TEXT DEFAULT "[]",
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )""")

    # 1) Lịch sử nâng hạng học viên
    conn.execute("""CREATE TABLE IF NOT EXISTS student_rank_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        from_rank TEXT NOT NULL,
        to_rank TEXT NOT NULL,
        xp_at_upgrade INTEGER DEFAULT 0,
        note TEXT DEFAULT '',
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )""")

    # 2) Đánh giá người dùng (độ tin cậy, chất lượng) từ Admin/Giảng viên
    conn.execute("""CREATE TABLE IF NOT EXISTS user_evaluations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        evaluator_id INTEGER NOT NULL,
        reliability_rating INTEGER NOT NULL CHECK(reliability_rating BETWEEN 0 AND 100),
        quality_rating INTEGER NOT NULL CHECK(quality_rating BETWEEN 0 AND 100),
        comment TEXT DEFAULT '',
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id),
        FOREIGN KEY(evaluator_id) REFERENCES users(id)
    )""")

    # 3) Thông báo AI (cảnh báo không hoạt động 1/2/3, hủy môn, đơn xem xét, rank up, home reminder)
    conn.execute("""CREATE TABLE IF NOT EXISTS ai_notifications (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        notif_type TEXT NOT NULL,
        title TEXT NOT NULL,
        message TEXT NOT NULL,
        warning_step INTEGER DEFAULT 0,
        is_read INTEGER DEFAULT 0,
        action_url TEXT DEFAULT '',
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )""")
    _safe_add_column(conn, "ai_notifications", "action_url TEXT DEFAULT ''")

    # 4) Môn học tiên quyết
    conn.execute("""CREATE TABLE IF NOT EXISTS course_prerequisites (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        course_id INTEGER NOT NULL,
        prerequisite_course_id INTEGER NOT NULL,
        is_mandatory INTEGER DEFAULT 1,
        UNIQUE(course_id, prerequisite_course_id),
        FOREIGN KEY(course_id) REFERENCES courses(id),
        FOREIGN KEY(prerequisite_course_id) REFERENCES courses(id)
    )""")

    # 5) Chương trình đào tạo (để đề xuất chương trình khác khi học xong hết)
    conn.execute("""CREATE TABLE IF NOT EXISTS training_programs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        slug TEXT UNIQUE NOT NULL,
        description TEXT DEFAULT '',
        level TEXT DEFAULT 'beginner',
        career_outcome TEXT DEFAULT '',
        badge_icon TEXT DEFAULT '🎓',
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )""")
    conn.execute("""CREATE TABLE IF NOT EXISTS program_courses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        program_id INTEGER NOT NULL,
        course_id INTEGER NOT NULL,
        step_order INTEGER DEFAULT 1,
        is_required INTEGER DEFAULT 1,
        UNIQUE(program_id, course_id),
        FOREIGN KEY(program_id) REFERENCES training_programs(id),
        FOREIGN KEY(course_id) REFERENCES courses(id)
    )""")

    # 6) Quan tâm khóa học (ưu tiên theo số lượng & quan tâm)
    conn.execute("""CREATE TABLE IF NOT EXISTS course_interests (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        course_id INTEGER NOT NULL,
        interest_type TEXT DEFAULT 'bookmark',
        interest_score INTEGER DEFAULT 10,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        UNIQUE(user_id, course_id),
        FOREIGN KEY(user_id) REFERENCES users(id),
        FOREIGN KEY(course_id) REFERENCES courses(id)
    )""")

    # 7) Theo dõi xem tài liệu & video trước khi làm bài
    conn.execute("""CREATE TABLE IF NOT EXISTS lesson_study_tracking (
        user_id INTEGER NOT NULL,
        lesson_id INTEGER NOT NULL,
        video_watched INTEGER DEFAULT 0,
        video_progress_pct INTEGER DEFAULT 0,
        watch_seconds INTEGER DEFAULT 0,
        materials_viewed INTEGER DEFAULT 0,
        viewed_material_ids TEXT DEFAULT '[]',
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (user_id, lesson_id)
    )""")

    # 8) Cơ chế giám sát người học
    conn.execute("""CREATE TABLE IF NOT EXISTS learner_monitoring_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        course_id INTEGER DEFAULT NULL,
        lesson_id INTEGER DEFAULT NULL,
        event_type TEXT NOT NULL,
        severity TEXT DEFAULT 'info',
        details TEXT DEFAULT '',
        focus_delta INTEGER DEFAULT 0,
        duration_seconds INTEGER DEFAULT 0,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )""")

    # 9) Chức năng cho người dùng khi về nhà (Home Study Mode + Synced Notes)
    conn.execute("""CREATE TABLE IF NOT EXISTS user_home_settings (
        user_id INTEGER PRIMARY KEY,
        daily_goal_minutes INTEGER DEFAULT 45,
        preferred_study_time TEXT DEFAULT '20:00',
        home_reminder_enabled INTEGER DEFAULT 1,
        offline_mode_ready INTEGER DEFAULT 1,
        home_streak INTEGER DEFAULT 0,
        last_home_study_date TEXT DEFAULT NULL,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )""")
    conn.execute("""CREATE TABLE IF NOT EXISTS home_study_tasks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        course_id INTEGER DEFAULT NULL,
        lesson_id INTEGER DEFAULT NULL,
        title TEXT NOT NULL,
        task_type TEXT DEFAULT 'practice',
        is_completed INTEGER DEFAULT 0,
        study_minutes INTEGER DEFAULT 0,
        due_date TEXT DEFAULT NULL,
        completed_at DATETIME DEFAULT NULL,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )""")
    conn.execute("""CREATE TABLE IF NOT EXISTS lesson_notes (
        user_id INTEGER NOT NULL,
        lesson_id INTEGER NOT NULL,
        content TEXT DEFAULT '',
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (user_id, lesson_id)
    )""")
    conn.execute("""CREATE TABLE IF NOT EXISTS course_review_requests (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        course_id INTEGER NOT NULL,
        status TEXT DEFAULT 'awaiting_appeal',
        cancel_reason TEXT DEFAULT '',
        student_reason TEXT DEFAULT '',
        previous_progress INTEGER DEFAULT 0,
        reviewer_id INTEGER DEFAULT NULL,
        reviewer_note TEXT DEFAULT '',
        submitted_at DATETIME DEFAULT NULL,
        reviewed_at DATETIME DEFAULT NULL,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id),
        FOREIGN KEY(course_id) REFERENCES courses(id)
    )""")

    _seed_prerequisites_and_programs(conn)
    conn.commit()


def _seed_prerequisites_and_programs(conn):
    """Seed dữ liệu tiên quyết và chương trình đào tạo mặc định nếu chưa có."""
    existing_prereq = conn.execute("SELECT COUNT(*) FROM course_prerequisites").fetchone()[0]
    existing_courses = {
        r["id"] for r in conn.execute("SELECT id FROM courses").fetchall()
    }
    if existing_prereq == 0 and existing_courses:
        default_prereqs = [
            (2, 1, 1),  # SEO Thực Chiến cần Lập Trình Web cơ bản trước
            (4, 2, 1),  # Digital Marketing Tổng Thể cần SEO Thực Chiến trước
            (4, 6, 0),  # Digital Marketing khuyến nghị Kinh Doanh Online
        ]
        for cid, pid, mand in default_prereqs:
            if cid in existing_courses and pid in existing_courses and cid != pid:
                conn.execute(
                    "INSERT OR IGNORE INTO course_prerequisites (course_id, prerequisite_course_id, is_mandatory) VALUES (?,?,?)",
                    (cid, pid, mand),
                )

    existing_progs = conn.execute("SELECT COUNT(*) FROM training_programs").fetchone()[0]
    if existing_progs == 0 and existing_courses:
        programs = [
            (
                "Chương Trình Web & UI/UX Thực Chiến",
                "web-uiux-thuc-chien",
                "Làm chủ HTML/CSS/JS và tư duy thiết kế giao diện sản phẩm số.",
                "beginner",
                "Front-end / UI-UX Designer",
                "💻",
                [(1, 1, 1), (5, 2, 1)],
            ),
            (
                "Chương Trình Digital Marketing & SEO Toàn Diện",
                "digital-marketing-seo",
                "Lộ trình từ kinh doanh nền tảng đến SEO và chạy chiến dịch đa kênh.",
                "intermediate",
                "Digital Marketing Specialist",
                "📈",
                [(6, 1, 0), (2, 2, 1), (4, 3, 1)],
            ),
            (
                "Chương Trình Kinh Doanh Số & Affiliate",
                "kinh-doanh-affiliate",
                "Xây dựng gian hàng online và tạo thu nhập thụ động với Tiếp thị liên kết.",
                "beginner",
                "E-commerce & Affiliate Creator",
                "🚀",
                [(6, 1, 1), (3, 2, 1)],
            ),
            (
                "Chương Trình Tăng Trưởng Đa Kênh (Nâng Cao)",
                "tang-truong-da-kenh",
                "Kết hợp kỹ thuật Web, SEO, Affiliate và Marketing tổng thể để scale-up.",
                "advanced",
                "Growth Lead / Product Builder",
                "🏆",
                [(1, 1, 1), (2, 2, 1), (3, 3, 1), (4, 4, 1)],
            ),
        ]
        for title, slug, desc, level, outcome, icon, course_steps in programs:
            cur = conn.execute(
                "INSERT INTO training_programs (title, slug, description, level, career_outcome, badge_icon) VALUES (?,?,?,?,?,?)",
                (title, slug, desc, level, outcome, icon),
            )
            prog_id = cur.lastrowid
            for cid, step_order, req in course_steps:
                if cid in existing_courses:
                    conn.execute(
                        "INSERT OR IGNORE INTO program_courses (program_id, course_id, step_order, is_required) VALUES (?,?,?,?)",
                        (prog_id, cid, step_order, req),
                    )


def sync_enrollment_progress(conn, user_id, course_id):
    """Đồng bộ tiến độ % trong enrollments dựa trên lesson_progress."""
    total = conn.execute("SELECT COUNT(*) FROM lessons WHERE course_id=?", (course_id,)).fetchone()[0]
    done = conn.execute(
        "SELECT COUNT(*) FROM lesson_progress lp JOIN lessons l ON lp.lesson_id=l.id WHERE lp.user_id=? AND l.course_id=?",
        (user_id, course_id),
    ).fetchone()[0]
    pct = round((done / total) * 100) if total else 0
    conn.execute(
        "UPDATE enrollments SET progress=? WHERE user_id=? AND course_id=?",
        (pct, user_id, course_id),
    )
    return pct


def reset_single_course_progress(conn, user_id, course_id):
    """Xóa tiến độ học của 1 môn học cụ thể (giữ hoặc xóa enrollment tùy ngữ cảnh gọi)."""
    conn.execute(
        "DELETE FROM lesson_progress WHERE user_id=? AND lesson_id IN (SELECT id FROM lessons WHERE course_id=?)",
        (user_id, course_id),
    )
    conn.execute(
        "DELETE FROM lesson_study_tracking WHERE user_id=? AND lesson_id IN (SELECT id FROM lessons WHERE course_id=?)",
        (user_id, course_id),
    )
    conn.execute("DELETE FROM lesson_quiz_attempts WHERE user_id=? AND course_id=?", (user_id, course_id))
    conn.execute("DELETE FROM lesson_study_plans WHERE user_id=? AND course_id=?", (user_id, course_id))
    conn.execute("DELETE FROM home_study_tasks WHERE user_id=? AND course_id=?", (user_id, course_id))
    conn.execute("UPDATE enrollments SET progress=0 WHERE user_id=? AND course_id=?", (user_id, course_id))


def reset_learner_course_progress(conn, user_id):
    """Hủy toàn bộ đăng ký môn học và tiến độ học để học viên phải đăng ký lại và học lại từ đầu."""
    for tbl in (
        "lesson_progress",
        "lesson_study_tracking",
        "lesson_quiz_attempts",
        "lesson_study_plans",
        "home_study_tasks",
        "enrollments",
    ):
        conn.execute(f"DELETE FROM {tbl} WHERE user_id=?", (user_id,))
    conn.execute("UPDATE users SET bonus_xp=0, rank_points=0 WHERE id=?", (user_id,))


def get_user_course_review_map(conn, user_id):
    """Trả về map {course_id: yêu cầu xem xét mới nhất} của học viên."""
    rows = conn.execute(
        "SELECT rr.*, c.title as course_title, u.name as reviewer_name "
        "FROM course_review_requests rr "
        "JOIN courses c ON rr.course_id=c.id "
        "LEFT JOIN users u ON rr.reviewer_id=u.id "
        "WHERE rr.user_id=? ORDER BY rr.id ASC",
        (user_id,),
    ).fetchall()
    out = {}
    for r in rows:
        out[r["course_id"]] = dict(r)
    return out


def get_course_lock_for_user(conn, user_id, course_id):
    """Trả về thông tin môn bị hủy kết quả đang chờ học viên gửi xem xét / chờ giảng viên duyệt."""
    row = conn.execute(
        "SELECT rr.*, c.title as course_title "
        "FROM course_review_requests rr JOIN courses c ON rr.course_id=c.id "
        "WHERE rr.user_id=? AND rr.course_id=? AND rr.status IN ('awaiting_appeal', 'pending') "
        "ORDER BY rr.id DESC LIMIT 1",
        (user_id, course_id),
    ).fetchone()
    return dict(row) if row else None


def get_user_warning_history(conn, user_id, course_id=None):
    """Lấy lịch sử nhắc nhở AI (Lần 1..3, hủy môn, học bù) và log giám sát của học viên."""
    notif_rows = conn.execute(
        "SELECT id, notif_type, title, message, warning_step, created_at "
        "FROM ai_notifications "
        "WHERE user_id=? "
        "AND notif_type IN ('inactivity_warning', 'course_cancelled', 'course_review_decision', 'warning_recovered', 'inactivity_block') "
        "ORDER BY id ASC",
        (user_id,),
    ).fetchall()
    notifications = []
    for n in notif_rows:
        item = dict(n)
        item["created_at"] = str(item.get("created_at") or "")[:19]
        notifications.append(item)

    if course_id is not None:
        log_rows = conn.execute(
            "SELECT id, course_id, event_type, severity, details, created_at "
            "FROM learner_monitoring_logs "
            "WHERE user_id=? AND (course_id=? OR course_id IS NULL) "
            "ORDER BY id ASC",
            (user_id, course_id),
        ).fetchall()
    else:
        log_rows = conn.execute(
            "SELECT id, course_id, event_type, severity, details, created_at "
            "FROM learner_monitoring_logs WHERE user_id=? ORDER BY id ASC",
            (user_id,),
        ).fetchall()
    monitoring_logs = []
    for l in log_rows:
        item = dict(l)
        item["created_at"] = str(item.get("created_at") or "")[:19]
        monitoring_logs.append(item)

    return {
        "notifications": notifications,
        "monitoring_logs": monitoring_logs,
    }


def cancel_reminded_courses_for_inactivity(conn, user_id, inactivity_days):
    """
    Sau 3 lần nhắc nhở mà vẫn không học: KHÔNG cấm tài khoản, chỉ hủy kết quả môn học bị nhắc nhở
    và mở trạng thái để học viên ấn vào xem & điền lý do gửi giảng viên xem xét.
    """
    now_iso = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    incomplete = conn.execute(
        "SELECT e.course_id, COALESCE(e.progress, 0) as progress, c.title "
        "FROM enrollments e JOIN courses c ON e.course_id=c.id "
        "WHERE e.user_id=? AND COALESCE(e.progress, 0) < 100 "
        "ORDER BY e.enrolled_at DESC, e.id DESC",
        (user_id,),
    ).fetchall()
    if not incomplete:
        incomplete = conn.execute(
            "SELECT e.course_id, COALESCE(e.progress, 0) as progress, c.title "
            "FROM enrollments e JOIN courses c ON e.course_id=c.id "
            "WHERE e.user_id=? ORDER BY e.enrolled_at DESC, e.id DESC LIMIT 1",
            (user_id,),
        ).fetchall()

    cancelled = []
    for row in incomplete:
        cid = row["course_id"]
        title = row["title"]
        prev_prog = int(row["progress"] or 0)
        already = get_course_lock_for_user(conn, user_id, cid)
        if already:
            cancelled.append({"course_id": cid, "title": title, "review_id": already["id"]})
            continue
        reset_single_course_progress(conn, user_id, cid)
        cancel_reason = (
            f"Kết quả môn '{title}' đã bị hủy do không hoạt động ({inactivity_days} ngày) sau 3 lần thông báo nhắc nhở. "
            "Hãy bấm vào xem để điền lý do gửi giảng viên xem xét (nếu giảng viên duyệt sẽ được học lại; nếu không duyệt buộc phải đăng ký lại để học lại từ đầu)."
        )
        conn.execute(
            "INSERT INTO course_review_requests (user_id, course_id, status, cancel_reason, previous_progress) "
            "VALUES (?,?,?,?,?)",
            (user_id, cid, "awaiting_appeal", cancel_reason, prev_prog),
        )
        req_row = conn.execute(
            "SELECT id FROM course_review_requests WHERE user_id=? AND course_id=? ORDER BY id DESC LIMIT 1",
            (user_id, cid),
        ).fetchone()
        req_id = req_row["id"] if req_row else None
        conn.execute(
            "INSERT INTO ai_notifications (user_id, notif_type, title, message, warning_step, action_url) VALUES (?,?,?,?,?,?)",
            (
                user_id,
                "course_cancelled",
                f"⛔ Đã hủy kết quả môn học: {title}",
                cancel_reason,
                4,
                f"/xem-xet-mon-hoc/{cid}",
            ),
        )
        conn.execute(
            "INSERT INTO learner_monitoring_logs (user_id, course_id, event_type, severity, details, focus_delta) "
            "VALUES (?,?,?,?,?,?)",
            (user_id, cid, "course_result_cancelled", "critical", cancel_reason, -20),
        )
        cancelled.append({"course_id": cid, "title": title, "review_id": req_id})

    # Không cấm tài khoản đăng nhập: đặt lại chu kỳ cảnh báo để user vẫn vào gửi xem xét bình thường
    conn.execute(
        "UPDATE users SET is_blocked=0, blocked_reason='', blocked_at=NULL, inactivity_warnings=0, last_warning_at=? WHERE id=?",
        (now_iso, user_id),
    )
    compute_user_xp_and_rank(conn, user_id)
    compute_user_evaluation(conn, user_id)
    return cancelled


def submit_course_review_request(conn, user_id, course_id, student_reason):
    """Học viên bấm vào xem môn bị hủy kết quả và điền lý do gửi giảng viên xem xét."""
    reason = (student_reason or "").strip()
    if len(reason) < 5:
        return {"success": False, "message": "Vui lòng nhập lý do rõ ràng (tối thiểu 5 ký tự) để giảng viên xem xét."}

    req = get_course_lock_for_user(conn, user_id, course_id)
    if not req:
        return {"success": False, "message": "Môn học này hiện không có yêu cầu hủy kết quả cần xem xét."}

    now_iso = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn.execute(
        "UPDATE course_review_requests SET status='pending', student_reason=?, submitted_at=? WHERE id=?",
        (reason, now_iso, req["id"]),
    )
    touch_user_activity(conn, user_id, reset_warnings=False)
    conn.execute(
        "INSERT INTO learner_monitoring_logs (user_id, course_id, event_type, severity, details, focus_delta) "
        "VALUES (?,?,?,?,?,?)",
        (
            user_id,
            course_id,
            "course_review_submitted",
            "info",
            f"Học viên gửi đơn xem xét học lại môn '{req['course_title']}': {reason}",
            2,
        ),
    )
    student_row = conn.execute("SELECT name, email FROM users WHERE id=?", (user_id,)).fetchone()
    student_name = student_row["name"] if student_row else f"Học viên #{user_id}"
    student_email = student_row["email"] if student_row else ""

    conn.execute(
        "INSERT INTO ai_notifications (user_id, notif_type, title, message, warning_step, action_url) VALUES (?,?,?,?,0,?)",
        (
            user_id,
            "review_submitted",
            f"📩 Đã gửi yêu cầu xem xét môn: {req['course_title']}",
            "Đơn xem xét của bạn đã được chuyển tới giảng viên phụ trách. Nếu được duyệt bạn sẽ được học lại ngay; nếu không duyệt sẽ phải đăng ký lại từ đầu.",
            f"/xem-xet-mon-hoc/{course_id}",
        ),
    )

    # Gửi thông báo trực tiếp tới giảng viên phụ trách (và giáo viên đồng giảng dạy nếu có)
    teacher_ids = set()
    c_row = conn.execute("SELECT instructor_id FROM courses WHERE id=?", (course_id,)).fetchone()
    if c_row and c_row["instructor_id"]:
        teacher_ids.add(c_row["instructor_id"])
    try:
        co_rows = conn.execute(
            "SELECT teacher_id FROM course_teachers WHERE course_id=? AND status='active'",
            (course_id,),
        ).fetchall()
        for r in co_rows:
            if r["teacher_id"]:
                teacher_ids.add(r["teacher_id"])
    except Exception:
        pass

    for tid in teacher_ids:
        if tid == user_id:
            continue
        conn.execute(
            "INSERT INTO ai_notifications (user_id, notif_type, title, message, warning_step, action_url) VALUES (?,?,?,?,0,?)",
            (
                tid,
                "course_review_appeal_for_teacher",
                f"📩 Đơn xem xét học lại từ {student_name}: {req['course_title']}",
                f"Học viên {student_name} ({student_email}) vừa gửi đơn xin xem xét học lại môn '{req['course_title']}' sau khi bị hủy kết quả quá 3 lần nhắc nhở. Lý do: \"{reason}\". Hãy xem xét duyệt hoặc không duyệt.",
                f"/chinh-sua-khoa-hoc/{course_id}#review-requests-section",
            ),
        )

    conn.commit()
    updated = dict(conn.execute("SELECT * FROM course_review_requests WHERE id=?", (req["id"],)).fetchone())
    return {"success": True, "message": "Đã gửi lý do xem xét tới giảng viên!", "request": updated}


def decide_course_review_request(conn, req_id, reviewer_id, decision, reviewer_note=""):
    """Giảng viên/Admin duyệt (cho học lại) hoặc không duyệt (buộc đăng ký lại học từ đầu)."""
    req = conn.execute(
        "SELECT rr.*, c.title as course_title FROM course_review_requests rr "
        "JOIN courses c ON rr.course_id=c.id WHERE rr.id=?",
        (req_id,),
    ).fetchone()
    if not req:
        return {"success": False, "message": "Không tìm thấy yêu cầu xem xét."}
    if req["status"] not in ("pending", "awaiting_appeal"):
        return {"success": False, "message": "Yêu cầu xem xét này đã được xử lý trước đó."}

    now_iso = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    note = (reviewer_note or "").strip()
    uid = req["user_id"]
    cid = req["course_id"]
    course_title = req["course_title"]

    if decision == "approve":
        conn.execute(
            "UPDATE course_review_requests SET status='approved', reviewer_id=?, reviewer_note=?, reviewed_at=? WHERE id=?",
            (reviewer_id, note, now_iso, req_id),
        )
        # Đảm bảo giữ enrollment để học viên được học lại mà không cần đăng ký/mua lại
        has_enr = conn.execute("SELECT id FROM enrollments WHERE user_id=? AND course_id=?", (uid, cid)).fetchone()
        if not has_enr:
            conn.execute("INSERT INTO enrollments (user_id, course_id, progress) VALUES (?,?,0)", (uid, cid))
        touch_user_activity(conn, uid, reset_warnings=True, recovery_source=f"được giảng viên duyệt học lại môn {course_title}")
        conn.execute(
            "INSERT INTO learner_monitoring_logs (user_id, course_id, event_type, severity, details, focus_delta) "
            "VALUES (?,?,?,?,?,?)",
            (uid, cid, "course_review_approved", "info", f"Giảng viên duyệt cho học lại môn '{course_title}'. {note}".strip(), 10),
        )
        conn.execute(
            "INSERT INTO ai_notifications (user_id, notif_type, title, message, warning_step, action_url) VALUES (?,?,?,?,0,?)",
            (
                uid,
                "review_approved",
                f"✅ Giảng viên đã duyệt cho học lại: {course_title}",
                f"Yêu cầu xem xét của bạn đã được chấp thuận{(' (' + note + ')') if note else ''}. Bạn có thể vào học lại môn '{course_title}' ngay mà không cần đăng ký lại!",
                f"/xem-xet-mon-hoc/{cid}",
            ),
        )
        compute_user_evaluation(conn, uid)
        conn.commit()
        return {"success": True, "decision": "approved", "message": f"Đã duyệt cho học viên học lại môn '{course_title}'."}

    if decision == "reject":
        conn.execute(
            "UPDATE course_review_requests SET status='rejected', reviewer_id=?, reviewer_note=?, reviewed_at=? WHERE id=?",
            (reviewer_id, note, now_iso, req_id),
        )
        # Không duyệt -> xóa toàn bộ kết quả & đăng ký môn đó, buộc đăng ký lại từ đầu
        reset_single_course_progress(conn, uid, cid)
        conn.execute("DELETE FROM enrollments WHERE user_id=? AND course_id=?", (uid, cid))
        conn.execute(
            "INSERT INTO learner_monitoring_logs (user_id, course_id, event_type, severity, details, focus_delta) "
            "VALUES (?,?,?,?,?,?)",
            (uid, cid, "course_review_rejected", "warning", f"Không duyệt xem xét môn '{course_title}', buộc đăng ký lại từ đầu. {note}".strip(), -5),
        )
        conn.execute(
            "INSERT INTO ai_notifications (user_id, notif_type, title, message, warning_step, action_url) VALUES (?,?,?,?,0,?)",
            (
                uid,
                "review_rejected",
                f"❌ Không duyệt xem xét môn: {course_title}",
                f"Giảng viên không chấp thuận đơn xem xét{(' (' + note + ')') if note else ''}. Bạn buộc phải đăng ký lại khóa học '{course_title}' và học lại từ đầu.",
                f"/xem-xet-mon-hoc/{cid}",
            ),
        )
        compute_user_xp_and_rank(conn, uid)
        compute_user_evaluation(conn, uid)
        conn.commit()
        return {"success": True, "decision": "rejected", "message": f"Đã từ chối đơn xem xét. Học viên phải đăng ký lại môn '{course_title}' từ đầu."}

    return {"success": False, "message": "Quyết định không hợp lệ (chỉ hỗ trợ approve/reject)."}


def get_review_requests_for_manager(conn, course_id=None):
    """Lấy danh sách yêu cầu xem xét môn học bị hủy cho Giảng viên / Admin."""
    sql = (
        "SELECT rr.*, u.name as student_name, u.email as student_email, "
        "c.title as course_title, rv.name as reviewer_name "
        "FROM course_review_requests rr "
        "JOIN users u ON rr.user_id=u.id "
        "JOIN courses c ON rr.course_id=c.id "
        "LEFT JOIN users rv ON rr.reviewer_id=rv.id "
    )
    params = ()
    if course_id:
        sql += "WHERE rr.course_id=? "
        params = (course_id,)
    sql += (
        "ORDER BY CASE rr.status "
        "WHEN 'pending' THEN 0 WHEN 'awaiting_appeal' THEN 1 WHEN 'approved' THEN 2 ELSE 3 END, "
        "rr.id DESC LIMIT 50"
    )
    return [dict(r) for r in conn.execute(sql, params).fetchall()]


def get_pending_review_requests_for_teacher(conn, teacher_id):
    """Lấy danh sách đơn xem xét học lại đang chờ duyệt thuộc các khóa do giảng viên phụ trách."""
    try:
        rows = conn.execute(
            "SELECT rr.*, u.name as student_name, u.email as student_email, c.title as course_title "
            "FROM course_review_requests rr "
            "JOIN courses c ON rr.course_id=c.id "
            "JOIN users u ON rr.user_id=u.id "
            "WHERE rr.status='pending' AND ("
            "  c.instructor_id=? OR EXISTS ("
            "    SELECT 1 FROM course_teachers ct WHERE ct.course_id=c.id AND ct.teacher_id=? AND ct.status='active'"
            "  )"
            ") "
            "ORDER BY rr.submitted_at DESC, rr.id DESC",
            (teacher_id, teacher_id),
        ).fetchall()
    except Exception:
        rows = conn.execute(
            "SELECT rr.*, u.name as student_name, u.email as student_email, c.title as course_title "
            "FROM course_review_requests rr "
            "JOIN courses c ON rr.course_id=c.id "
            "JOIN users u ON rr.user_id=u.id "
            "WHERE rr.status='pending' AND c.instructor_id=? "
            "ORDER BY rr.submitted_at DESC, rr.id DESC",
            (teacher_id,),
        ).fetchall()
    return [dict(r) for r in rows]


def touch_user_activity(conn, user_id, reset_warnings=False, recovery_source=None):
    """Cập nhật thời gian hoạt động gần nhất và ghi nhận học bù gỡ cảnh báo nếu đang bị nhắc nhở."""
    now_iso = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    if reset_warnings:
        row = conn.execute(
            "SELECT is_blocked, inactivity_warnings FROM users WHERE id=?", (user_id,)
        ).fetchone()
        old_warn = int(row["inactivity_warnings"] or 0) if row else 0
        is_blocked = bool(row and row["is_blocked"])
        conn.execute(
            "UPDATE users SET last_activity_at=?, inactivity_warnings=0, last_warning_at=NULL WHERE id=?",
            (now_iso, user_id),
        )
        if not is_blocked and old_warn > 0:
            src_label = recovery_source or "hoạt động học tập"
            conn.execute(
                "INSERT INTO learner_monitoring_logs (user_id, event_type, severity, details, focus_delta) "
                "VALUES (?,?,?,?,?)",
                (
                    user_id,
                    "makeup_study_recovery",
                    "info",
                    f"Học viên đã học bù ({src_label}), cải thiện và gỡ {old_warn}/3 cảnh báo nhắc nhở.",
                    min(15, old_warn * 5),
                ),
            )
            conn.execute(
                "INSERT INTO ai_notifications (user_id, notif_type, title, message, warning_step) VALUES (?,?,?,?,0)",
                (
                    user_id,
                    "warning_recovered",
                    "✅ Học bù thành công — Đã gỡ cảnh báo nhắc nhở",
                    f"Bạn đã học bù ({src_label}) và cải thiện thành công {old_warn}/3 lần nhắc nhở trước đó. Độ tin cậy và điểm tập trung đã được nâng lên!",
                ),
            )
            compute_user_evaluation(conn, user_id)
            return {"recovered": True, "cleared_warnings": old_warn}
    else:
        conn.execute("UPDATE users SET last_activity_at=? WHERE id=?", (now_iso, user_id))
    return {"recovered": False, "cleared_warnings": 0}


def get_rank_meta(rank_key):
    for r in RANKS:
        if r["key"] == rank_key:
            return r
    return RANKS[0]


def get_user_monitoring_summary(conn, user_id):
    """Tổng hợp dữ liệu giám sát học viên."""
    rows = conn.execute(
        "SELECT event_type, severity, focus_delta, duration_seconds, details, created_at "
        "FROM learner_monitoring_logs WHERE user_id=? ORDER BY id DESC LIMIT 50",
        (user_id,),
    ).fetchall()
    totals = conn.execute(
        "SELECT COALESCE(SUM(duration_seconds), 0) as total_sec, "
        "COALESCE(SUM(CASE WHEN event_type='tab_switch' THEN 1 ELSE 0 END), 0) as tab_switches, "
        "COALESCE(SUM(CASE WHEN event_type='idle_timeout' THEN 1 ELSE 0 END), 0) as idle_events, "
        "COALESCE(SUM(CASE WHEN event_type='rapid_submit' THEN 1 ELSE 0 END), 0) as rapid_submits, "
        "COALESCE(SUM(focus_delta), 0) as focus_delta_sum "
        "FROM learner_monitoring_logs WHERE user_id=?",
        (user_id,),
    ).fetchone()
    focus_score = max(0, min(100, 100 + int(totals["focus_delta_sum"] or 0)))
    total_minutes = round(int(totals["total_sec"] or 0) / 60, 1)
    tab_switches = int(totals["tab_switches"] or 0)
    idle_events = int(totals["idle_events"] or 0)
    rapid_submits = int(totals["rapid_submits"] or 0)

    user_row = conn.execute(
        "SELECT is_blocked, inactivity_warnings FROM users WHERE id=?", (user_id,)
    ).fetchone()
    is_blocked = bool(user_row and user_row["is_blocked"])
    warnings = int(user_row["inactivity_warnings"] or 0) if user_row else 0

    if is_blocked:
        status = "blocked"
        status_label = "Đã bị AI khóa"
    elif warnings >= 2 or focus_score < 60:
        status = "warning"
        status_label = "Cần chú ý kỷ luật"
    elif warnings == 1 or tab_switches >= 3:
        status = "attention"
        status_label = "Có nhắc nhở nhẹ"
    else:
        status = "normal"
        status_label = "Học tập nghiêm túc"

    return {
        "focus_score": focus_score,
        "total_study_minutes": total_minutes,
        "tab_switch_count": tab_switches,
        "idle_count": idle_events,
        "rapid_submit_count": rapid_submits,
        "status": status,
        "status_label": status_label,
        "recent_logs": [dict(r) for r in rows[:10]],
    }


def compute_user_evaluation(conn, user_id):
    """Tính điểm Độ tin cậy (reliability_score) và Chất lượng (quality_score)."""
    user = conn.execute(
        "SELECT id, is_blocked, inactivity_warnings, last_activity_at, created_at FROM users WHERE id=?",
        (user_id,),
    ).fetchone()
    if not user:
        return {"reliability_score": 0, "quality_score": 0, "tier_label": "Chưa xác định"}

    enrolled = conn.execute("SELECT progress FROM enrollments WHERE user_id=?", (user_id,)).fetchall()
    total_enrolled = len(enrolled)
    completed_courses = sum(1 for r in enrolled if int(r["progress"] or 0) >= 100)
    avg_progress = (sum(int(r["progress"] or 0) for r in enrolled) / total_enrolled) if total_enrolled else 0

    quiz_row = conn.execute(
        "SELECT COUNT(*) as attempts, "
        "COALESCE(AVG(score_pct), 0) as avg_score, "
        "COALESCE(SUM(passed), 0) as passed_count "
        "FROM lesson_quiz_attempts WHERE user_id=?",
        (user_id,),
    ).fetchone()
    attempts = int(quiz_row["attempts"] or 0)
    avg_quiz = float(quiz_row["avg_score"] or 0)
    pass_rate = (int(quiz_row["passed_count"] or 0) / attempts * 100) if attempts else 0

    # Tỉ lệ hoàn thành bài học sau khi xem đủ tài liệu/video
    tracked_count = conn.execute(
        "SELECT COUNT(*) FROM lesson_study_tracking WHERE user_id=? AND (video_watched=1 OR materials_viewed=1)",
        (user_id,),
    ).fetchone()[0]

    home_row = conn.execute("SELECT home_streak FROM user_home_settings WHERE user_id=?", (user_id,)).fetchone()
    home_streak = int(home_row["home_streak"] or 0) if home_row else 0

    mon = get_user_monitoring_summary(conn, user_id)
    warnings = int(user["inactivity_warnings"] or 0)

    # Độ tin cậy (0-100)
    rel = 75.0
    if total_enrolled > 0:
        rel += (completed_courses / total_enrolled) * 15.0
    rel += min(8.0, tracked_count * 2.0)
    rel += min(7.0, home_streak * 1.5)
    rel -= warnings * 10.0
    rel -= min(20.0, mon["tab_switch_count"] * 2.5 + mon["rapid_submit_count"] * 5.0)
    if user["is_blocked"]:
        rel -= 25.0

    # Chất lượng (0-100)
    if attempts > 0:
        qual = avg_quiz * 0.55 + pass_rate * 0.25 + min(20.0, avg_progress * 0.2)
    else:
        qual = 65.0 + min(25.0, avg_progress * 0.25)
    if tracked_count > 0:
        qual += min(10.0, tracked_count * 2.0)

    # Kết hợp đánh giá thủ công từ Admin/Giảng viên nếu có
    manual_rows = conn.execute(
        "SELECT e.reliability_rating, e.quality_rating, e.comment, e.created_at, u.name as evaluator_name "
        "FROM user_evaluations e LEFT JOIN users u ON e.evaluator_id=u.id "
        "WHERE e.user_id=? ORDER BY e.id DESC LIMIT 10",
        (user_id,),
    ).fetchall()
    if manual_rows:
        m_rel = sum(int(r["reliability_rating"]) for r in manual_rows) / len(manual_rows)
        m_qual = sum(int(r["quality_rating"]) for r in manual_rows) / len(manual_rows)
        rel = rel * 0.65 + m_rel * 0.35
        qual = qual * 0.65 + m_qual * 0.35

    reliability_score = round(max(0, min(100, rel)), 1)
    quality_score = round(max(0, min(100, qual)), 1)

    conn.execute(
        "UPDATE users SET reliability_score=?, quality_score=? WHERE id=?",
        (reliability_score, quality_score, user_id),
    )

    overall = (reliability_score + quality_score) / 2
    if overall >= 85:
        tier_label = "Xuất sắc · Tin cậy cao"
    elif overall >= 70:
        tier_label = "Tốt · Ổn định"
    elif overall >= 50:
        tier_label = "Trung bình · Cần cải thiện"
    else:
        tier_label = "Cảnh báo · Độ tin cậy thấp"

    return {
        "reliability_score": reliability_score,
        "quality_score": quality_score,
        "overall_score": round(overall, 1),
        "tier_label": tier_label,
        "quiz_attempts": attempts,
        "avg_quiz_score": round(avg_quiz, 1),
        "pass_rate": round(pass_rate, 1),
        "home_streak": home_streak,
        "focus_score": mon["focus_score"],
        "manual_reviews": [dict(r) for r in manual_rows],
    }


def compute_user_xp_and_rank(conn, user_id):
    """Tính XP, hạng hiện tại và hạng đủ điều kiện nâng cấp."""
    user = conn.execute(
        "SELECT id, student_rank, bonus_xp FROM users WHERE id=?", (user_id,)
    ).fetchone()
    if not user:
        return None

    lessons_done = conn.execute("SELECT COUNT(*) FROM lesson_progress WHERE user_id=?", (user_id,)).fetchone()[0]
    passed_quizzes = conn.execute(
        "SELECT COUNT(DISTINCT lesson_id) FROM lesson_quiz_attempts WHERE user_id=? AND passed=1",
        (user_id,),
    ).fetchone()[0]
    best_quiz_sum = conn.execute(
        "SELECT COALESCE(SUM(best_s), 0) FROM (SELECT MAX(score_pct) as best_s FROM lesson_quiz_attempts WHERE user_id=? GROUP BY lesson_id) AS t",
        (user_id,),
    ).fetchone()[0]
    completed_courses = conn.execute(
        "SELECT COUNT(*) FROM enrollments WHERE user_id=? AND progress>=100", (user_id,)
    ).fetchone()[0]
    home_done = conn.execute(
        "SELECT COUNT(*) FROM home_study_tasks WHERE user_id=? AND is_completed=1", (user_id,)
    ).fetchone()[0]
    mon = get_user_monitoring_summary(conn, user_id)
    eval_data = compute_user_evaluation(conn, user_id)

    xp = (
        int(lessons_done) * 50
        + int(passed_quizzes) * 40
        + round(float(best_quiz_sum or 0) * 0.5)
        + int(completed_courses) * 200
        + int(home_done) * 30
        + min(300, int(mon["total_study_minutes"] * 2))
        + int(user["bonus_xp"] or 0)
    )
    conn.execute("UPDATE users SET rank_points=? WHERE id=?", (xp, user_id))

    current_key = user["student_rank"] or "bronze"
    if current_key not in RANK_INDEX:
        current_key = "bronze"
    current_meta = get_rank_meta(current_key)
    current_idx = RANK_INDEX[current_key]

    eligible_meta = RANKS[0]
    for r in RANKS:
        if (
            xp >= r["min_xp"]
            and completed_courses >= r["min_courses"]
            and eval_data["reliability_score"] >= r["min_reliability"]
        ):
            eligible_meta = r

    eligible_idx = RANK_INDEX[eligible_meta["key"]]
    can_upgrade = eligible_idx > current_idx
    next_meta = RANKS[current_idx + 1] if current_idx + 1 < len(RANKS) else None

    if next_meta:
        span = max(1, next_meta["min_xp"] - current_meta["min_xp"])
        progress_pct = max(0, min(100, round(((xp - current_meta["min_xp"]) / span) * 100)))
    else:
        progress_pct = 100

    history_rows = conn.execute(
        "SELECT from_rank, to_rank, xp_at_upgrade, note, created_at "
        "FROM student_rank_history WHERE user_id=? ORDER BY id DESC LIMIT 10",
        (user_id,),
    ).fetchall()

    return {
        "xp": xp,
        "completed_courses": int(completed_courses),
        "lessons_done": int(lessons_done),
        "current_rank": current_meta,
        "eligible_rank": eligible_meta,
        "can_upgrade": can_upgrade,
        "next_rank": next_meta,
        "progress_to_next_pct": progress_pct,
        "reliability_score": eval_data["reliability_score"],
        "quality_score": eval_data["quality_score"],
        "all_ranks": RANKS,
        "history": [dict(h) for h in history_rows],
    }


def upgrade_student_rank(conn, user_id, note="Học viên chủ động nâng hạng"):
    """Thực hiện nâng hạng học viên nếu đủ điều kiện."""
    info = compute_user_xp_and_rank(conn, user_id)
    if not info:
        return {"success": False, "message": "Không tìm thấy học viên."}
    if not info["can_upgrade"]:
        nxt = info["next_rank"]
        if not nxt:
            return {"success": False, "message": "Bạn đã đạt hạng cao nhất Tinh Anh!"}
        return {
            "success": False,
            "message": (
                f"Chưa đủ điều kiện lên hạng {nxt['name']}. "
                f"Cần: {nxt['min_xp']} XP (hiện {info['xp']}), "
                f"{nxt['min_courses']} khóa hoàn thành (hiện {info['completed_courses']}), "
                f"độ tin cậy ≥ {nxt['min_reliability']} (hiện {info['reliability_score']})."
            ),
            "rank_info": info,
        }

    from_meta = info["current_rank"]
    to_meta = info["eligible_rank"]
    conn.execute("UPDATE users SET student_rank=? WHERE id=?", (to_meta["key"], user_id))
    conn.execute(
        "INSERT INTO student_rank_history (user_id, from_rank, to_rank, xp_at_upgrade, note) VALUES (?,?,?,?,?)",
        (user_id, from_meta["key"], to_meta["key"], info["xp"], note),
    )
    conn.execute(
        "INSERT INTO ai_notifications (user_id, notif_type, title, message, warning_step) VALUES (?,?,?,?,0)",
        (
            user_id,
            "rank_up",
            f"{to_meta['badge']} Chúc mừng nâng hạng {to_meta['name']}!",
            f"Bạn đã được nâng từ hạng {from_meta['name']} lên hạng {to_meta['name']} với {info['xp']} XP.",
        ),
    )
    conn.commit()
    updated = compute_user_xp_and_rank(conn, user_id)
    return {
        "success": True,
        "message": f"Chúc mừng! Bạn đã nâng hạng lên {to_meta['badge']} {to_meta['name']}!",
        "rank_info": updated,
    }


def get_leaderboard(conn, sort_by="total_score", limit=50):
    """Xây dựng bảng xếp hạng học viên (loại bỏ admin)."""
    users = conn.execute(
        "SELECT id, name, email, student_rank, rank_points, reliability_score, quality_score, is_blocked, created_at "
        "FROM users WHERE is_admin=0"
    ).fetchall()

    board = []
    for u in users:
        uid = u["id"]
        eval_data = compute_user_evaluation(conn, uid)
        rank_info = compute_user_xp_and_rank(conn, uid)
        xp = int(rank_info["xp"]) if rank_info else int(u["rank_points"] or 0)
        rel = float(eval_data["reliability_score"])
        qual = float(eval_data["quality_score"])
        completed = int(rank_info["completed_courses"]) if rank_info else 0
        lessons_done = int(rank_info["lessons_done"]) if rank_info else 0
        total_score = round(xp * 0.6 + qual * 6 + rel * 4, 1)
        rank_meta = get_rank_meta(u["student_rank"] or "bronze")
        board.append({
            "user_id": uid,
            "name": u["name"],
            "rank_key": rank_meta["key"],
            "rank_name": rank_meta["name"],
            "rank_badge": rank_meta["badge"],
            "rank_color": rank_meta["color"],
            "xp": xp,
            "reliability_score": rel,
            "quality_score": qual,
            "completed_courses": completed,
            "lessons_done": lessons_done,
            "total_score": total_score,
            "is_blocked": bool(u["is_blocked"]),
        })

    conn.commit()
    sort_key_map = {
        "total_score": lambda x: (x["total_score"], x["xp"]),
        "xp": lambda x: (x["xp"], x["total_score"]),
        "quality": lambda x: (x["quality_score"], x["xp"]),
        "reliability": lambda x: (x["reliability_score"], x["xp"]),
        "courses": lambda x: (x["completed_courses"], x["lessons_done"], x["xp"]),
    }
    key_fn = sort_key_map.get(sort_by, sort_key_map["total_score"])
    board.sort(key=key_fn, reverse=True)
    for idx, item in enumerate(board[:limit], start=1):
        item["position"] = idx
    return board[:limit]


def get_user_inactivity_days(conn, user_id):
    """Tính số ngày không hoạt động của học viên."""
    user = conn.execute(
        "SELECT last_activity_at, created_at FROM users WHERE id=?", (user_id,)
    ).fetchone()
    latest_completed = conn.execute(
        "SELECT MAX(completed_at) AS dt FROM lesson_progress WHERE user_id=?", (user_id,)
    ).fetchone()
    latest_enroll = conn.execute(
        "SELECT MAX(enrolled_at) AS dt FROM enrollments WHERE user_id=?", (user_id,)
    ).fetchone()
    latest_quiz = conn.execute(
        "SELECT MAX(created_at) AS dt FROM lesson_quiz_attempts WHERE user_id=?", (user_id,)
    ).fetchone()
    candidates = [
        parse_dt(user["last_activity_at"]) if user else None,
        parse_dt(latest_completed["dt"]) if latest_completed else None,
        parse_dt(latest_enroll["dt"]) if latest_enroll else None,
        parse_dt(latest_quiz["dt"]) if latest_quiz else None,
    ]
    candidates = [d for d in candidates if d]
    if not candidates and user:
        created = parse_dt(user["created_at"])
        if created:
            candidates.append(created)
    if not candidates:
        return 0
    return max(0, (datetime.now() - max(candidates)).days)


def evaluate_user_inactivity(conn, user_id, cycle_advance=False):
    """
    Cơ chế AI giám sát & cảnh báo 3 lần rồi tự động block:
    - Lần 1: >= 3 ngày không hoạt động -> gửi thông báo lần 1/3
    - Lần 2: >= 5 ngày (hoặc chu kỳ kiểm tra tiếp theo) -> thông báo lần 2/3
    - Lần 3: >= 7 ngày (hoặc chu kỳ kiểm tra tiếp theo) -> thông báo lần 3/3 (cảnh báo cuối)
    - Sau 3 lần thông báo mà vẫn không hoạt động -> AI tự động block tài khoản!
    """
    user = conn.execute(
        "SELECT id, name, is_admin, is_blocked, blocked_reason, inactivity_warnings, last_warning_at "
        "FROM users WHERE id=?",
        (user_id,),
    ).fetchone()
    if not user or user["is_admin"]:
        return {"status": "skip", "warnings": 0, "is_blocked": False, "action": "none"}

    if user["is_blocked"]:
        return {
            "status": "blocked",
            "warnings": int(user["inactivity_warnings"] or 3),
            "is_blocked": True,
            "blocked_reason": user["blocked_reason"],
            "action": "already_blocked",
        }

    inactivity_days = get_user_inactivity_days(conn, user_id)
    warnings = int(user["inactivity_warnings"] or 0)
    last_warn_dt = parse_dt(user["last_warning_at"])
    hours_since_warn = ((datetime.now() - last_warn_dt).total_seconds() / 3600.0) if last_warn_dt else 9999.0

    # Không phát nhiều cảnh báo trong cùng 1 phiên tải trang bình thường (trừ khi cycle_advance=True)
    if not cycle_advance and last_warn_dt and hours_since_warn < 12:
        return {
            "status": "warned" if warnings > 0 else "active",
            "warnings": warnings,
            "inactivity_days": inactivity_days,
            "is_blocked": False,
            "action": "cooldown",
        }

    now_iso = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    action = "none"

    if inactivity_days >= 3:
        if warnings == 0:
            warnings = 1
            conn.execute(
                "UPDATE users SET inactivity_warnings=1, last_warning_at=? WHERE id=?",
                (now_iso, user_id),
            )
            conn.execute(
                "INSERT INTO ai_notifications (user_id, notif_type, title, message, warning_step) VALUES (?,?,?,?,?)",
                (
                    user_id,
                    "inactivity_warning",
                    "⚠️ Cảnh báo không hoạt động (Lần 1/3)",
                    f"Bạn đã {inactivity_days} ngày chưa có hoạt động học tập. Bạn có thể học bù ngay (xem tài liệu, làm bài tập hoặc học tại nhà) để cải thiện và gỡ cảnh báo trước khi bị hủy kết quả môn học.",
                    1,
                ),
            )
            action = "warning_1"
        elif warnings == 1 and (inactivity_days >= 5 or cycle_advance):
            warnings = 2
            conn.execute(
                "UPDATE users SET inactivity_warnings=2, last_warning_at=? WHERE id=?",
                (now_iso, user_id),
            )
            conn.execute(
                "INSERT INTO ai_notifications (user_id, notif_type, title, message, warning_step) VALUES (?,?,?,?,?)",
                (
                    user_id,
                    "inactivity_warning",
                    "🚨 Cảnh báo không hoạt động (Lần 2/3)",
                    f"Bạn vẫn chưa quay lại học sau lần 1 ({inactivity_days} ngày gián đoạn). Hãy học bù ngay hôm nay để xóa cảnh báo; nếu đủ 3 lần nhắc sẽ bị hủy kết quả môn học bị nhắc nhở.",
                    2,
                ),
            )
            action = "warning_2"
        elif warnings == 2 and (inactivity_days >= 7 or cycle_advance):
            warnings = 3
            conn.execute(
                "UPDATE users SET inactivity_warnings=3, last_warning_at=? WHERE id=?",
                (now_iso, user_id),
            )
            conn.execute(
                "INSERT INTO ai_notifications (user_id, notif_type, title, message, warning_step) VALUES (?,?,?,?,?)",
                (
                    user_id,
                    "inactivity_warning",
                    "🔴 Cảnh báo cuối (Lần 3/3): Nguy cơ hủy kết quả môn học",
                    f"Đây là thông báo lần thứ 3 ({inactivity_days} ngày không hoạt động). Hãy học bù ngay để cải thiện và gỡ cảnh báo, nếu không AI sẽ hủy kết quả môn học bị nhắc nhở!",
                    3,
                ),
            )
            action = "warning_3"
        elif warnings >= 3 and (inactivity_days >= 9 or cycle_advance):
            cancelled = cancel_reminded_courses_for_inactivity(conn, user_id, inactivity_days)
            if not cancelled:
                reason = (
                    f"Bạn đã bỏ lỡ {inactivity_days} ngày sau 3 lần nhắc nhở. Tài khoản vẫn hoạt động bình thường nhưng độ tin cậy bị trừ điểm; hãy đăng ký và duy trì học đều."
                )
                conn.execute(
                    "UPDATE users SET inactivity_warnings=0, last_warning_at=? WHERE id=?",
                    (now_iso, user_id),
                )
                conn.execute(
                    "INSERT INTO ai_notifications (user_id, notif_type, title, message, warning_step) VALUES (?,?,?,?,?)",
                    (user_id, "course_cancelled", "⚠️ Cảnh báo gián đoạn quá 3 lần nhắc", reason, 4),
                )
                compute_user_evaluation(conn, user_id)
            conn.commit()
            return {
                "status": "course_cancelled",
                "warnings": 0,
                "inactivity_days": inactivity_days,
                "is_blocked": False,
                "cancelled_courses": cancelled,
                "action": "course_cancelled",
            }
        if action in ("warning_1", "warning_2", "warning_3"):
            compute_user_evaluation(conn, user_id)
        conn.commit()

    return {
        "status": "warned" if warnings > 0 else "active",
        "warnings": warnings,
        "inactivity_days": inactivity_days,
        "is_blocked": False,
        "action": action,
    }


def run_inactivity_monitor_all(conn, cycle_advance=True):
    """Quét toàn bộ học viên để gửi cảnh báo / tự động khóa tài khoản không hoạt động."""
    learners = conn.execute("SELECT id, name, email FROM users WHERE is_admin=0").fetchall()
    summary = {"checked": 0, "warned": 0, "blocked": 0, "actions": []}
    for row in learners:
        res = evaluate_user_inactivity(conn, row["id"], cycle_advance=cycle_advance)
        summary["checked"] += 1
        act = res.get("action")
        if act in ("warning_1", "warning_2", "warning_3"):
            summary["warned"] += 1
            summary["actions"].append({"user_id": row["id"], "name": row["name"], "action": act, "warnings": res["warnings"]})
        elif act in ("auto_blocked", "course_cancelled"):
            summary["blocked"] += 1
            summary["actions"].append({
                "user_id": row["id"],
                "name": row["name"],
                "action": act,
                "warnings": res["warnings"],
                "cancelled_courses": res.get("cancelled_courses", []),
            })
    return summary


def unblock_user(conn, user_id):
    """Mở khóa học viên, reset cảnh báo và đảm bảo học viên phải đăng ký lại môn học & học lại từ đầu."""
    now_iso = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    reset_learner_course_progress(conn, user_id)
    conn.execute(
        "UPDATE users SET is_blocked=0, blocked_reason='', blocked_at=NULL, inactivity_warnings=0, last_warning_at=NULL, last_activity_at=? WHERE id=?",
        (now_iso, user_id),
    )
    conn.execute(
        "INSERT INTO ai_notifications (user_id, notif_type, title, message, warning_step) VALUES (?,?,?,?,0)",
        (
            user_id,
            "unblocked",
            "✅ Tài khoản đã được mở khóa — Cần đăng ký học lại từ đầu",
            "Quản trị viên đã mở khóa tài khoản của bạn. Do tài khoản từng bị AI khóa sau 3 lần nhắc, toàn bộ đăng ký và tiến độ cũ đã được đặt lại — hãy đăng ký lại môn học và học lại từ đầu!",
        ),
    )
    compute_user_evaluation(conn, user_id)
    conn.commit()


def toggle_course_interest(conn, user_id, course_id, interest_type="bookmark"):
    """Bật/tắt quan tâm khóa học hoặc ghi nhận lượt xem quan tâm."""
    existing = conn.execute(
        "SELECT id, interest_type FROM course_interests WHERE user_id=? AND course_id=?",
        (user_id, course_id),
    ).fetchone()
    if interest_type == "view":
        if not existing:
            conn.execute(
                "INSERT INTO course_interests (user_id, course_id, interest_type, interest_score) VALUES (?,?,?,?)",
                (user_id, course_id, "view", 5),
            )
            conn.execute("UPDATE courses SET interest_count = COALESCE(interest_count,0) + 1 WHERE id=?", (course_id,))
        conn.commit()
        return {"interested": bool(existing and existing["interest_type"] == "bookmark")}

    if existing and existing["interest_type"] == "bookmark":
        conn.execute("DELETE FROM course_interests WHERE id=?", (existing["id"],))
        conn.execute(
            "UPDATE courses SET interest_count = MAX(0, COALESCE(interest_count,0) - 1) WHERE id=?",
            (course_id,),
        )
        conn.commit()
        return {"interested": False}

    if existing:
        conn.execute(
            "UPDATE course_interests SET interest_type='bookmark', interest_score=20, updated_at=CURRENT_TIMESTAMP WHERE id=?",
            (existing["id"],),
        )
    else:
        conn.execute(
            "INSERT INTO course_interests (user_id, course_id, interest_type, interest_score) VALUES (?,?,?,?)",
            (user_id, course_id, "bookmark", 20),
        )
    conn.execute("UPDATE courses SET interest_count = COALESCE(interest_count,0) + 1 WHERE id=?", (course_id,))
    conn.commit()
    return {"interested": True}


def get_learning_roadmap_and_programs(conn, user_id):
    """
    Xây dựng:
    - Danh sách các môn cần học theo thứ tự ưu tiên & tiên quyết
    - Ưu tiên theo số lượng học viên & độ quan tâm khóa học
    - Đề xuất chương trình đào tạo khác khi học xong hết
    """
    user_row = conn.execute("SELECT active_program_id FROM users WHERE id=?", (user_id,)).fetchone()
    active_program_id = user_row["active_program_id"] if user_row else None

    enroll_rows = conn.execute(
        "SELECT course_id, progress FROM enrollments WHERE user_id=?", (user_id,)
    ).fetchall()
    progress_map = {r["course_id"]: int(r["progress"] or 0) for r in enroll_rows}
    completed_ids = {cid for cid, p in progress_map.items() if p >= 100}

    interest_rows = conn.execute(
        "SELECT course_id, interest_type, interest_score FROM course_interests WHERE user_id=?",
        (user_id,),
    ).fetchall()
    user_interest_map = {r["course_id"]: dict(r) for r in interest_rows}

    courses = conn.execute(
        "SELECT c.id, c.title, c.description, c.price, c.level, c.total_students, c.rating, "
        "COALESCE(c.interest_count, 0) as interest_count, COALESCE(c.is_locked, 0) as is_locked, "
        "c.category_id, cat.name as category_name, u.name as instructor_name "
        "FROM courses c "
        "LEFT JOIN categories cat ON c.category_id=cat.id "
        "LEFT JOIN users u ON c.instructor_id=u.id "
        "WHERE COALESCE(c.is_locked, 0)=0"
    ).fetchall()
    course_by_id = {c["id"]: dict(c) for c in courses}

    prereq_rows = conn.execute(
        "SELECT cp.course_id, cp.prerequisite_course_id, cp.is_mandatory, pc.title as prereq_title "
        "FROM course_prerequisites cp "
        "JOIN courses pc ON cp.prerequisite_course_id=pc.id"
    ).fetchall()
    prereqs_by_course = {}
    dependents_count = {}
    for pr in prereq_rows:
        prereqs_by_course.setdefault(pr["course_id"], []).append(dict(pr))
        dependents_count[pr["prerequisite_course_id"]] = dependents_count.get(pr["prerequisite_course_id"], 0) + 1

    # Tính sở thích theo danh mục của học viên
    cat_affinity = {}
    for cid, prog in progress_map.items():
        c = course_by_id.get(cid)
        if c and c.get("category_id"):
            cat_affinity[c["category_id"]] = cat_affinity.get(c["category_id"], 0) + max(20, prog)
    for cid, inter in user_interest_map.items():
        c = course_by_id.get(cid)
        if c and c.get("category_id"):
            cat_affinity[c["category_id"]] = cat_affinity.get(c["category_id"], 0) + int(inter.get("interest_score", 10))

    level_weight = {"beginner": 15, "intermediate": 8, "advanced": 2}
    nodes = {}
    for cid, c in course_by_id.items():
        if cid in completed_ids:
            continue
        prereqs = prereqs_by_course.get(cid, [])
        unmet_mandatory = [p for p in prereqs if p["is_mandatory"] and p["prerequisite_course_id"] not in completed_ids]
        unmet_recommended = [p for p in prereqs if not p["is_mandatory"] and p["prerequisite_course_id"] not in completed_ids]

        is_enrolled = cid in progress_map
        cur_prog = progress_map.get(cid, 0)
        popularity_score = min(40.0, float(c["total_students"] or 0) / 80.0) + float(c["rating"] or 0) * 6.0
        interest_score = float(c["interest_count"] or 0) * 2.5
        personal_interest = float(user_interest_map.get(cid, {}).get("interest_score", 0))
        cat_bonus = 12.0 if c.get("category_id") in cat_affinity else 0.0
        unlock_bonus = dependents_count.get(cid, 0) * 28.0
        enrolled_bonus = 35.0 if is_enrolled else 0.0
        lvl_bonus = float(level_weight.get(c.get("level") or "beginner", 5))

        raw_priority = round(
            popularity_score + interest_score + personal_interest + cat_bonus + unlock_bonus + enrolled_bonus + lvl_bonus,
            1,
        )

        reasons = []
        if is_enrolled:
            reasons.append(f"Đang học ({cur_prog}%)")
        if dependents_count.get(cid, 0) > 0:
            reasons.append(f"Môn nền tảng mở khóa {dependents_count[cid]} môn sau")
        if unmet_mandatory:
            reasons.append("Cần học xong tiên quyết: " + ", ".join(p["prereq_title"] for p in unmet_mandatory))
        if int(c["total_students"] or 0) >= 1000:
            reasons.append(f"Nhiều học viên ({int(c['total_students']):,})")
        if int(c["interest_count"] or 0) > 0 or personal_interest > 0:
            reasons.append("Độ quan tâm cao")

        nodes[cid] = {
            **c,
            "is_enrolled": is_enrolled,
            "progress": cur_prog,
            "is_bookmarked": user_interest_map.get(cid, {}).get("interest_type") == "bookmark",
            "prerequisites": prereqs,
            "unmet_mandatory": unmet_mandatory,
            "unmet_recommended": unmet_recommended,
            "can_learn_now": len(unmet_mandatory) == 0,
            "unlocks_count": dependents_count.get(cid, 0),
            "priority_score": raw_priority,
            "priority_reason": " • ".join(reasons) if reasons else "Phù hợp lộ trình",
        }

    # Sắp xếp topo theo tiên quyết + ưu tiên priority_score để môn trước luôn đứng trước môn sau
    ordered_subjects = []
    placed = set(completed_ids)
    remaining = dict(nodes)
    while remaining:
        ready = [
            item for cid, item in remaining.items()
            if all(p["prerequisite_course_id"] in placed for p in item["prerequisites"] if p["is_mandatory"])
        ]
        if not ready:
            # Phòng trường hợp có chu trình tiên quyết do admin cấu hình
            ready = list(remaining.values())
        ready.sort(key=lambda x: (1 if x["is_enrolled"] else 0, x["priority_score"], x["total_students"]), reverse=True)
        chosen = ready[0]
        chosen["roadmap_order"] = len(ordered_subjects) + 1
        ordered_subjects.append(chosen)
        placed.add(chosen["id"])
        remaining.pop(chosen["id"], None)

    # Phân tích chương trình đào tạo
    prog_rows = conn.execute("SELECT * FROM training_programs ORDER BY id ASC").fetchall()
    programs_data = []
    for pr in prog_rows:
        pc_rows = conn.execute(
            "SELECT pc.course_id, pc.step_order, pc.is_required, c.title, c.level, c.total_students, COALESCE(c.interest_count,0) as interest_count "
            "FROM program_courses pc JOIN courses c ON pc.course_id=c.id "
            "WHERE pc.program_id=? ORDER BY pc.step_order ASC",
            (pr["id"],),
        ).fetchall()
        if not pc_rows:
            continue
        total_c = len(pc_rows)
        done_c = sum(1 for r in pc_rows if r["course_id"] in completed_ids)
        pct = round((done_c / total_c) * 100) if total_c else 0
        remaining_c = [dict(r) for r in pc_rows if r["course_id"] not in completed_ids]
        programs_data.append({
            "id": pr["id"],
            "title": pr["title"],
            "slug": pr["slug"],
            "description": pr["description"],
            "level": pr["level"],
            "career_outcome": pr["career_outcome"],
            "badge_icon": pr["badge_icon"],
            "total_courses": total_c,
            "completed_courses": done_c,
            "progress_pct": pct,
            "is_completed": done_c >= total_c and total_c > 0,
            "is_active": active_program_id == pr["id"],
            "courses": [dict(r) for r in pc_rows],
            "remaining_courses": remaining_c,
        })

    # Xác định chương trình hiện tại nếu chưa chọn
    active_program = next((p for p in programs_data if p["is_active"]), None)
    if not active_program and programs_data:
        in_prog = [p for p in programs_data if not p["is_completed"] and p["completed_courses"] > 0]
        active_program = in_prog[0] if in_prog else programs_data[0]

    all_courses_completed = len(course_by_id) > 0 and len(ordered_subjects) == 0
    current_program_completed = bool(active_program and active_program["is_completed"])

    alternative_programs = [
        p for p in programs_data
        if not p["is_completed"] and (not active_program or p["id"] != active_program["id"])
    ]
    alternative_programs.sort(
        key=lambda p: (
            sum(int(c.get("total_students") or 0) + int(c.get("interest_count") or 0) * 10 for c in p["courses"]),
            -p["progress_pct"],
        ),
        reverse=True,
    )

    # Nếu đã hoàn thành tất cả khóa hiện có trên hệ thống -> đề xuất chương trình đào tạo nâng cao mở rộng
    external_next_programs = []
    if all_courses_completed or (not alternative_programs and current_program_completed):
        external_next_programs = [
            {
                "id": "ext-fullstack-ai",
                "title": "Chương Trình Kỹ Sư AI & Full-Stack Thực Chiến",
                "level": "advanced",
                "badge_icon": "🤖",
                "career_outcome": "AI Full-Stack Engineer",
                "description": "Bạn đã hoàn tất toàn bộ môn học hiện tại! Đề xuất chuyển sang chương trình đào tạo chuyên sâu tích hợp AI Agent, System Design và Cloud Deployment.",
                "is_external_suggestion": True,
            },
            {
                "id": "ext-growth-director",
                "title": "Chương Trình Quản Trị Tăng Trưởng & Khởi Nghiệp Số",
                "level": "advanced",
                "badge_icon": "🚀",
                "career_outcome": "Growth Lead / Founder",
                "description": "Tổng hợp chiến lược vận hành doanh nghiệp số, phân tích dữ liệu người dùng và tối ưu doanh thu đa kênh.",
                "is_external_suggestion": True,
            },
        ]

    return {
        "required_subjects": ordered_subjects,
        "ready_now_subjects": [s for s in ordered_subjects if s["can_learn_now"]],
        "locked_by_prereq_subjects": [s for s in ordered_subjects if not s["can_learn_now"]],
        "all_courses_completed": all_courses_completed,
        "current_program_completed": current_program_completed,
        "active_program": active_program,
        "programs": programs_data,
        "alternative_programs": alternative_programs,
        "external_next_programs": external_next_programs,
    }


def get_lesson_study_status(conn, user_id, lesson_id):
    """Kiểm tra học viên đã xem tài liệu và video bài học chưa trước khi cho phép làm bài."""
    lesson = conn.execute("SELECT id, video_url, course_id FROM lessons WHERE id=?", (lesson_id,)).fetchone()
    if not lesson:
        return None
    materials = conn.execute("SELECT id, title FROM lesson_materials WHERE lesson_id=?", (lesson_id,)).fetchall()
    has_video = bool((lesson["video_url"] or "").strip())
    total_materials = len(materials)

    row = conn.execute(
        "SELECT * FROM lesson_study_tracking WHERE user_id=? AND lesson_id=?",
        (user_id, lesson_id),
    ).fetchone()

    video_watched = bool(row["video_watched"]) if row else False
    video_progress_pct = int(row["video_progress_pct"] or 0) if row else 0
    watch_seconds = int(row["watch_seconds"] or 0) if row else 0
    try:
        viewed_ids = json.loads((row["viewed_material_ids"] if row else "[]") or "[]")
        if not isinstance(viewed_ids, list):
            viewed_ids = []
    except Exception:
        viewed_ids = []
    valid_mat_ids = {m["id"] for m in materials}
    viewed_valid_ids = [mid for mid in viewed_ids if mid in valid_mat_ids]

    video_ok = (not has_video) or video_watched
    materials_ok = (total_materials == 0) or (len(viewed_valid_ids) >= total_materials) or bool(row and row["materials_viewed"])

    # Nếu bài học không có video lẫn tài liệu thì cho phép làm bài luôn
    can_take_quiz = video_ok and materials_ok

    return {
        "lesson_id": lesson_id,
        "has_video": has_video,
        "video_watched": video_watched,
        "video_progress_pct": video_progress_pct,
        "watch_seconds": watch_seconds,
        "video_ok": video_ok,
        "total_materials": total_materials,
        "viewed_material_ids": viewed_valid_ids,
        "viewed_materials_count": len(viewed_valid_ids),
        "materials_ok": materials_ok,
        "can_take_quiz": can_take_quiz,
    }


def record_study_progress(conn, user_id, lesson_id, material_id=None, video_watched=False, video_progress_pct=0, watch_seconds=0):
    """Ghi nhận việc xem tài liệu và xem video bài học."""
    status = get_lesson_study_status(conn, user_id, lesson_id)
    if not status:
        return None

    viewed_ids = set(status["viewed_material_ids"])
    if material_id:
        viewed_ids.add(int(material_id))

    new_video_watched = 1 if (status["video_watched"] or video_watched or video_progress_pct >= 60) else 0
    new_video_pct = max(status["video_progress_pct"], min(100, int(video_progress_pct or 0)))
    new_watch_sec = max(status["watch_seconds"], int(watch_seconds or 0))
    materials_done = 1 if (status["total_materials"] == 0 or len(viewed_ids) >= status["total_materials"]) else 0

    conn.execute(
        """INSERT INTO lesson_study_tracking
           (user_id, lesson_id, video_watched, video_progress_pct, watch_seconds, materials_viewed, viewed_material_ids, updated_at)
           VALUES (?,?,?,?,?,?,?,CURRENT_TIMESTAMP)
           ON CONFLICT(user_id, lesson_id) DO UPDATE SET
             video_watched=MAX(video_watched, excluded.video_watched),
             video_progress_pct=MAX(video_progress_pct, excluded.video_progress_pct),
             watch_seconds=MAX(watch_seconds, excluded.watch_seconds),
             materials_viewed=MAX(materials_viewed, excluded.materials_viewed),
             viewed_material_ids=excluded.viewed_material_ids,
             updated_at=CURRENT_TIMESTAMP""",
        (
            user_id,
            lesson_id,
            new_video_watched,
            new_video_pct,
            new_watch_sec,
            materials_done,
            json.dumps(sorted(viewed_ids)),
        ),
    )
    touch_user_activity(conn, user_id, reset_warnings=True, recovery_source="xem tài liệu/video bài giảng")
    conn.commit()
    return get_lesson_study_status(conn, user_id, lesson_id)


def record_monitoring_event(conn, user_id, event_type, lesson_id=None, course_id=None, details="", duration_seconds=0):
    """Lưu sự kiện giám sát người học (heartbeat, tab_switch, idle_timeout, rapid_submit...)."""
    severity_map = {
        "heartbeat": ("info", 0),
        "quiz_focus_ok": ("info", 1),
        "tab_switch": ("warning", -4),
        "idle_timeout": ("warning", -2),
        "rapid_submit": ("warning", -6),
        "study_gate_blocked": ("warning", -2),
    }
    severity, focus_delta = severity_map.get(event_type, ("info", 0))
    if not course_id and lesson_id:
        row = conn.execute("SELECT course_id FROM lessons WHERE id=?", (lesson_id,)).fetchone()
        if row:
            course_id = row["course_id"]

    conn.execute(
        "INSERT INTO learner_monitoring_logs (user_id, course_id, lesson_id, event_type, severity, details, focus_delta, duration_seconds) "
        "VALUES (?,?,?,?,?,?,?,?)",
        (user_id, course_id, lesson_id, event_type, severity, details, focus_delta, max(0, int(duration_seconds or 0))),
    )
    if event_type == "heartbeat":
        touch_user_activity(conn, user_id, reset_warnings=False)
    conn.commit()
    return get_user_monitoring_summary(conn, user_id)


def get_home_study_dashboard(conn, user_id):
    """Tổng hợp toàn bộ dữ liệu cho chế độ Học Ở Nhà (khi người dùng về nhà)."""
    conn.execute("INSERT OR IGNORE INTO user_home_settings (user_id) VALUES (?)", (user_id,))
    conn.commit()
    settings = dict(conn.execute("SELECT * FROM user_home_settings WHERE user_id=?", (user_id,)).fetchone())

    # Tự động đồng bộ nhiệm vụ về nhà từ các khóa đang học nếu chưa có task pending
    existing_tasks = conn.execute(
        "SELECT * FROM home_study_tasks WHERE user_id=? ORDER BY is_completed ASC, id DESC LIMIT 20",
        (user_id,),
    ).fetchall()

    # Bài học kế tiếp + quiz cần làm ở nhà
    next_lessons = conn.execute(
        "SELECT c.id as course_id, c.title as course_title, l.id as lesson_id, l.title as lesson_title, l.duration_minutes "
        "FROM enrollments e "
        "JOIN courses c ON e.course_id=c.id "
        "JOIN lessons l ON l.course_id=c.id "
        "WHERE e.user_id=? AND l.id NOT IN (SELECT lesson_id FROM lesson_progress WHERE user_id=?) "
        "ORDER BY e.progress DESC, l.order_num ASC LIMIT 6",
        (user_id, user_id),
    ).fetchall()

    # Ghi chú đã đồng bộ lên server để xem lại ở nhà
    synced_notes = conn.execute(
        "SELECT ln.lesson_id, ln.content, ln.updated_at, l.title as lesson_title, c.title as course_title "
        "FROM lesson_notes ln "
        "JOIN lessons l ON ln.lesson_id=l.id "
        "JOIN courses c ON l.course_id=c.id "
        "WHERE ln.user_id=? AND TRIM(ln.content)!='' ORDER BY ln.updated_at DESC LIMIT 8",
        (user_id,),
    ).fetchall()

    # Tổng phút học ở nhà hôm nay
    today_str = datetime.now().strftime("%Y-%m-%d")
    today_minutes = conn.execute(
        "SELECT COALESCE(SUM(study_minutes), 0) FROM home_study_tasks "
        "WHERE user_id=? AND is_completed=1 AND substr(completed_at, 1, 10)=?",
        (user_id, today_str),
    ).fetchone()[0]

    # Kế hoạch ôn tập 3 ngày gần nhất
    latest_plan_row = conn.execute(
        "SELECT id, lesson_id, score_pct, plan_json, progress_json FROM lesson_study_plans WHERE user_id=? ORDER BY id DESC LIMIT 1",
        (user_id,),
    ).fetchone()
    plan_tasks = []
    if latest_plan_row:
        try:
            p_items = json.loads(latest_plan_row["plan_json"] or "[]")
            p_prog = json.loads(latest_plan_row["progress_json"] or "[]")
            for idx, txt in enumerate(p_items[:3]):
                plan_tasks.append({
                    "plan_id": latest_plan_row["id"],
                    "lesson_id": latest_plan_row["lesson_id"],
                    "day_index": idx,
                    "text": txt,
                    "completed": bool(p_prog[idx]) if idx < len(p_prog) else False,
                })
        except Exception:
            plan_tasks = []

    goal_min = max(15, int(settings.get("daily_goal_minutes") or 45))
    today_pct = min(100, round((int(today_minutes or 0) / goal_min) * 100))

    return {
        "settings": settings,
        "today_minutes": int(today_minutes or 0),
        "today_goal_pct": today_pct,
        "tasks": [dict(t) for t in existing_tasks],
        "homework_lessons": [dict(l) for l in next_lessons],
        "plan_tasks": plan_tasks,
        "synced_notes": [dict(n) for n in synced_notes],
    }


def complete_home_study_session(conn, user_id, title, study_minutes=30, lesson_id=None, course_id=None, task_id=None):
    """Ghi nhận 1 phiên học ở nhà hoặc hoàn thành bài tập về nhà -> cập nhật streak và XP."""
    now = datetime.now()
    today_str = now.strftime("%Y-%m-%d")
    yesterday_str = (now - timedelta(days=1)).strftime("%Y-%m-%d")
    now_iso = now.strftime("%Y-%m-%d %H:%M:%S")

    conn.execute("INSERT OR IGNORE INTO user_home_settings (user_id) VALUES (?)", (user_id,))
    settings = conn.execute("SELECT home_streak, last_home_study_date FROM user_home_settings WHERE user_id=?", (user_id,)).fetchone()

    streak = int(settings["home_streak"] or 0)
    last_date = settings["last_home_study_date"]
    if last_date == today_str:
        pass
    elif last_date == yesterday_str:
        streak += 1
    else:
        streak = 1

    conn.execute(
        "UPDATE user_home_settings SET home_streak=?, last_home_study_date=?, updated_at=? WHERE user_id=?",
        (streak, today_str, now_iso, user_id),
    )

    if task_id:
        conn.execute(
            "UPDATE home_study_tasks SET is_completed=1, study_minutes=MAX(study_minutes, ?), completed_at=? WHERE id=? AND user_id=?",
            (max(5, int(study_minutes or 30)), now_iso, task_id, user_id),
        )
    else:
        conn.execute(
            "INSERT INTO home_study_tasks (user_id, course_id, lesson_id, title, task_type, is_completed, study_minutes, due_date, completed_at) "
            "VALUES (?,?,?,?,?,1,?,?,?)",
            (user_id, course_id, lesson_id, title or "Ôn tập tại nhà", "home_session", max(5, int(study_minutes or 30)), today_str, now_iso),
        )

    touch_user_activity(conn, user_id, reset_warnings=True, recovery_source="hoàn thành phiên học bù tại nhà")
    conn.commit()
    return get_home_study_dashboard(conn, user_id)
