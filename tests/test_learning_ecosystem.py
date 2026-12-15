import json
import os
import tempfile
import unittest
from datetime import datetime, timedelta

import app as app_module


class LearningEcosystemTest(unittest.TestCase):
    def setUp(self):
        self.tempdir = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.tempdir.name, "ecosystem_test.db")
        self.old_db = app_module.DB
        app_module.DB = self.db_path
        app_module.app.config["TESTING"] = True
        app_module.init_db()
        self.client = app_module.app.test_client()

    def tearDown(self):
        app_module.DB = self.old_db
        self.tempdir.cleanup()

    def _login(self, email, password="123456"):
        res = self.client.post("/login", data={"email": email, "password": password}).get_json()
        self.assertTrue(res["success"], f"Login failed for {email}: {res}")
        return res

    def _login_admin(self):
        conn = app_module.get_db()
        conn.execute(
            "UPDATE users SET password=? WHERE email='admin@educonnect.vn'",
            (app_module.generate_password_hash("admin123"),),
        )
        conn.commit()
        conn.close()
        return self._login("admin@educonnect.vn", "admin123")

    def test_study_gate_requires_materials_and_video_before_quiz(self):
        self._login("binh.tran@educonnect.vn")
        # Thêm video_url cho bài học 1 để kiểm tra cả điều kiện video + tài liệu
        conn = app_module.get_db()
        conn.execute("UPDATE lessons SET video_url='https://example.com/lesson1.mp4' WHERE id=1")
        conn.commit()
        conn.close()

        # Enroll course 1 (binh.tran has 3.8M balance)
        enr = self.client.post("/enroll/1").get_json()
        self.assertTrue(enr["success"])

        # Chưa xem tài liệu & video -> bị chặn khi nộp quiz
        blocked = self.client.post(
            "/submit-lesson-quiz",
            data={"lesson_id": 1, "answers_json": json.dumps({"1": "C", "2": "B", "3": "D"})},
        )
        self.assertEqual(blocked.status_code, 403)
        self.assertEqual(blocked.get_json()["error_code"], "STUDY_PREREQUISITE_NOT_MET")

        # Xem 2 tài liệu của bài 1 (chưa xem video -> vẫn chưa mở khóa)
        conn = app_module.get_db()
        mat_ids = [r["id"] for r in conn.execute("SELECT id FROM lesson_materials WHERE lesson_id=1").fetchall()]
        conn.close()
        self.assertTrue(len(mat_ids) >= 1)

        for mid in mat_ids:
            tr = self.client.post("/api/lesson/track-study", json={"lesson_id": 1, "material_id": mid}).get_json()
            self.assertTrue(tr["success"])
        self.assertFalse(tr["data"]["can_take_quiz"])

        # Xác nhận đã xem video -> mở khóa quiz
        tr_vid = self.client.post(
            "/api/lesson/track-study",
            json={"lesson_id": 1, "video_watched": True, "video_progress_pct": 100, "watch_seconds": 30},
        ).get_json()
        self.assertTrue(tr_vid["success"])
        self.assertTrue(tr_vid["data"]["can_take_quiz"])

        # Bây giờ nộp quiz thành công
        ok_quiz = self.client.post(
            "/submit-lesson-quiz",
            data={"lesson_id": 1, "answers_json": json.dumps({"1": "C", "2": "B", "3": "D"}), "elapsed_seconds": 25},
        )
        self.assertEqual(ok_quiz.status_code, 200)
        payload = ok_quiz.get_json()
        self.assertTrue(payload["success"])
        self.assertEqual(payload["data"]["score_pct"], 100)
        self.assertIn("rank_info", payload["data"])
        self.assertIn("evaluation", payload["data"])

    def test_inactivity_3_warnings_cancels_course_and_review_flow(self):
        # Cho học viên id=2 (Trần Thị Bình) đăng ký khóa 1 & 3, hoàn thành bài 1 trước khi bỏ học 12 ngày
        self._login("binh.tran@educonnect.vn")
        self.assertTrue(self.client.post("/enroll/1").get_json()["success"])
        self.assertTrue(self.client.post("/enroll/3").get_json()["success"])
        self.assertTrue(self.client.post("/mark-lesson-complete", data={"lesson_id": 1}).get_json()["success"])
        self.client.get("/logout")

        # Đặt học viên id=2 (Trần Thị Bình) không hoạt động 12 ngày
        conn = app_module.get_db()
        old_dt = (datetime.now() - timedelta(days=12)).strftime("%Y-%m-%d %H:%M:%S")
        conn.execute("UPDATE users SET last_activity_at=?, created_at=? WHERE id=2", (old_dt, old_dt))
        conn.execute("UPDATE enrollments SET enrolled_at=? WHERE user_id=2", (old_dt,))
        conn.execute("UPDATE lesson_progress SET completed_at=? WHERE user_id=2", (old_dt,))
        conn.commit()
        conn.close()

        self._login_admin()

        # Lần 1, 2, 3 gửi cảnh báo; Lần 4 hủy kết quả các môn bị nhắc nhở (KHÔNG cấm tài khoản)
        for expected_warn in (1, 2, 3):
            scan = self.client.post("/admin/users/run-ai-monitor").get_json()
            self.assertTrue(scan["success"])
            conn = app_module.get_db()
            u = conn.execute("SELECT inactivity_warnings, is_blocked FROM users WHERE id=2").fetchone()
            conn.close()
            self.assertEqual(u["inactivity_warnings"], expected_warn)
            self.assertEqual(u["is_blocked"], 0)

        # Lần 4: sau 3 lần thông báo vẫn không hoạt động -> hủy kết quả môn học, tài khoản vẫn đăng nhập được
        scan4 = self.client.post("/admin/users/run-ai-monitor").get_json()
        self.assertTrue(scan4["success"])
        conn = app_module.get_db()
        u = conn.execute("SELECT inactivity_warnings, is_blocked FROM users WHERE id=2").fetchone()
        notifs = conn.execute("SELECT notif_type, warning_step FROM ai_notifications WHERE user_id=2 ORDER BY id ASC").fetchall()
        lp_cnt = conn.execute("SELECT COUNT(*) FROM lesson_progress WHERE user_id=2").fetchone()[0]
        reqs = conn.execute("SELECT id, course_id, status FROM course_review_requests WHERE user_id=2 ORDER BY course_id ASC").fetchall()
        conn.close()
        self.assertEqual(u["is_blocked"], 0)
        self.assertEqual(lp_cnt, 0)
        self.assertEqual(len(reqs), 2)
        self.assertTrue(all(r["status"] == "awaiting_appeal" for r in reqs))
        self.assertIn("course_cancelled", [n["notif_type"] for n in notifs])

        # Tài khoản KHÔNG bị cấm: đăng nhập bình thường trên cả Web và Mobile
        self.client.get("/logout")
        ok_login = self.client.post("/login", data={"email": "binh.tran@educonnect.vn", "password": "123456"}).get_json()
        self.assertTrue(ok_login["success"])
        ok_mobile = self.client.post("/api/mobile/auth/login", data={"email": "binh.tran@educonnect.vn", "password": "123456"})
        self.assertEqual(ok_mobile.status_code, 200)

        # Khi vào xem bài học của môn bị hủy -> chuyển sang trang xem xét & chặn đánh dấu hoàn thành
        lesson_page = self.client.get("/xem-bai-hoc/1")
        self.assertEqual(lesson_page.status_code, 302)
        self.assertIn("/xem-xet-mon-hoc/1", lesson_page.headers.get("Location", ""))
        review_page = self.client.get("/xem-xet-mon-hoc/1")
        self.assertEqual(review_page.status_code, 200)
        blocked_mark = self.client.post("/mark-lesson-complete", data={"lesson_id": 1})
        self.assertEqual(blocked_mark.status_code, 403)
        self.assertEqual(blocked_mark.get_json()["error_code"], "COURSE_RESULT_CANCELLED")

        # Học viên ấn vào xem và gửi lý do xem xét cho cả 2 môn
        req1 = self.client.post("/api/courses/1/review-request", json={"reason": "Em bị ốm phải nằm viện 10 ngày, xin được học lại."}).get_json()
        req3 = self.client.post("/api/courses/3/review-request", json={"reason": "Em bận việc cá nhân đột xuất."}).get_json()
        self.assertTrue(req1["success"])
        self.assertTrue(req3["success"])
        req1_id = req1["request"]["id"]
        req3_id = req3["request"]["id"]

        # Giảng viên / Admin duyệt môn 1 -> được học lại ngay mà không phải đăng ký lại
        self.client.get("/logout")
        self._login_admin()
        app_res = self.client.post(f"/api/courses/1/review-requests/{req1_id}/decide", json={"decision": "approve", "reviewer_note": "Đồng ý cho học lại"}).get_json()
        self.assertTrue(app_res["success"])
        self.assertEqual(app_res["decision"], "approved")

        # Giảng viên / Admin KHÔNG duyệt môn 3 -> xóa enrollment môn 3, buộc đăng ký lại từ đầu
        rej_res = self.client.post(f"/api/courses/3/review-requests/{req3_id}/decide", json={"decision": "reject", "reviewer_note": "Chưa đủ lý do chính đáng"}).get_json()
        self.assertTrue(rej_res["success"])
        self.assertEqual(rej_res["decision"], "rejected")

        conn = app_module.get_db()
        enr1 = conn.execute("SELECT id FROM enrollments WHERE user_id=2 AND course_id=1").fetchone()
        enr3 = conn.execute("SELECT id FROM enrollments WHERE user_id=2 AND course_id=3").fetchone()
        conn.close()
        self.assertIsNotNone(enr1)
        self.assertIsNone(enr3)

        # Học viên đăng nhập lại: môn 1 học được ngay, môn 3 buộc phải đăng ký lại từ đầu
        self.client.get("/logout")
        self._login("binh.tran@educonnect.vn")
        self.assertTrue(self.client.post("/mark-lesson-complete", data={"lesson_id": 1}).get_json()["success"])
        re_enroll3 = self.client.post("/enroll/3").get_json()
        self.assertTrue(re_enroll3["success"])

    def test_makeup_study_recovers_warnings_and_improves_score(self):
        # Đặt học viên id=3 không hoạt động 6 ngày -> bị nhắc 2 lần
        conn = app_module.get_db()
        old_dt = (datetime.now() - timedelta(days=6)).strftime("%Y-%m-%d %H:%M:%S")
        conn.execute("UPDATE users SET last_activity_at=?, created_at=? WHERE id=3", (old_dt, old_dt))
        conn.commit()
        conn.close()

        self._login_admin()
        self.client.post("/admin/users/run-ai-monitor")
        self.client.post("/admin/users/run-ai-monitor")
        conn = app_module.get_db()
        before = conn.execute("SELECT inactivity_warnings, reliability_score FROM users WHERE id=3").fetchone()
        conn.close()
        self.assertEqual(before["inactivity_warnings"], 2)

        # Học viên đăng nhập và học bù khi đang bị nhắc nhở -> gỡ cảnh báo & tăng độ tin cậy
        self.client.get("/logout")
        self._login("cuong.le@educonnect.vn")
        makeup = self.client.post(
            "/api/ai/makeup-study",
            json={"title": "Học bù bài bị gián đoạn", "study_minutes": 25},
        ).get_json()
        self.assertTrue(makeup["success"])
        self.assertTrue(makeup["data"]["recovered"])
        self.assertEqual(makeup["data"]["cleared_warnings"], 2)
        self.assertEqual(makeup["data"]["warnings"], 0)
        self.assertGreater(makeup["data"]["evaluation"]["reliability_score"], before["reliability_score"])

        conn = app_module.get_db()
        after = conn.execute("SELECT inactivity_warnings, is_blocked FROM users WHERE id=3").fetchone()
        rec_notif = conn.execute(
            "SELECT COUNT(*) FROM ai_notifications WHERE user_id=3 AND notif_type='warning_recovered'"
        ).fetchone()[0]
        rec_log = conn.execute(
            "SELECT COUNT(*) FROM learner_monitoring_logs WHERE user_id=3 AND event_type='makeup_study_recovery'"
        ).fetchone()[0]
        conn.close()
        self.assertEqual(after["inactivity_warnings"], 0)
        self.assertEqual(after["is_blocked"], 0)
        self.assertEqual(rec_notif, 1)
        self.assertEqual(rec_log, 1)

    def test_rank_upgrade_leaderboard_and_user_evaluation(self):
        self._login("cuong.le@educonnect.vn")
        # Tích lũy XP qua nhiều phiên học ở nhà + bonus/hoàn thành bài để đủ mốc Bạc (>=250 XP)
        conn = app_module.get_db()
        conn.execute("UPDATE users SET bonus_xp=260 WHERE id=3")
        conn.commit()
        conn.close()

        rank_before = self.client.get("/api/student/rank").get_json()
        self.assertTrue(rank_before["success"])
        self.assertTrue(rank_before["data"]["can_upgrade"])

        up = self.client.post("/api/student/upgrade-rank").get_json()
        self.assertTrue(up["success"])
        self.assertEqual(up["rank_info"]["current_rank"]["key"], "silver")

        # Kiểm tra bảng xếp hạng web + API
        lb_page = self.client.get("/bang-xep-hang")
        self.assertEqual(lb_page.status_code, 200)
        lb_api = self.client.get("/api/leaderboard").get_json()
        self.assertTrue(lb_api["success"])
        self.assertTrue(len(lb_api["data"]["leaderboard"]) >= 3)

        # Admin đánh giá độ tin cậy và chất lượng
        self.client.get("/logout")
        self._login_admin()
        ev = self.client.post(
            "/admin/users/evaluate/3",
            data={"reliability_rating": 95, "quality_rating": 92, "comment": "Học viên tích cực"},
        ).get_json()
        self.assertTrue(ev["success"])
        self.assertGreater(ev["data"]["reliability_score"], 70)
        self.assertGreater(ev["data"]["quality_score"], 60)

    def test_prerequisites_interest_and_alternative_programs(self):
        self._login("binh.tran@educonnect.vn")
        # Bấm quan tâm khóa 3
        inter = self.client.post("/api/courses/3/interest", data={"type": "bookmark"}).get_json()
        self.assertTrue(inter["success"])
        self.assertTrue(inter["interested"])
        self.assertEqual(inter["interest_count"], 1)

        # Kiểm tra AI roadmap: khóa 1 (tiên quyết) phải đứng trước khóa 2 (SEO)
        profile = self.client.get("/api/ai/personalization").get_json()["data"]
        subjects = profile["roadmap"]["required_subjects"]
        order_map = {s["id"]: s["roadmap_order"] for s in subjects}
        self.assertIn(1, order_map)
        self.assertIn(2, order_map)
        self.assertLess(order_map[1], order_map[2])

        # Khóa 2 đang bị khóa bởi tiên quyết khóa 1
        seo_item = next(s for s in subjects if s["id"] == 2)
        self.assertFalse(seo_item["can_learn_now"])

        # Giả lập học xong toàn bộ 6 khóa -> AI đề xuất chương trình đào tạo khác / nâng cao
        conn = app_module.get_db()
        for cid in (1, 2, 3, 4, 5, 6):
            conn.execute("INSERT OR REPLACE INTO enrollments (user_id, course_id, progress) VALUES (2, ?, 100)", (cid,))
        conn.commit()
        conn.close()

        done_profile = self.client.get("/api/ai/personalization").get_json()["data"]
        self.assertTrue(done_profile["roadmap"]["all_courses_completed"])
        self.assertTrue(len(done_profile["roadmap"]["external_next_programs"]) >= 1)

    def test_monitoring_and_home_study_features(self):
        self._login("binh.tran@educonnect.vn")
        # Giám sát heartbeat + tab_switch
        hb = self.client.post("/api/monitoring/heartbeat", json={"lesson_id": 1, "duration_seconds": 60}).get_json()
        self.assertTrue(hb["success"])
        self.assertGreaterEqual(hb["data"]["total_study_minutes"], 1.0)

        ts = self.client.post(
            "/api/monitoring/event",
            json={"event_type": "tab_switch", "lesson_id": 1, "details": "Chuyển tab khi học"},
        ).get_json()
        self.assertTrue(ts["success"])
        self.assertLess(ts["data"]["focus_score"], 100)

        # Về nhà học tập: cài đặt mục tiêu, thêm việc, ghi nhận phiên học, đồng bộ ghi chú, tải gói offline
        st = self.client.post(
            "/api/home-study/settings",
            json={"daily_goal_minutes": 60, "preferred_study_time": "20:30", "home_reminder_enabled": 1},
        ).get_json()
        self.assertTrue(st["success"])
        self.assertEqual(st["data"]["settings"]["daily_goal_minutes"], 60)

        task = self.client.post("/api/home-study/task", json={"title": "Ôn tập HTML5 ở nhà"}).get_json()
        self.assertTrue(task["success"])

        sess = self.client.post(
            "/api/home-study/session",
            json={"title": "Học buổi tối", "study_minutes": 35},
        ).get_json()
        self.assertTrue(sess["success"])
        self.assertEqual(sess["data"]["home_study"]["settings"]["home_streak"], 1)
        self.assertGreaterEqual(sess["data"]["home_study"]["today_minutes"], 35)

        note_save = self.client.post("/api/lesson/1/note", json={"content": "Ghi chú mang về nhà"}).get_json()
        self.assertTrue(note_save["success"])
        note_get = self.client.get("/api/lesson/1/note").get_json()
        self.assertEqual(note_get["data"]["content"], "Ghi chú mang về nhà")

        pack = self.client.get("/lesson/1/download-pack")
        self.assertEqual(pack.status_code, 200)
        self.assertIn("Ghi chú mang về nhà", pack.get_data(as_text=True))


if __name__ == "__main__":
    unittest.main()
