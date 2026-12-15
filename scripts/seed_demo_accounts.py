"""
Tạo 2 tài khoản mẫu trong SQL Server / DB hiện hành:
1. Tài khoản đã hoàn thành trọn vẹn 1 chương trình đào tạo ('Chương Trình Web & UI/UX Thực Chiến')
   kèm dữ liệu học tập đầy đủ -> AI tự động đề xuất lộ trình & chương trình học tiếp theo.
2. Tài khoản bị AI tự động khóa (is_blocked=1) sau đủ 3 lần nhắc nhở không hoạt động.
"""
import json
import os
import sys
from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from services.db_adapter import open_db_connection
from services.learning_ecosystem import (
    compute_user_evaluation,
    compute_user_xp_and_rank,
    ensure_learning_ecosystem_tables,
    evaluate_user_inactivity,
    get_learning_roadmap_and_programs,
    sync_enrollment_progress,
)


def _upsert_user(conn, name, email, password_plain, wallet_balance=0.0):
    row = conn.execute("SELECT id FROM users WHERE email=?", (email,)).fetchone()
    pw_hash = generate_password_hash(password_plain)
    if row:
        uid = row["id"]
        conn.execute(
            "UPDATE users SET name=?, password=?, wallet_balance=?, is_admin=0 WHERE id=?",
            (name, pw_hash, wallet_balance, uid),
        )
    else:
        conn.execute(
            "INSERT INTO users (name, email, password, is_admin, wallet_balance) VALUES (?,?,?,0,?)",
            (name, email, pw_hash, wallet_balance),
        )
        uid = conn.execute("SELECT id FROM users WHERE email=?", (email,)).fetchone()["id"]
    return uid


def _clear_user_learning_data(conn, uid):
    tables = [
        "lesson_progress",
        "lesson_study_tracking",
        "lesson_quiz_attempts",
        "lesson_study_plans",
        "home_study_tasks",
        "user_home_settings",
        "student_rank_history",
        "user_evaluations",
        "learner_monitoring_logs",
        "ai_notifications",
        "course_review_requests",
        "course_interests",
        "enrollments",
    ]
    for tbl in tables:
        conn.execute(f"DELETE FROM {tbl} WHERE user_id=?", (uid,))


def _migrate_old_demo_email(conn, old_email, new_email):
    old_row = conn.execute("SELECT id FROM users WHERE email=?", (old_email,)).fetchone()
    new_row = conn.execute("SELECT id FROM users WHERE email=?", (new_email,)).fetchone()
    if old_row and not new_row:
        conn.execute("UPDATE users SET email=? WHERE id=?", (new_email, old_row["id"]))


