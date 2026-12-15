import json
import os
import time
from datetime import datetime
from pathlib import Path
from urllib import error as urlerror
from urllib import request as urlrequest

_ROOT_DIR = Path(__file__).resolve().parent.parent
_ENV_PATH = _ROOT_DIR / ".env"
_LOADED_ENV_MTIME = None
_ENV_FILE_MANAGED_KEYS = set()


def load_project_env():
    """Tải biến môi trường từ file .env ở thư mục gốc nếu có (không ghi đè test env)."""
    global _LOADED_ENV_MTIME
    if not _ENV_PATH.exists():
        return
    try:
        mtime = _ENV_PATH.stat().st_mtime
        if _LOADED_ENV_MTIME == mtime:
            return
        for raw_line in _ENV_PATH.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, val = line.split("=", 1)
            key = key.strip()
            val = val.strip().strip('"').strip("'")
            if not key:
                continue
            # Giá trị khác rỗng trong file .env được ưu tiên áp dụng cho dự án EduConnect
            if val:
                os.environ[key] = val
                _ENV_FILE_MANAGED_KEYS.add(key)
            elif key in _ENV_FILE_MANAGED_KEYS:
                os.environ.pop(key, None)
                _ENV_FILE_MANAGED_KEYS.discard(key)
        _LOADED_ENV_MTIME = mtime
    except Exception:
        pass

from services.learning_ecosystem import (
    compute_user_evaluation,
    compute_user_xp_and_rank,
    ensure_learning_ecosystem_tables,
    evaluate_user_inactivity,
    get_home_study_dashboard,
    get_learning_roadmap_and_programs,
    get_user_course_review_map,
    get_user_inactivity_days,
    get_user_monitoring_summary,
)

# =============================================================================
# AI PERSONALIZATION SERVICE
# -----------------------------------------------------------------------------
# Module này chỉ chứa logic AI nghiệp vụ (không chứa Flask route):
# 1) Phân tích dữ liệu học tập từ DB
# 2) Tính risk score/segment
# 3) Sinh gợi ý bài học/khóa học/kế hoạch
# 4) Sinh coach message theo hybrid mode:
#    - Cloud AI (Claude hoặc Gemini) nếu khả dụng — chọn bằng AI_CLOUD_PROVIDER
#    - Fallback rule_engine nội bộ khi cloud lỗi/không cấu hình
# =============================================================================


def parse_db_datetime(value):
    """Parse datetime text from SQLite safely."""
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


def generate_internal_coach_message(ai_profile):
    """Free/offline coach message based on user behavior metrics."""
    t0 = time.perf_counter()
    risk = ai_profile.get("risk_level", "low")
    segment = ai_profile.get("segment", "steady")
    inactivity_days = ai_profile.get("inactivity_days", 0)
    avg_progress = ai_profile.get("avg_progress", 0)
    next_lessons = ai_profile.get("next_lessons", [])
    next_steps = ai_profile.get("next_steps", [])
    roadmap = ai_profile.get("roadmap", {}) or {}
    inactivity_status = ai_profile.get("inactivity_status", {}) or {}
    warnings = int(inactivity_status.get("warnings", 0) or 0)

    focus_line = "Mục tiêu tuần này: duy trì đều 30-45 phút mỗi ngày."
    if risk == "high":
        focus_line = "Mục tiêu tuần này: khôi phục nhịp học bằng 1 bài/ngày trong 7 ngày."
    elif risk == "medium":
        focus_line = "Mục tiêu tuần này: hoàn thành ít nhất 3 bài để kéo tiến độ lên ổn định."
    elif segment == "fast_track":
        focus_line = "Mục tiêu tuần này: tăng tốc hoàn thành 1 mốc lớn và bắt đầu 1 chủ đề nâng cao."

    if roadmap.get("all_courses_completed"):
        alt_progs = roadmap.get("alternative_programs") or roadmap.get("external_next_programs") or []
        next_prog_title = alt_progs[0].get("title") if alt_progs else "chương trình đào tạo nâng cao"
        first_action = f"Chúc mừng! Bạn đã học xong hết các môn hiện tại. Hãy chuyển sang '{next_prog_title}'."
    elif next_lessons:
        lesson = next_lessons[0]
        first_action = (
            f"Bước đầu tiên hôm nay: học ngay bài '{lesson.get('lesson_title', 'bài kế tiếp')}' "
            f"trong khóa '{lesson.get('course_title', 'khóa hiện tại')}'."
        )
    elif roadmap.get("ready_now_subjects"):
        top_subj = roadmap["ready_now_subjects"][0]
        first_action = (
            f"Môn ưu tiên học trước: '{top_subj.get('title')}' "
            f"({top_subj.get('priority_reason', 'Phù hợp lộ trình')})."
        )
    else:
        first_action = "Bước đầu tiên hôm nay: mở lại khóa đang học và hoàn thành 1 bài ngắn."

    nudge = "Bạn đang đi đúng hướng, chỉ cần giữ nhịp đều là sẽ thấy tiến bộ rõ rệt."
    if warnings >= 3:
        nudge = "⚠️ Bạn đã nhận đủ 3 lần cảnh báo không hoạt động — hãy học ngay để tránh bị AI tự động khóa tài khoản."
    elif warnings > 0:
        nudge = f"⚠️ Hệ thống đã gửi {warnings}/3 cảnh báo ít hoạt động. Hãy hoàn thành 1 bài ngay hôm nay."
    elif inactivity_days >= 5:
        nudge = "Bạn đã gián đoạn vài ngày, hãy bắt đầu lại bằng mục tiêu thật nhỏ để lấy đà."

    details = next_steps[0] if next_steps else "Ưu tiên hoàn thành môn tiên quyết và khóa có độ quan tâm cao trước."
    message = (
        f"AI nội bộ phân tích thấy tiến độ trung bình của bạn đang ở {avg_progress}%.\n"
        f"{focus_line}\n"
        f"{first_action}\n"
        f"Gợi ý trọng tâm: {details}\n"
        f"{nudge}"
    )
    latency_ms = max(1, int(round((time.perf_counter() - t0) * 1000)))
    return {
        "text": message,
        "source": "rule_engine",
        "enabled": True,
        "model": "rule_engine_v1 (Decision List + Risk f1/f2/f3)",
        "latency_ms": latency_ms,
    }


