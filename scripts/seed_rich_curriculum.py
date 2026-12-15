"""Chạy nạp khóa học, tài liệu học, bài tập, tiên quyết & chương trình đào tạo vào DB đang cấu hình."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from services.db_adapter import open_db_connection
from services.learning_ecosystem import ensure_learning_ecosystem_tables, get_learning_roadmap_and_programs
from services.curriculum_seed import seed_rich_curriculum


def main():
    db_path = os.path.join(ROOT, "elearning.db")
    conn = open_db_connection(db_path)
    try:
        ensure_learning_ecosystem_tables(conn)
        summary = seed_rich_curriculum(conn)
        print("SEED_BACKEND:", getattr(conn, "backend", "unknown"))
        print("SEED_SUMMARY:", summary)

        total_courses = conn.execute("SELECT COUNT(*) FROM courses").fetchone()[0]
        total_lessons = conn.execute("SELECT COUNT(*) FROM lessons").fetchone()[0]
        total_mats = conn.execute("SELECT COUNT(*) FROM lesson_materials").fetchone()[0]
        total_exs = conn.execute("SELECT COUNT(*) FROM lesson_exercises").fetchone()[0]
        total_prereqs = conn.execute("SELECT COUNT(*) FROM course_prerequisites").fetchone()[0]
        total_progs = conn.execute("SELECT COUNT(*) FROM training_programs").fetchone()[0]
        print(
            f"DB_TOTALS: courses={total_courses}, lessons={total_lessons}, "
            f"materials={total_mats}, exercises={total_exs}, "
            f"prereqs={total_prereqs}, programs={total_progs}"
        )

        # Kiểm tra lộ trình AI cho 1 học viên mẫu
        sample_user = conn.execute("SELECT id, name FROM users WHERE is_admin=0 ORDER BY id ASC").fetchone()
        if sample_user:
            roadmap = get_learning_roadmap_and_programs(conn, sample_user["id"])
            print(
                f"AI_ROADMAP_SAMPLE (user={sample_user['name']}): "
                f"ready_now={len(roadmap['ready_now_subjects'])}, "
                f"locked_by_prereq={len(roadmap['locked_by_prereq_subjects'])}, "
                f"programs={len(roadmap['programs'])}"
            )
            for s in roadmap["required_subjects"][:8]:
                state = "OPEN" if s["can_learn_now"] else "LOCKED"
                print(f"  #{s['roadmap_order']} [{state}] {s['title']} | {s['priority_reason']}")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