def seed_graduate_account(conn):
    email = "Demo1@gmail.com"
    _migrate_old_demo_email(conn, "totnghiep.ai@educonnect.vn", email)
    uid = _upsert_user(conn, "Trần Minh Đạt (Hoàn thành lộ trình)", email, "123456", wallet_balance=3500000.0)
    _clear_user_learning_data(conn, uid)

    prog = conn.execute(
        "SELECT id, title FROM training_programs WHERE slug=?", ("web-uiux-thuc-chien",)
    ).fetchone()
    if not prog:
        raise RuntimeError("Không tìm thấy chương trình web-uiux-thuc-chien. Hãy chạy seed_rich_curriculum.py trước.")

    prog_id = prog["id"]
    prog_courses = conn.execute(
        "SELECT course_id FROM program_courses WHERE program_id=? ORDER BY step_order ASC",
        (prog_id,),
    ).fetchall()
    completed_course_ids = [r["course_id"] for r in prog_courses]

    now = datetime.now()
    for idx_c, cid in enumerate(completed_course_ids):
        enr_dt = (now - timedelta(days=30 - idx_c * 5)).strftime("%Y-%m-%d %H:%M:%S")
        conn.execute(
            "INSERT INTO enrollments (user_id, course_id, enrolled_at, progress) VALUES (?,?,?,100)",
            (uid, cid, enr_dt),
        )
        lessons = conn.execute(
            "SELECT id, title FROM lessons WHERE course_id=? ORDER BY order_num ASC", (cid,)
        ).fetchall()
        for idx_l, les in enumerate(lessons):
            lid = les["id"]
            done_dt = (now - timedelta(days=max(0, 28 - idx_c * 5 - idx_l))).strftime("%Y-%m-%d %H:%M:%S")
            conn.execute(
                "INSERT INTO lesson_progress (user_id, lesson_id, completed_at) VALUES (?,?,?)",
                (uid, lid, done_dt),
            )
            mat_ids = [
                m["id"]
                for m in conn.execute("SELECT id FROM lesson_materials WHERE lesson_id=?", (lid,)).fetchall()
            ]
            conn.execute(
                "INSERT INTO lesson_study_tracking "
                "(user_id, lesson_id, video_watched, video_progress_pct, watch_seconds, materials_viewed, viewed_material_ids, updated_at) "
                "VALUES (?,?,1,100,900,1,?,?)",
                (uid, lid, json.dumps(mat_ids), done_dt),
            )
            ex_count = conn.execute("SELECT COUNT(*) FROM lesson_exercises WHERE lesson_id=?", (lid,)).fetchone()[0]
            if ex_count > 0:
                correct = ex_count
                conn.execute(
                    "INSERT INTO lesson_quiz_attempts "
                    "(user_id, lesson_id, course_id, total_questions, correct_answers, score_pct, passed, weak_points, created_at) "
                    "VALUES (?,?,?,?,?,100,1,'[]',?)",
                    (uid, lid, cid, ex_count, correct, done_dt),
                )
            conn.execute(
                "INSERT INTO learner_monitoring_logs "
                "(user_id, course_id, lesson_id, event_type, severity, details, focus_delta, duration_seconds, created_at) "
                "VALUES (?,?,?,?,?,?,?,?,?)",
                (uid, cid, lid, "quiz_focus_ok", "info", f"Hoàn thành nghiêm túc bài: {les['title']}", 2, 720, done_dt),
            )
        sync_enrollment_progress(conn, uid, cid)

    # Nhiệm vụ học tại nhà đã hoàn thành & thói quen tốt
    conn.execute(
        "INSERT INTO user_home_settings (user_id, daily_goal_minutes, preferred_study_time, home_reminder_enabled, offline_mode_ready, home_streak, last_home_study_date) "
        "VALUES (?,60,'20:00',1,1,14,?)",
        (uid, now.strftime("%Y-%m-%d")),
    )
    for task_i in range(1, 5):
        conn.execute(
            "INSERT INTO home_study_tasks (user_id, course_id, title, task_type, is_completed, study_minutes, due_date, completed_at) "
            "VALUES (?,?,?,?,1,45,?,?)",
            (
                uid,
                completed_course_ids[-1],
                f"Thực hành dự án React.js & UI/UX buổi #{task_i}",
                "practice",
                now.strftime("%Y-%m-%d"),
                now.strftime("%Y-%m-%d %H:%M:%S"),
            ),
        )

    # Quan tâm các khóa nâng cao tiếp theo để AI cá nhân hóa chuẩn hơn
    for slug in ("react-native-expo-app-da-nen-tang", "python-nen-tang-cho-nguoi-moi"):
        crow = conn.execute("SELECT id FROM courses WHERE slug=?", (slug,)).fetchone()
        if crow:
            conn.execute(
                "INSERT INTO course_interests (user_id, course_id, interest_type, interest_score) VALUES (?,?,'bookmark',20)",
                (uid, crow["id"]),
            )

    # Đánh giá chất lượng từ Admin
    admin_row = conn.execute("SELECT id FROM users WHERE is_admin=1 ORDER BY id ASC").fetchone()
    if admin_row:
        conn.execute(
            "INSERT INTO user_evaluations (user_id, evaluator_id, reliability_rating, quality_rating, comment) VALUES (?,?,?,?,?)",
            (
                uid,
                admin_row["id"],
                98,
                96,
                "Học viên xuất sắc: hoàn tất 100% Chương Trình Web & UI/UX Thực Chiến, đọc đủ tài liệu và đạt điểm tối đa các bài kiểm tra.",
            ),
        )

    # Cập nhật hạng, điểm, độ tin cậy, chất lượng và active_program_id
    conn.execute(
        "UPDATE users SET active_program_id=?, student_rank='platinum', bonus_xp=250, "
        "is_blocked=0, blocked_reason='', blocked_at=NULL, inactivity_warnings=0, last_warning_at=NULL, last_activity_at=? "
        "WHERE id=?",
        (prog_id, now.strftime("%Y-%m-%d %H:%M:%S"), uid),
    )
    conn.execute(
        "INSERT INTO student_rank_history (user_id, from_rank, to_rank, xp_at_upgrade, note) VALUES (?,?,?,?,?)",
        (uid, "gold", "platinum", 1800, "Thăng hạng Bạch Kim sau khi hoàn tất Chương Trình Web & UI/UX Thực Chiến"),
    )
    conn.execute(
        "INSERT INTO ai_notifications (user_id, notif_type, title, message, warning_step) VALUES (?,?,?,?,0)",
        (
            uid,
            "program_completed",
            "🎓 Chúc mừng bạn đã hoàn thành Chương Trình Web & UI/UX Thực Chiến!",
            "Dựa trên dữ liệu 5 môn đã học (Git, Web, UI/UX, JS/TS, React.js), AI đề xuất bạn học tiếp 'React Native & Expo Xây Dựng App Đa Nền Tảng' (đã mở khóa tiên quyết) hoặc chuyển sang 'Chương Trình Kỹ Sư AI Giám Sát & App Đa Nền Tảng'.",
        ),
    )
    conn.commit()
    compute_user_xp_and_rank(conn, uid)
    compute_user_evaluation(conn, uid)
    conn.commit()
    return uid, email