def _build_coach_prompt(ai_profile):
    rank_info = ai_profile.get("rank_info") or {}
    curr_rank = (rank_info.get("current_rank") or {}).get("name", "Đồng")
    xp = rank_info.get("xp", 0)
    ev = ai_profile.get("evaluation") or {}
    reliability = ev.get("reliability_score", 80)
    quality = ev.get("quality_score", 75)
    roadmap = ai_profile.get("roadmap") or {}
    ready_titles = [
        f"{s.get('title')} ({s.get('priority_reason', '')})"
        for s in (roadmap.get("ready_now_subjects") or [])[:2]
    ]
    next_lessons = ai_profile.get("next_lessons") or []
    next_lesson_str = (
        f"{next_lessons[0].get('lesson_title')} - {next_lessons[0].get('course_title')}"
        if next_lessons
        else "Chưa có bài kế tiếp đang dở"
    )
    alt_progs = roadmap.get("alternative_programs") or roadmap.get("external_next_programs") or []
    next_prog_str = alt_progs[0].get("title") if alt_progs else "Không có"
    inactivity = ai_profile.get("inactivity_status") or {}
    warnings = int(inactivity.get("warnings", 0) or 0)

    return (
        "Bạn là AI Coach học tập nâng cao của nền tảng EduConnect. "
        "Hãy viết lời khuyên bằng tiếng Việt (5-7 dòng rõ ý, không dùng ký hiệu markdown như ** hay #), "
        "xưng hô thân thiện, phân tích SÂU nguyên nhân dựa trên số liệu thật và đề xuất chiến lược học cụ thể hơn hẳn mẫu nhắc thông thường:\n"
        f"- Phân nhóm: {ai_profile.get('segment')}, Tiến độ TB: {ai_profile.get('avg_progress')}%, "
        f"Risk Score: {ai_profile.get('risk_score')}/100 ({ai_profile.get('risk_level')}), "
        f"Số ngày ít hoạt động: {ai_profile.get('inactivity_days')} ngày, Cảnh báo hiện tại: {warnings}/3.\n"
        f"- Khóa đã xong: {ai_profile.get('completed_count')}, Đang học: {ai_profile.get('in_progress_count')}, Chậm tiến độ: {ai_profile.get('stalled_count')}.\n"
        f"- Rank: {curr_rank} ({xp} XP), Độ tin cậy: {reliability}/100, Chất lượng: {quality}/100.\n"
        f"- Bài học kế tiếp: {next_lesson_str}.\n"
        f"- Môn sẵn sàng theo lộ trình tiên quyết: {', '.join(ready_titles) if ready_titles else 'Đã hoàn tất hoặc đang chờ mở khóa'}.\n"
        f"- Chương trình gợi ý tiếp theo (nếu xong hết): {next_prog_str}.\n"
        "Cấu trúc trả lời gồm 3 phần ngắn gọn: (1) Đánh giá tổng quan tâm lý & kỷ luật học tập, "
        "(2) Chiến lược học cụ thể trong tuần này (thời lượng/ngày + ưu tiên Study Gate/học bù nếu có cảnh báo), "
        "(3) Bước hành động ngay hôm nay gắn đúng tên bài/khóa học."
    )


def generate_claude_coach_message(ai_profile, logger):
    """Try cloud AI (Anthropic Claude). Return None when unavailable/fails."""
    load_project_env()
    t0 = time.perf_counter()
    api_key = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    model = os.environ.get("CLAUDE_MODEL", "claude-3-5-haiku-20241022").strip() or "claude-3-5-haiku-20241022"
    if not api_key:
        return None

    prompt = _build_coach_prompt(ai_profile)
    payload = {
        "model": model,
        "max_tokens": 350,
        "messages": [{"role": "user", "content": prompt}],
    }
    req = urlrequest.Request(
        "https://api.anthropic.com/v1/messages",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
        },
        method="POST",
    )
    try:
        with urlrequest.urlopen(req, timeout=15) as resp:
            body = json.loads(resp.read().decode("utf-8"))
        content = body.get("content", [])
        if content and content[0].get("text"):
            return {
                "text": content[0]["text"].strip(),
                "source": "claude",
                "enabled": True,
                "model": model,
                "latency_ms": max(1, int(round((time.perf_counter() - t0) * 1000))),
            }
    except urlerror.HTTPError as e:
        try:
            err_body = e.read().decode("utf-8", errors="ignore")
        except Exception:
            err_body = ""
        logger.warning("Claude HTTPError %s: %s", getattr(e, "code", "unknown"), err_body[:500])
        return None
    except (urlerror.URLError, TimeoutError, OSError, json.JSONDecodeError) as e:
        logger.warning("Claude request error: %s", str(e))
        return None
    return None


def generate_gemini_coach_message(ai_profile, logger, return_error=False):
    """Try cloud AI (Google Gemini). Return None (or diagnostic dict if return_error=True) when unavailable/fails."""
    load_project_env()
    t0 = time.perf_counter()
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    configured_model = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite").strip() or "gemini-3.5-flash-lite"
    if not api_key:
        if return_error:
            return {
                "text": "",
                "source": "gemini",
                "enabled": False,
                "model": configured_model,
                "latency_ms": 0,
                "error": "Chưa cấu hình GEMINI_API_KEY trong file .env hoặc biến môi trường.",
            }
        return None

    prompt = _build_coach_prompt(ai_profile)
    candidate_models = []
    for m in (configured_model, "gemini-3.5-flash-lite", "gemini-3.8-flash", "gemini-3.6-flash"):
        if m and m not in candidate_models:
            candidate_models.append(m)

    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.6, "maxOutputTokens": 700},
    }

    last_err = ""
    for gemini_model in candidate_models:
        endpoint = f"https://generativelanguage.googleapis.com/v1beta/models/{gemini_model}:generateContent"
        req = urlrequest.Request(
            endpoint,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "x-goog-api-key": api_key,
            },
            method="POST",
        )
        try:
            with urlrequest.urlopen(req, timeout=18) as resp:
                body = json.loads(resp.read().decode("utf-8"))
            candidates = body.get("candidates", [])
            if candidates:
                parts = candidates[0].get("content", {}).get("parts", [])
                if parts and parts[0].get("text"):
                    return {
                        "text": parts[0]["text"].strip(),
                        "source": "gemini",
                        "enabled": True,
                        "model": gemini_model,
                        "latency_ms": max(1, int(round((time.perf_counter() - t0) * 1000))),
                    }
            last_err = f"Gemini ({gemini_model}) không trả về nội dung văn bản."
        except urlerror.HTTPError as e:
            code = getattr(e, "code", "unknown")
            try:
                err_body = e.read().decode("utf-8", errors="ignore")
            except Exception:
                err_body = ""
            logger.warning("Gemini (%s) HTTPError %s: %s", gemini_model, code, err_body[:500])
            last_err = f"Gemini API lỗi HTTP {code} ({gemini_model}): {err_body[:180]}"
            # Nếu 404 (model ngừng mở), 503 (quá tải tạm thời) hoặc 429, thử model dự phòng kế tiếp
            if code in (404, 503, 429):
                continue
            break
        except (urlerror.URLError, TimeoutError, OSError, json.JSONDecodeError) as e:
            logger.warning("Gemini (%s) request error: %s", gemini_model, str(e))
            last_err = f"Lỗi kết nối tới Gemini API: {str(e)}"
            if "timed out" in str(e).lower() or isinstance(e, TimeoutError):
                continue
            break

    if return_error:
        return {
            "text": "",
            "source": "gemini",
            "enabled": False,
            "model": configured_model,
            "latency_ms": max(1, int(round((time.perf_counter() - t0) * 1000))),
            "error": last_err or "Không thể gọi Gemini API.",
        }
    return None