def seed_blocked_account(conn):
    email = "Demo2@gmail.com"
    _migrate_old_demo_email(conn, "camhoc.ai@educonnect.vn", email)
    uid = _upsert_user(conn, "Lê Hoàng Nam (Hủy môn sau 3 lần nhắc)", email, "123456", wallet_balance=1500000.0)
    _clear_user_learning_data(conn, uid)

    stale_dt = (datetime.now() - timedelta(days=10)).strftime("%Y-%m-%d %H:%M:%S")
    # Đăng ký khóa 'Lập Trình Web Từ Zero Đến Hero' (đạt 25%) rồi bỏ dở 10 ngày không học
    first_course = conn.execute("SELECT id FROM courses WHERE slug='lap-trinh-web-zero-hero'").fetchone()
    if first_course:
        cid = first_course["id"]
        conn.execute(
            "INSERT INTO enrollments (user_id, course_id, enrolled_at, progress) VALUES (?,?,?,25)",
            (uid, cid, stale_dt),
        )
        lessons = conn.execute(
            "SELECT id FROM lessons WHERE course_id=? ORDER BY order_num ASC LIMIT 2", (cid,)
        ).fetchall()
        for les in lessons:
            conn.execute(
                "INSERT INTO lesson_progress (user_id, lesson_id, completed_at) VALUES (?,?,?)",
                (uid, les["id"], stale_dt),
            )
        conn.execute(
            "INSERT INTO learner_monitoring_logs "
            "(user_id, course_id, event_type, severity, details, focus_delta, duration_seconds, created_at) "
            "VALUES (?,?,?,?,?,?,?,?)",
            (uid, cid, "idle_timeout", "warning", "Treo phiên học quá lâu rồi ngừng truy cập 10 ngày", -5, 120, stale_dt),
        )

    conn.execute(
        "UPDATE users SET is_blocked=0, blocked_reason='', blocked_at=NULL, "
        "inactivity_warnings=0, last_warning_at=NULL, last_activity_at=?, created_at=?, "
        "student_rank='bronze', bonus_xp=0 "
        "WHERE id=?",
        (stale_dt, stale_dt, uid),
    )
    conn.commit()

    # Chạy đúng cơ chế thật của AI: nhắc nhở lần 1 -> 2 -> 3 -> hủy kết quả môn học
    for _ in range(4):
        evaluate_user_inactivity(conn, uid, cycle_advance=True)

    # Giãn các mốc thời gian thực tế khác nhau giữa 3 lần nhắc và lúc hủy kết quả môn học
    now_dt = datetime.now()
    step_schedules = {
        1: (
            (now_dt - timedelta(days=7)).replace(hour=9, minute=15, second=12).strftime("%Y-%m-%d %H:%M:%S"),
            "Bạn đã 3 ngày chưa có hoạt động học tập. Bạn có thể học bù ngay (xem tài liệu, làm bài tập hoặc học tại nhà) để cải thiện và gỡ cảnh báo trước khi bị hủy kết quả môn học.",
        ),
        2: (
            (now_dt - timedelta(days=4)).replace(hour=14, minute=30, second=45).strftime("%Y-%m-%d %H:%M:%S"),
            "Bạn vẫn chưa quay lại học sau lần 1 (6 ngày gián đoạn). Hãy học bù ngay hôm nay để xóa cảnh báo; nếu đủ 3 lần nhắc sẽ bị hủy kết quả môn học bị nhắc nhở.",
        ),
        3: (
            (now_dt - timedelta(days=2)).replace(hour=19, minute=5, second=18).strftime("%Y-%m-%d %H:%M:%S"),
            "Đây là thông báo lần thứ 3 (8 ngày không hoạt động). Hãy học bù ngay để cải thiện và gỡ cảnh báo, nếu không AI sẽ hủy kết quả môn học bị nhắc nhở!",
        ),
        4: (
            now_dt.strftime("%Y-%m-%d %H:%M:%S"),
            None,
        ),
    }
    for step, (ts, custom_msg) in step_schedules.items():
        if custom_msg:
            conn.execute(
                "UPDATE ai_notifications SET created_at=?, message=? WHERE user_id=? AND warning_step=?",
                (ts, custom_msg, uid, step),
            )
        else:
            conn.execute(
                "UPDATE ai_notifications SET created_at=? WHERE user_id=? AND warning_step=?",
                (ts, uid, step),
            )
    conn.execute(
        "UPDATE learner_monitoring_logs SET created_at=? WHERE user_id=? AND event_type='course_result_cancelled'",
        (step_schedules[4][0], uid),
    )
    conn.execute(
        "UPDATE course_review_requests SET created_at=? WHERE user_id=?",
        (step_schedules[4][0], uid),
    )

    compute_user_evaluation(conn, uid)
    conn.commit()
    return uid, email