def generate_cloud_coach_message(ai_profile, logger):
    """
    Gọi cloud AI theo AI_CLOUD_PROVIDER:
    - claude: chỉ Claude
    - gemini: chỉ Gemini
    - auto (mặc định): ưu tiên Claude nếu có ANTHROPIC_API_KEY, sau đó Gemini
    """
    provider = os.environ.get("AI_CLOUD_PROVIDER", "auto").strip().lower()
    if provider == "claude":
        return generate_claude_coach_message(ai_profile, logger)
    if provider == "gemini":
        return generate_gemini_coach_message(ai_profile, logger)

    coach = generate_claude_coach_message(ai_profile, logger)
    if coach:
        return coach
    return generate_gemini_coach_message(ai_profile, logger)


def generate_ai_personalization(user_id, get_db, logger, mode_override=None):
    """
    Build AI personalization profile from user behavior.

    This service is intentionally isolated from Flask routes so it is
    easier to read, test, and extend independently.
    """
    load_project_env()
    # B1: đọc dữ liệu nền từ DB (enrollments, lesson_progress, courses...)
    conn = get_db()
    ensure_learning_ecosystem_tables(conn)
    enrolled = conn.execute(
        "SELECT e.course_id, e.progress, c.title, c.category_id, c.level, c.price, c.total_lessons "
        "FROM enrollments e JOIN courses c ON e.course_id=c.id "
        "WHERE e.user_id=?",
        (user_id,),
    ).fetchall()

    completed_count = 0
    in_progress_count = 0
    stalled_count = 0
    avg_progress = 0
    category_scores = {}
    level_scores = {}

    if enrolled:
        total_progress = 0
        for row in enrolled:
            progress = int(row["progress"] or 0)
            total_progress += progress
            if progress >= 100:
                completed_count += 1
            elif progress > 0:
                in_progress_count += 1
            else:
                stalled_count += 1

            cat = row["category_id"]
            lvl = row["level"] or "beginner"
            if cat:
                category_scores[cat] = category_scores.get(cat, 0) + max(progress, 20)
            level_scores[lvl] = level_scores.get(lvl, 0) + max(progress, 20)

        avg_progress = round(total_progress / len(enrolled))

    # B2: phân loại nhóm học viên dựa vào tiến độ tổng quan.
    if not enrolled:
        learner_segment = "new"
    elif avg_progress >= 70 and completed_count >= 2:
        learner_segment = "fast_track"
    elif stalled_count >= max(1, len(enrolled) // 2):
        learner_segment = "at_risk"
    else:
        learner_segment = "steady"

    focus_category_ids = [k for k, _ in sorted(category_scores.items(), key=lambda x: x[1], reverse=True)[:2]]
    focus_levels = [k for k, _ in sorted(level_scores.items(), key=lambda x: x[1], reverse=True)[:2]]

    category_filter = ""
    params = []
    if focus_category_ids:
        placeholders = ",".join(["?"] * len(focus_category_ids))
        category_filter = f" AND c.category_id IN ({placeholders}) "
        params.extend(focus_category_ids)

    # B3: Lộ trình môn cần học theo tiên quyết, số lượng & độ quan tâm + chương trình đào tạo
    roadmap = get_learning_roadmap_and_programs(conn, user_id)
    recommendations = [
        {
            "id": s["id"],
            "title": s["title"],
            "price": s["price"],
            "level": s["level"],
            "total_students": s["total_students"],
            "interest_count": s["interest_count"],
            "rating": s["rating"],
            "category_name": s["category_name"],
            "instructor_name": s["instructor_name"],
            "priority_score": s["priority_score"],
            "priority_reason": s["priority_reason"],
            "can_learn_now": s["can_learn_now"],
            "unmet_mandatory": s["unmet_mandatory"],
            "is_bookmarked": s["is_bookmarked"],
        }
        for s in roadmap["required_subjects"]
        if not s["is_enrolled"]
    ][:6]

    inactivity_days = get_user_inactivity_days(conn, user_id)
    inactivity_status = evaluate_user_inactivity(conn, user_id, cycle_advance=False)
    rank_info = compute_user_xp_and_rank(conn, user_id)
    evaluation = compute_user_evaluation(conn, user_id)
    monitoring = get_user_monitoring_summary(conn, user_id)
    home_study = get_home_study_dashboard(conn, user_id)
    course_reviews = list(get_user_course_review_map(conn, user_id).values())
    cancelled_courses = [r for r in course_reviews if r["status"] in ("awaiting_appeal", "pending")]
    rejected_courses = [r for r in course_reviews if r["status"] == "rejected"]
    notif_rows = conn.execute(
        "SELECT id, notif_type, title, message, warning_step, is_read, created_at "
        "FROM ai_notifications WHERE user_id=? ORDER BY id DESC LIMIT 10",
        (user_id,),
    ).fetchall()
    inactivity_status["notifications"] = [dict(n) for n in notif_rows]
    inactivity_status["unread_count"] = sum(1 for n in notif_rows if not n["is_read"])

    # B4: tính điểm rủi ro bỏ học (risk_score 0-100).
    total_enrolled = len(enrolled)
    stalled_ratio = (stalled_count / total_enrolled) if total_enrolled else 0
    risk_score = 0
    if total_enrolled:
        risk_score += max(0, 60 - avg_progress) * 0.6
        risk_score += stalled_ratio * 35
        if inactivity_days > 3:
            risk_score += min(35, (inactivity_days - 3) * 2.2)
        if completed_count >= 2 and avg_progress >= 70:
            risk_score -= 15
    risk_score = max(0, min(100, round(risk_score)))

    if risk_score >= 70:
        risk_level = "high"
    elif risk_score >= 40:
        risk_level = "medium"
    else:
        risk_level = "low"

    # B5: xác định bài học kế tiếp cho các khóa đang học.
    next_lessons = conn.execute(
        "SELECT c.id AS course_id, c.title AS course_title, e.progress, "
        "(SELECT l.id FROM lessons l "
        " WHERE l.course_id=c.id AND l.id NOT IN (SELECT lp.lesson_id FROM lesson_progress lp WHERE lp.user_id=?) "
        " ORDER BY l.order_num, l.id LIMIT 1) AS next_lesson_id, "
        "(SELECT l.title FROM lessons l "
        " WHERE l.course_id=c.id AND l.id NOT IN (SELECT lp.lesson_id FROM lesson_progress lp WHERE lp.user_id=?) "
        " ORDER BY l.order_num, l.id LIMIT 1) AS next_lesson_title "
        "FROM enrollments e JOIN courses c ON e.course_id=c.id "
        "WHERE e.user_id=? "
        "ORDER BY CASE WHEN e.progress BETWEEN 1 AND 99 THEN 0 ELSE 1 END, e.progress ASC "
        "LIMIT 5",
        (user_id, user_id, user_id),
    ).fetchall()

    next_lesson_suggestions = []
    for item in next_lessons:
        if item["next_lesson_id"] and int(item["progress"] or 0) < 100:
            next_lesson_suggestions.append(
                {
                    "course_id": item["course_id"],
                    "course_title": item["course_title"],
                    "progress": int(item["progress"] or 0),
                    "lesson_id": item["next_lesson_id"],
                    "lesson_title": item["next_lesson_title"],
                }
            )

    if roadmap["all_courses_completed"]:
        next_steps = [
            "Bạn đã hoàn thành toàn bộ các khóa học hiện có! Hãy chọn chương trình đào tạo nâng cao mới.",
            "Củng cố điểm Chất lượng & Độ tin cậy để nâng hạng học viên lên mức cao nhất.",
            "Duy trì thói quen ôn tập tại nhà 30 phút/ngày.",
        ]
    elif roadmap["locked_by_prereq_subjects"] and roadmap["ready_now_subjects"]:
        first_ready = roadmap["ready_now_subjects"][0]["title"]
        first_locked = roadmap["locked_by_prereq_subjects"][0]["title"]
        next_steps = [
            f"Ưu tiên học môn '{first_ready}' trước để mở khóa môn tiên quyết '{first_locked}'.",
            "Xem hết tài liệu và video bài giảng để mở khóa phần bài tập kiểm tra.",
            f"Đặt mục tiêu học ở nhà {home_study['settings'].get('daily_goal_minutes', 45)} phút mỗi tối.",
        ]
    elif learner_segment == "new":
        next_steps = [
            "Bắt đầu với 1 khóa cơ bản phù hợp mục tiêu nghề nghiệp của bạn.",
            "Dành 30-45 phút mỗi ngày để tạo nhịp học ổn định.",
            "Hoàn thành ít nhất 2 bài đầu trong 48 giờ đầu tiên.",
        ]
    elif learner_segment == "at_risk":
        next_steps = [
            "Tạm dừng đăng ký thêm khóa mới, ưu tiên hoàn thành khóa đang học.",
            "Đặt mục tiêu nhỏ: 1 bài học mỗi ngày trong 7 ngày tới.",
            "Ôn lại tài liệu bài trước rồi làm quiz để tránh cảnh báo không hoạt động.",
        ]
    elif learner_segment == "fast_track":
        next_steps = [
            "Tăng tốc với khóa nâng cao để mở rộng kỹ năng chuyên sâu.",
            "Nâng hạng học viên khi đủ XP và giữ độ tin cậy ≥ 75.",
            "Đặt mục tiêu hoàn thành thêm 1 chương trình đào tạo trong 2-3 tuần tới.",
        ]
    else:
        next_steps = [
            "Giữ nhịp học hiện tại và nâng dần lên 45-60 phút/ngày.",
            "Ưu tiên khóa có tiến độ cao nhất để sớm đạt 100%.",
            "Sau khi hoàn thành 1 khóa, học tiếp môn kế tiếp theo thứ tự tiên quyết.",
        ]

    ai_profile = {
        "segment": learner_segment,
        "avg_progress": avg_progress,
        "completed_count": completed_count,
        "in_progress_count": in_progress_count,
        "stalled_count": stalled_count,
        "focus_levels": focus_levels,
        "recommendations": [dict(r) for r in recommendations],
        "next_steps": next_steps,
        "risk_score": risk_score,
        "risk_level": risk_level,
        "inactivity_days": inactivity_days,
        "next_lessons": next_lesson_suggestions,
        "rank_info": rank_info,
        "evaluation": evaluation,
        "monitoring": monitoring,
        "inactivity_status": inactivity_status,
        "course_reviews": course_reviews,
        "cancelled_courses": cancelled_courses,
        "rejected_courses": rejected_courses,
        "roadmap": roadmap,
        "home_study": {
            "today_minutes": home_study["today_minutes"],
            "today_goal_pct": home_study["today_goal_pct"],
            "daily_goal_minutes": home_study["settings"].get("daily_goal_minutes", 45),
            "preferred_study_time": home_study["settings"].get("preferred_study_time", "20:00"),
            "home_streak": home_study["settings"].get("home_streak", 0),
            "pending_homework_count": len(home_study["homework_lessons"]),
        },
    }

    # AI reminder để nhắc học chủ động ngoài dashboard tĩnh.
    warnings = int(inactivity_status.get("warnings", 0) or 0)
    if cancelled_courses:
        titles = ", ".join(c["course_title"] for c in cancelled_courses[:2])
        has_pending = any(c["status"] == "pending" for c in cancelled_courses)
        ai_profile["reminder"] = {
            "level": "high",
            "title": f"⛔ Đã hủy kết quả môn học ({len(cancelled_courses)} môn)",
            "message": (
                f"Môn {titles} đang chờ giảng viên xem xét đơn giải trình của bạn."
                if has_pending
                else f"Kết quả môn {titles} đã bị hủy sau 3 lần nhắc nhở. Ấn vào xem để điền lý do gửi giảng viên xem xét (nếu duyệt sẽ được học lại; nếu không duyệt buộc phải đăng ký lại từ đầu)."
            ),
        }
    elif rejected_courses:
        titles = ", ".join(c["course_title"] for c in rejected_courses[:2])
        ai_profile["reminder"] = {
            "level": "high",
            "title": "❌ Đơn xem xét không được duyệt",
            "message": f"Giảng viên chưa duyệt cho học lại môn {titles}. Bạn buộc phải đăng ký lại để học lại từ đầu.",
        }
    elif inactivity_status.get("is_blocked"):
        ai_profile["reminder"] = {
            "level": "high",
            "title": "⛔ Tài khoản đang bị khóa",
            "message": inactivity_status.get("blocked_reason") or "Tài khoản đã bị khóa."
        }
    elif warnings >= 3:
        ai_profile["reminder"] = {
            "level": "high",
            "title": "🔴 Cảnh báo lần 3/3: Nguy cơ hủy kết quả môn học",
            "message": "Bạn đã nhận đủ 3 lần nhắc học. Hãy học bù ngay hôm nay (xem tài liệu, làm bài hoặc học ở nhà) để gỡ cảnh báo; nếu không, kết quả môn học bị nhắc sẽ bị hủy."
        }
    elif warnings >= 1:
        ai_profile["reminder"] = {
            "level": "high" if warnings == 2 else "medium",
            "title": f"⚠️ Nhắc học (Thông báo {warnings}/3) — Có thể học bù để cải thiện",
            "message": f"Bạn đã {inactivity_days} ngày ít hoạt động. Hãy học bù ngay để gỡ cảnh báo và tăng lại độ tin cậy trước khi môn học bị hủy kết quả."
        }
    elif inactivity_days >= 7 or risk_level == "high":
        ai_profile["reminder"] = {
            "level": "high",
            "title": "⚠️ Nhắc học khẩn",
            "message": "Bạn đã gián đoạn nhiều ngày. Hãy học lại 1 bài trong hôm nay để tránh rơi vào trạng thái bỏ dở."
        }
    elif inactivity_days >= 3 or risk_level == "medium":
        ai_profile["reminder"] = {
            "level": "medium",
            "title": "🔔 Nhắc học",
            "message": "Bạn đang chậm nhịp học. Hãy dành 20-30 phút tối nay để hoàn thành 1 bài ngắn."
        }
    else:
        ai_profile["reminder"] = {
            "level": "low",
            "title": "✅ Duy trì nhịp học tốt",
            "message": "Bạn đang giữ nhịp ổn. Tiếp tục duy trì lịch học đều để hoàn thành khóa nhanh hơn."
        }

    # Tóm tắt tiến độ kế hoạch 3 ngày gần nhất để hiển thị nhanh trên tab AI.
    conn.execute(
        """CREATE TABLE IF NOT EXISTS lesson_study_plans (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        lesson_id INTEGER NOT NULL,
        course_id INTEGER NOT NULL,
        score_pct INTEGER NOT NULL,
        plan_json TEXT NOT NULL,
        progress_json TEXT DEFAULT "[]",
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )"""
    )
    try:
        conn.execute('ALTER TABLE lesson_study_plans ADD COLUMN progress_json TEXT DEFAULT "[]"')
    except Exception:
        pass
    latest_plan = conn.execute(
        "SELECT id, lesson_id, score_pct, plan_json, progress_json, created_at "
        "FROM lesson_study_plans WHERE user_id=? ORDER BY id DESC LIMIT 1",
        (user_id,),
    ).fetchone()
    if latest_plan:
        try:
            plan_items = json.loads(latest_plan["plan_json"] or "[]")
            if not isinstance(plan_items, list):
                plan_items = []
        except Exception:
            plan_items = []
        try:
            progress_items = json.loads(latest_plan["progress_json"] or "[]")
            if not isinstance(progress_items, list):
                progress_items = []
        except Exception:
            progress_items = []
        total_days = max(1, min(3, len(plan_items)))
        if len(progress_items) < total_days:
            progress_items = progress_items + [False] * (total_days - len(progress_items))
        progress_items = [bool(x) for x in progress_items[:total_days]]
        completed_days = sum(1 for x in progress_items if x)
        ai_profile["latest_study_plan"] = {
            "plan_id": int(latest_plan["id"]),
            "lesson_id": int(latest_plan["lesson_id"] or 0),
            "score_pct": int(latest_plan["score_pct"] or 0),
            "total_days": total_days,
            "completed_days": completed_days,
            "progress_pct": round((completed_days / total_days) * 100),
            "created_at": latest_plan["created_at"],
        }
    else:
        ai_profile["latest_study_plan"] = {
            "plan_id": None,
            "lesson_id": None,
            "score_pct": 0,
            "total_days": 0,
            "completed_days": 0,
            "progress_pct": 0,
            "created_at": None,
        }

    # B6: sinh thông điệp AI coach theo mode cấu hình hoặc mode_override.
    # AI_COACH_MODE / mode_override:
    # - auto (default): ưu tiên AI cloud (nếu sẵn có), lỗi thì fallback nội bộ
    # - gemini: gọi trực tiếp Gemini API (fallback nội bộ nếu lỗi/thiếu key)
    # - claude: gọi trực tiếp Claude API (fallback nội bộ nếu lỗi/thiếu key)
    # - internal: luôn dùng AI nội bộ miễn phí
    ai_mode = (mode_override or os.environ.get("AI_COACH_MODE", "auto")).strip().lower()
    coach = None
    if ai_mode == "gemini":
        coach = generate_gemini_coach_message(ai_profile, logger)
    elif ai_mode == "claude":
        coach = generate_claude_coach_message(ai_profile, logger)
    elif ai_mode != "internal":
        coach = generate_cloud_coach_message(ai_profile, logger)

    if not coach:
        coach = generate_internal_coach_message(ai_profile)

    ai_profile["coach_message"] = coach["text"]
    ai_profile["coach_source"] = coach["source"]
    ai_profile["coach_model"] = coach.get("model", coach["source"])
    ai_profile["coach_latency_ms"] = coach.get("latency_ms", 0)
    ai_profile["cloud_ai_enabled"] = bool(
        os.environ.get("ANTHROPIC_API_KEY", "").strip()
        or os.environ.get("GEMINI_API_KEY", "").strip()
    )
    ai_profile["gemini_enabled"] = bool(os.environ.get("GEMINI_API_KEY", "").strip())
    ai_profile["claude_enabled"] = bool(os.environ.get("ANTHROPIC_API_KEY", "").strip())

    conn.close()
    return ai_profile


def compare_ai_engines(user_id, get_db, logger):
    """Chạy song song AI nội bộ (rule_engine) và Google Gemini để so sánh trực tiếp."""
    load_project_env()
    ai_profile = generate_ai_personalization(user_id, get_db, logger, mode_override="internal")
    internal_res = {
        "source": "rule_engine",
        "model": ai_profile.get("coach_model", "rule_engine_v1"),
        "latency_ms": ai_profile.get("coach_latency_ms", 1),
        "text": ai_profile.get("coach_message", ""),
        "enabled": True,
        "characteristics": [
            "Tất định 100% theo công thức Risk Score (f1 + f2 + f3) và Topo DAG",
            "Tốc độ cực nhanh (thường < 5 ms), hoạt động hoàn toàn ngoại tuyến",
            "Chi phí vận hành 0đ, câu văn theo khung mẫu cố định",
        ],
    }

    gemini_raw = generate_gemini_coach_message(ai_profile, logger, return_error=True) or {}
    gemini_res = {
        "source": "gemini",
        "model": gemini_raw.get("model", os.environ.get("GEMINI_MODEL", "gemini-3.8-flash")),
        "latency_ms": gemini_raw.get("latency_ms", 0),
        "text": gemini_raw.get("text", ""),
        "enabled": bool(gemini_raw.get("enabled")),
        "error": gemini_raw.get("error", ""),
        "characteristics": [
            "Ngôn ngữ tự nhiên linh hoạt, phân tích ngữ cảnh Rank / Độ tin cậy / Lộ trình sâu",
            "Đa dạng hóa lời khuyên động viên và chiến lược học theo từng hoàn cảnh",
            "Cần GEMINI_API_KEY và kết nối Internet (độ trễ phụ thuộc phản hồi API Google)",
        ],
    }

    return {
        "profile_summary": {
            "segment": ai_profile.get("segment"),
            "avg_progress": ai_profile.get("avg_progress"),
            "risk_score": ai_profile.get("risk_score"),
            "risk_level": ai_profile.get("risk_level"),
            "inactivity_days": ai_profile.get("inactivity_days"),
        },
        "internal": internal_res,
        "gemini": gemini_res,
    }


def _mask_api_key(key: str) -> str:
    k = (key or "").strip()
    if not k:
        return ""
    if len(k) <= 10:
        return k[:2] + "••••" + k[-2:]
    return k[:6] + "••••••" + k[-4:]


def get_ai_engine_settings() -> dict:
    """Trả về cấu hình AI hệ thống hiện tại (không lộ API key đầy đủ)."""
    load_project_env()
    raw_mode = os.environ.get("AI_COACH_MODE", "auto").strip().lower() or "auto"
    raw_provider = os.environ.get("AI_CLOUD_PROVIDER", "auto").strip().lower() or "auto"
    gemini_key = os.environ.get("GEMINI_API_KEY", "").strip()
    gemini_model = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite").strip() or "gemini-3.5-flash-lite"

    # Hiển thị dưới dạng công tắc 2 trạng thái rõ ràng cho Admin: internal vs gemini
    active_mode = "internal" if raw_mode == "internal" else "gemini"
    return {
        "active_mode": active_mode,
        "raw_mode": raw_mode,
        "cloud_provider": raw_provider,
        "gemini_model": gemini_model,
        "has_gemini_key": bool(gemini_key),
        "gemini_key_masked": _mask_api_key(gemini_key),
    }


def _write_env_updates(updates: dict) -> None:
    """Cập nhật các khóa vào file .env ở thư mục gốc, giữ nguyên dòng khác."""
    global _LOADED_ENV_MTIME
    existing_lines = []
    if _ENV_PATH.exists():
        existing_lines = _ENV_PATH.read_text(encoding="utf-8").splitlines()

    seen = set()
    new_lines = []
    for raw_line in existing_lines:
        stripped = raw_line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            new_lines.append(raw_line)
            continue
        k, _ = stripped.split("=", 1)
        k = k.strip()
        if k in updates:
            val = str(updates[k]).replace("\r", "").replace("\n", "").strip()
            new_lines.append(f"{k}={val}")
            seen.add(k)
        else:
            new_lines.append(raw_line)

    for k, v in updates.items():
        if k not in seen:
            val = str(v).replace("\r", "").replace("\n", "").strip()
            new_lines.append(f"{k}={val}")

    _ENV_PATH.write_text("\n".join(new_lines) + "\n", encoding="utf-8")
    _LOADED_ENV_MTIME = _ENV_PATH.stat().st_mtime


def update_ai_engine_settings(ai_mode=None, gemini_api_key=None, gemini_model=None) -> dict:
    """Cập nhật chế độ AI hệ thống (internal/gemini) và lưu bền vững vào .env + os.environ."""
    load_project_env()
    updates = {}

    if ai_mode is not None:
        m = str(ai_mode).strip().lower()
        if m == "internal":
            updates["AI_COACH_MODE"] = "internal"
        else:
            updates["AI_COACH_MODE"] = "gemini"
            updates["AI_CLOUD_PROVIDER"] = "gemini"

    if gemini_api_key is not None:
        clean_key = str(gemini_api_key).replace("\r", "").replace("\n", "").strip()
        if clean_key:
            updates["GEMINI_API_KEY"] = clean_key

    if gemini_model is not None:
        clean_model = str(gemini_model).replace("\r", "").replace("\n", "").strip()
        if clean_model:
            updates["GEMINI_MODEL"] = clean_model

    if updates:
        _write_env_updates(updates)
        for k, v in updates.items():
            os.environ[k] = v
            _ENV_FILE_MANAGED_KEYS.add(k)

    return get_ai_engine_settings()