def main():
    db_path = os.path.join(ROOT, "elearning.db")
    conn = open_db_connection(db_path)
    try:
        ensure_learning_ecosystem_tables(conn)
        uid1, email1 = seed_graduate_account(conn)
        uid2, email2 = seed_blocked_account(conn)

        roadmap1 = get_learning_roadmap_and_programs(conn, uid1)
        u1 = dict(conn.execute("SELECT id, name, email, student_rank, rank_points, reliability_score, quality_score, is_blocked FROM users WHERE id=?", (uid1,)).fetchone())
        u2 = dict(conn.execute("SELECT id, name, email, student_rank, rank_points, reliability_score, quality_score, is_blocked, inactivity_warnings, blocked_reason FROM users WHERE id=?", (uid2,)).fetchone())
        u2_notifs = [dict(r) for r in conn.execute("SELECT warning_step, notif_type, title FROM ai_notifications WHERE user_id=? ORDER BY id ASC", (uid2,)).fetchall()]

        print("ACCOUNT_1:", u1)
        print("ACCOUNT_1_ACTIVE_PROGRAM:", roadmap1["active_program"]["title"] if roadmap1["active_program"] else None, "COMPLETED:", roadmap1["current_program_completed"])
        print("ACCOUNT_1_NEXT_READY_SUBJECTS:", [s["title"] for s in roadmap1["ready_now_subjects"][:4]])
        print("ACCOUNT_1_ALTERNATIVE_PROGRAMS:", [(p["title"], f"{p['completed_courses']}/{p['total_courses']}") for p in roadmap1["alternative_programs"][:4]])
        print("ACCOUNT_2:", u2)
        print("ACCOUNT_2_WARNINGS:", u2_notifs)
    finally:
        conn.close()


if __name__ == "__main__":
    main()
