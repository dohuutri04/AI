"""
Tạo và tổng hợp toàn bộ sơ đồ kiến trúc, lưu đồ thuật toán, biểu đồ thực nghiệm
và trích xuất hình ảnh minh họa từ các báo cáo tuần trong Baocao/ cho Báo cáo ĐATN.
"""
from __future__ import annotations

import os
import re
import shutil
import zipfile
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from docx import Document

ROOT = Path(__file__).resolve().parents[1]
FIG_DIR = ROOT / "docs" / "datn_figures"
plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["font.sans-serif"] = ["Segoe UI", "Arial", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


def _box(ax, x, y, w, h, text, fc="#EFF6FF", ec="#2563EB", tc="#0F172A", fs=9.5, bold=False, lw=1.6):
    patch = FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.12,rounding_size=0.18",
        facecolor=fc, edgecolor=ec, linewidth=lw,
    )
    ax.add_patch(patch)
    ax.text(
        x + w / 2, y + h / 2, text,
        ha="center", va="center", fontsize=fs,
        color=tc, fontweight="bold" if bold else "normal",
        linespacing=1.28,
    )


def _arrow(ax, x1, y1, x2, y2, label="", color="#334155", rad=0.0, fs=8.3, lx_off=0.0, ly_off=0.18):
    conn_style = f"arc3,rad={rad}" if rad else "arc3,rad=0"
    ax.annotate(
        "", xy=(x2, y2), xytext=(x1, y1),
        arrowprops=dict(arrowstyle="-|>", color=color, lw=1.6, connectionstyle=conn_style),
    )
    if label:
        mx, my = (x1 + x2) / 2 + lx_off, (y1 + y2) / 2 + ly_off
        ax.text(
            mx, my, label, ha="center", va="center", fontsize=fs,
            color=color, fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.15", facecolor="white", edgecolor="none", alpha=0.88),
        )


def _new_canvas(w=11.5, h=6.4, xlim=(0, 12), ylim=(0, 7), title=""):
    fig, ax = plt.subplots(figsize=(w, h), dpi=220)
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.axis("off")
    if title:
        ax.text(
            (xlim[0] + xlim[1]) / 2, ylim[1] - 0.32, title,
            ha="center", va="center", fontsize=12.5, fontweight="bold", color="#0F172A",
        )
    return fig, ax


def draw_topo_roadmap():
    fig, ax = _new_canvas(11.8, 6.6, (0, 12), (0, 7.2), "Thuật toán Sắp xếp Topo (Kahn) & Chấm điểm Ưu tiên Lộ trình AI")
    _box(ax, 0.5, 5.2, 3.2, 1.15, "1. Nạp dữ liệu SQL Server\ncourses, enrollments,\ncourse_prerequisites, interests", "#EFF6FF", "#2563EB", fs=9.2, bold=True)
    _box(ax, 4.3, 5.2, 3.3, 1.15, "2. Tách môn đã xong (placed)\n& Tính Priority_Score(c)\n(HV + Quan tâm + Mở khóa)", "#F0FDF4", "#16A34A", fs=9.2, bold=True)
    _box(ax, 8.2, 5.2, 3.3, 1.15, "3. Lọc tập ứng viên Ready\nMọi môn tiên quyết bắt buộc\nđều nằm trong placed", "#FEF3C7", "#D97706", fs=9.2, bold=True)
    _arrow(ax, 3.7, 5.78, 4.3, 5.78)
    _arrow(ax, 7.6, 5.78, 8.2, 5.78)

    _box(ax, 8.2, 3.1, 3.3, 1.15, "4. Sắp xếp giảm dần\n(đang học → Priority_Score\n→ tổng số học viên)", "#FDF2F8", "#DB2777", fs=9.0, bold=True)
    _box(ax, 4.3, 3.1, 3.3, 1.15, "5. Chọn môn đầu danh sách\nGán roadmap_order\nThêm vào placed & lặp tiếp", "#EEF2FF", "#4F46E5", fs=9.0, bold=True)
    _box(ax, 0.5, 3.1, 3.2, 1.15, "6. Kiểm tra Chương trình\n(active_program_id)\nXong 100% các môn?", "#ECFEFF", "#0891B2", fs=9.0, bold=True)
    _arrow(ax, 9.85, 5.2, 9.85, 4.25)
    _arrow(ax, 8.2, 3.68, 7.6, 3.68)
    _arrow(ax, 5.95, 4.25, 8.2, 5.35, "Lặp đến hết", "#4F46E5", rad=-0.18, ly_off=0.22)
    _arrow(ax, 4.3, 3.68, 3.7, 3.68)

    _box(ax, 0.5, 0.75, 5.2, 1.35, "Chưa hoàn thành hết chương trình\n→ Hiện 'Môn học mở khóa ngay' (can_learn_now=True)\n& 'Môn đang chờ tiên quyết' (locked_by_prereq)", "#F8FAFC", "#475569", fs=9.0)
    _box(ax, 6.3, 0.75, 5.2, 1.35, "Đã hoàn thành 100% chương trình (Demo1)\n→ Tự động đề xuất Chương trình thay thế /\nnâng cao tiếp theo (alternative_programs)", "#DCFCE7", "#15803D", fs=9.0, bold=True)
    _arrow(ax, 2.1, 3.1, 2.8, 2.1, "Chưa xong", "#475569", lx_off=-0.45)
    _arrow(ax, 2.9, 3.1, 8.5, 2.1, "Hoàn thành 100%", "#15803D", lx_off=0.5, ly_off=0.18)

    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig_algo_topo_roadmap.png", dpi=220)
    plt.close(fig)


def draw_monitoring_state():
    fig, ax = _new_canvas(12.0, 6.8, (0, 12.4), (0, 7.2), "Máy trạng thái AI Giám sát Chuyên cần, Học bù & Hủy kết quả môn học")
    _box(ax, 0.4, 5.1, 2.2, 1.1, "Học bình thường\nwarnings = 0\nis_blocked = 0", "#DCFCE7", "#16A34A", fs=9.0, bold=True)
    _box(ax, 3.3, 5.1, 2.2, 1.1, "Nhắc lần 1/3\n(>= 3 ngày nghỉ)\nCảnh báo nhẹ", "#FEF9C3", "#CA8A04", fs=9.0, bold=True)
    _box(ax, 6.2, 5.1, 2.2, 1.1, "Nhắc lần 2/3\n(>= 5 ngày nghỉ)\nCảnh báo vừa", "#FFEDD5", "#EA580C", fs=9.0, bold=True)
    _box(ax, 9.2, 5.1, 2.5, 1.1, "Nhắc lần 3/3 (Cuối)\n(>= 7 ngày nghỉ)\nNguy cơ hủy môn", "#FEE2E2", "#DC2626", fs=9.0, bold=True)

    _arrow(ax, 2.6, 5.65, 3.3, 5.65, ">=3d")
    _arrow(ax, 5.5, 5.65, 6.2, 5.65, ">=5d")
    _arrow(ax, 8.4, 5.65, 9.2, 5.65, ">=7d")

    _box(ax, 3.5, 3.0, 5.1, 1.15, "HỌC BÙ CẢI THIỆN (Xem tài liệu / Video / Quiz / Học ở nhà)\n→ Gỡ 100% cảnh báo (0/3), ghi log makeup_study_recovery, tăng Reliability", "#DBEAFE", "#2563EB", fs=8.8, bold=True)
    _arrow(ax, 4.4, 5.1, 4.9, 4.15, "Học bù", "#2563EB", lx_off=-0.45)
    _arrow(ax, 7.3, 5.1, 6.6, 4.15, "Học bù", "#2563EB", lx_off=0.4)
    _arrow(ax, 9.8, 5.1, 8.2, 4.15, "Học bù kịp", "#2563EB", lx_off=0.55)
    _arrow(ax, 3.5, 3.58, 1.5, 5.1, "Khôi phục", "#16A34A", rad=-0.22, lx_off=-0.55)

    _box(ax, 8.6, 0.85, 3.4, 1.4, "HỦY KẾT QUẢ MÔN HỌC\n(KHÔNG cấm tài khoản)\nstatus = awaiting_appeal\nXóa tiến độ môn bị nhắc", "#FEE2E2", "#991B1B", fs=8.8, bold=True)
    _arrow(ax, 10.45, 5.1, 10.45, 2.25, "Sau 3 lần nhắc\nvẫn không học", "#991B1B", lx_off=0.72)

    _box(ax, 4.6, 0.85, 3.3, 1.4, "Học viên ấn vào xem\n& điền lý do gửi xem xét\n(status = pending)\n/xem-xet-mon-hoc/<id>", "#FEF3C7", "#B45309", fs=8.8, bold=True)
    _arrow(ax, 8.6, 1.55, 7.9, 1.55)

    _box(ax, 0.4, 1.65, 3.4, 0.95, "Giảng viên DUYỆT\n→ Được học lại môn ngay\n(không phải ĐK lại)", "#DCFCE7", "#15803D", fs=8.6, bold=True)
    _box(ax, 0.4, 0.35, 3.4, 0.95, "Giảng viên KHÔNG DUYỆT\n→ Xóa đăng ký, buộc ĐK lại\nvà học lại từ đầu (0%)", "#F1F5F9", "#475569", fs=8.6, bold=True)
    _arrow(ax, 4.6, 1.85, 3.8, 2.1, "Duyệt", "#15803D")
    _arrow(ax, 4.6, 1.25, 3.8, 0.82, "Từ chối", "#475569")

    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig_ai_monitoring_state.png", dpi=220)
    plt.close(fig)


def draw_hybrid_ai():
    fig, ax = _new_canvas(11.6, 5.8, (0, 12), (0, 6.4), "Kiến trúc Hybrid AI Cá nhân hóa (Cloud LLM + Cache TTL + Rule Fallback)")
    _box(ax, 0.4, 2.4, 2.5, 1.6, "Dữ liệu học tập SQL Server\n- avg_progress, stalled\n- inactivity_days, quiz\n- rank, reliability, focus", "#EFF6FF", "#2563EB", fs=9.0, bold=True)
    _box(ax, 3.4, 2.4, 2.5, 1.6, "Tầng Thuật toán Xác định\n- Phân đoạn Decision List\n- Risk Score (f1+f2+f3)\n- Topo Roadmap & Next Steps", "#F0FDF4", "#16A34A", fs=9.0, bold=True)
    _box(ax, 6.4, 4.1, 2.5, 1.25, "Bộ nhớ đệm (Cache)\nSignature 8 đặc trưng\nTTL = 1800s (Max 500 HV)", "#FEF3C7", "#D97706", fs=8.8, bold=True)
    _box(ax, 6.4, 2.35, 2.5, 1.25, "Cloud LLM API\nClaude / Google Gemini\nTimeout <= 10s, ẩn PII", "#EEF2FF", "#4F46E5", fs=8.8, bold=True)
    _box(ax, 6.4, 0.55, 2.5, 1.25, "Rule Engine Fallback\nSinh lời khuyên 5 dòng\nHoạt động offline 100%", "#F1F5F9", "#475569", fs=8.8, bold=True)
    _box(ax, 9.4, 2.35, 2.2, 1.6, "Kết quả ai_profile JSON\n- Web /tai-khoan-cua-toi\n- Mobile Dashboard\n- Ghi rõ coach_source", "#ECFEFF", "#0891B2", fs=9.0, bold=True)

    _arrow(ax, 2.9, 3.2, 3.4, 3.2)
    _arrow(ax, 5.9, 3.6, 6.4, 4.7, "Kiểm tra Cache")
    _arrow(ax, 7.65, 4.1, 7.65, 3.6, "Cache Miss")
    _arrow(ax, 7.65, 2.35, 7.65, 1.8, "Lỗi / 402 / Offline", "#DC2626", lx_off=0.85)
    _arrow(ax, 8.9, 4.7, 9.4, 3.55, "Hit")
    _arrow(ax, 8.9, 2.98, 9.4, 3.15, "OK")
    _arrow(ax, 8.9, 1.18, 9.4, 2.7, "Fallback")

    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig_hybrid_ai_flow.png", dpi=220)
    plt.close(fig)


def draw_4tier_arch():
    fig, ax = _new_canvas(11.8, 6.4, (0, 12), (0, 7.0), "Kiến trúc Tổng thể 4 Tầng & Triển khai Hệ thống EduConnect")
    _box(ax, 0.6, 5.1, 5.0, 1.1, "Tầng 1A: Web Client (HTML5, CSS3, Vanilla JS, Jinja2)\nHọc tập, Quiz 3 ngày, Xem xét môn, Admin Portal (/admin/*)", "#EFF6FF", "#2563EB", fs=9.0, bold=True)
    _box(ax, 6.3, 5.1, 5.1, 1.1, "Tầng 1B: Mobile App Độc lập (Android .apk / Expo SDK 58)\nReact Native 0.88, TypeScript, EAS Build, LAN HTTP Cleartext", "#EEF2FF", "#4F46E5", fs=9.0, bold=True)

    _box(ax, 0.6, 3.4, 10.8, 1.05, "Tầng 2: Cổng API & Xác thực Kép (Flask 123 Routes · Cổng 0.0.0.0:5000)\nCookie Session (Web) + Bearer Token itsdangerous (Mobile) + CORS + Kiểm soát Study Gate & Quyền Giảng viên", "#F0FDF4", "#16A34A", fs=9.2, bold=True)
    _arrow(ax, 3.1, 5.1, 3.1, 4.45, "Session Cookie")
    _arrow(ax, 8.85, 5.1, 8.85, 4.45, "REST + Bearer Token")

    _box(ax, 0.6, 1.8, 5.2, 1.0, "Tầng 3A: Dịch vụ Nghiệp vụ Học tập\nlearning_ecosystem.py · upload_service.py\nNâng hạng, BXH, Học tại nhà, Tuyển GV/TG, Xem xét", "#FEF3C7", "#D97706", fs=8.8, bold=True)
    _box(ax, 6.2, 1.8, 5.2, 1.0, "Tầng 3B: Dịch vụ AI Cá nhân hóa & Giám sát\nai_personalization.py (Topo, Risk, Hybrid Claude/Gemini)\nCảnh báo 3 lần, Học bù, Hủy kết quả môn", "#FDF2F8", "#DB2777", fs=8.8, bold=True)
    _arrow(ax, 3.2, 3.4, 3.2, 2.8)
    _arrow(ax, 8.8, 3.4, 8.8, 2.8)

    _box(ax, 0.6, 0.3, 10.8, 0.95, "Tầng 4: Dual DB Adapter (services/db_adapter.py) → Microsoft SQL Server (SSMS 21 · .\\SQLEXPRESS · 36 bảng)\nBiên dịch tự động SQLite ↔ T-SQL (ODBC Driver 17 / pyodbc) · Hỗ trợ SQLite tạm cho 10/10 Unit Tests", "#F1F5F9", "#334155", fs=9.0, bold=True)
    _arrow(ax, 3.2, 1.8, 3.2, 1.25)
    _arrow(ax, 8.8, 1.8, 8.8, 1.25)

    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig_system_arch_4tier.png", dpi=220)
    plt.close(fig)


def draw_sqlserver_erd():
    fig, ax = _new_canvas(12.2, 7.0, (0, 12.5), (0, 7.4), "Sơ đồ Quan hệ Dữ liệu Mở rộng trên SQL Server (EduConnect - 36 bảng)")
    _box(ax, 4.6, 5.1, 3.3, 1.45, "dbo.users (PK: id)\nname, email, password, wallet_balance\nstudent_rank, rank_points, bonus_xp\nreliability_score, quality_score\ninactivity_warnings, is_blocked", "#EFF6FF", "#2563EB", fs=8.4, bold=True)
    _box(ax, 0.4, 5.1, 3.2, 1.45, "dbo.courses (PK: id)\ntitle, slug, price, level\ntotal_lessons, total_students\ninterest_count, rating\nFK: instructor_id, category_id", "#F0FDF4", "#16A34A", fs=8.4, bold=True)
    _box(ax, 8.8, 5.1, 3.3, 1.45, "dbo.training_programs (PK: id)\ntitle, slug, level, career_outcome\n↔ dbo.program_courses\n(program_id, course_id, step_order)", "#FEF3C7", "#D97706", fs=8.4, bold=True)

    _box(ax, 0.4, 2.8, 3.2, 1.5, "dbo.lessons → lesson_materials\n& dbo.lesson_exercises\nTài liệu Markdown + Trắc nghiệm\n↔ dbo.lesson_study_tracking\n(video_watched, materials_viewed)", "#ECFEFF", "#0891B2", fs=8.3)
    _box(ax, 4.5, 2.8, 3.5, 1.5, "dbo.enrollments (user_id, course_id)\nprogress, enrolled_at\n↔ dbo.course_prerequisites\n(course_id, prerequisite_course_id)\n↔ dbo.course_interests", "#EEF2FF", "#4F46E5", fs=8.3)
    _box(ax, 8.7, 2.8, 3.4, 1.5, "dbo.course_review_requests\nuser_id, course_id, status\ncancel_reason, student_reason\nreviewer_id, reviewer_note\n(awaiting_appeal/pending/approved/rejected)", "#FEE2E2", "#DC2626", fs=8.3, bold=True)

    _box(ax, 0.4, 0.5, 3.5, 1.45, "dbo.lesson_quiz_attempts\n& dbo.lesson_study_plans\nscore_pct, passed, weak_points\nplan_json, progress_json (3 ngày)", "#F8FAFC", "#475569", fs=8.3)
    _box(ax, 4.4, 0.5, 3.7, 1.45, "dbo.learner_monitoring_logs\n& dbo.ai_notifications\nevent_type, focus_delta, warning_step\n(heartbeat, tab_switch, makeup_study)", "#FDF2F8", "#DB2777", fs=8.3)
    _box(ax, 8.6, 0.5, 3.5, 1.45, "dbo.user_evaluations, rank_history\n& home_study_tasks / settings\ndaily_goal_minutes, home_streak\nteacher_job_posts & applications", "#F0FDF4", "#15803D", fs=8.3)

    _arrow(ax, 3.6, 5.8, 4.6, 5.8, "instructor")
    _arrow(ax, 7.9, 5.8, 8.8, 5.8, "active")
    _arrow(ax, 2.0, 5.1, 2.0, 4.3, "1..N")
    _arrow(ax, 6.25, 5.1, 6.25, 4.3, "1..N")
    _arrow(ax, 7.5, 5.1, 9.6, 4.3, "1..N")
    _arrow(ax, 3.6, 3.55, 4.5, 3.55, "prereq")
    _arrow(ax, 8.0, 3.55, 8.7, 3.55, "cancel/appeal")
    _arrow(ax, 2.0, 2.8, 2.0, 1.95)
    _arrow(ax, 6.25, 2.8, 6.25, 1.95)
    _arrow(ax, 10.35, 2.8, 10.35, 1.95)

    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig_sqlserver_erd_new.png", dpi=220)
    plt.close(fig)


def draw_seq_study_gate():
    fig, ax = _new_canvas(11.6, 6.4, (0, 12), (0, 7.0), "Sơ đồ tuần tự: Học tài liệu/Video, Study Gate & Chấm điểm Quiz 3 ngày")
    actors = [(1.3, "Học viên"), (4.2, "Web / Mobile App"), (7.3, "Flask API & Gate"), (10.5, "SQL Server")]
    for x, name in actors:
        _box(ax, x - 0.95, 5.7, 1.9, 0.65, name, "#EFF6FF", "#2563EB", fs=9.2, bold=True)
        ax.plot([x, x], [0.5, 5.7], linestyle="--", color="#94A3B8", lw=1.2)

    steps = [
        (5.15, 1.3, 4.2, "1. Mở bài học & đọc tài liệu", "#0F172A"),
        (4.60, 4.2, 7.3, "2. POST /api/study-progress (material_id, video)", "#2563EB"),
        (4.05, 7.3, 10.5, "3. Cập nhật lesson_study_tracking & gỡ cảnh báo", "#16A34A"),
        (3.45, 7.3, 4.2, "4. Trả study_status (can_take_quiz = True)", "#16A34A"),
        (2.85, 1.3, 4.2, "5. Làm & nộp bài trắc nghiệm", "#0F172A"),
        (2.30, 4.2, 7.3, "6. POST /submit-lesson-quiz (kiểm tra Study Gate)", "#D97706"),
        (1.75, 7.3, 10.5, "7. Chấm điểm, lưu quiz_attempts, sync progress & 3 ngày", "#4F46E5"),
        (1.15, 7.3, 4.2, "8. Trả điểm, giải thích AI, XP/Rank & Kế hoạch 3 ngày", "#0F172A"),
    ]
    for y, x1, x2, lbl, col in steps:
        _arrow(ax, x1, y, x2, y, lbl, col, fs=8.4, ly_off=0.17)

    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig_seq_study_gate_quiz.png", dpi=220)
    plt.close(fig)


def draw_seq_cancel_review():
    fig, ax = _new_canvas(11.8, 6.6, (0, 12.2), (0, 7.2), "Sơ đồ tuần tự: Hủy kết quả môn học, Gửi xem xét & Quyết định Giảng viên")
    actors = [(1.2, "Học viên"), (4.0, "AI Giám sát"), (7.2, "Flask & SQL Server"), (10.6, "Giảng viên / Admin")]
    for x, name in actors:
        _box(ax, x - 0.95, 5.9, 1.9, 0.65, name, "#FEF2F2", "#DC2626", fs=9.0, bold=True)
        ax.plot([x, x], [0.4, 5.9], linestyle="--", color="#94A3B8", lw=1.2)

    steps = [
        (5.35, 4.0, 7.2, "1. Quét 3 lần nhắc vẫn bỏ học → Hủy kết quả môn (không cấm TK)", "#DC2626"),
        (4.80, 7.2, 1.2, "2. Hiện thông báo & badge 'Hủy kết quả — Xem & Gửi xem xét'", "#B91C1C"),
        (4.20, 1.2, 7.2, "3. Mở /xem-xet-mon-hoc/<id> & POST /review-request (điền lý do)", "#2563EB"),
        (3.60, 7.2, 10.6, "4. Đẩy đơn (status='pending') lên trang Quản lý khóa / Giám sát", "#D97706"),
        (2.85, 10.6, 7.2, "5A. [DUYỆT] decision='approve' → Mở lại enrollment, cho học lại", "#16A34A"),
        (2.25, 7.2, 1.2, "6A. Thông báo 'Được học lại ngay' + mở khóa bài học", "#16A34A"),
        (1.50, 10.6, 7.2, "5B. [KHÔNG DUYỆT] decision='reject' → Xóa enrollment môn đó", "#64748B"),
        (0.90, 7.2, 1.2, "6B. Buộc phải đăng ký lại khóa học và học lại từ đầu (0%)", "#64748B"),
    ]
    for y, x1, x2, lbl, col in steps:
        _arrow(ax, x1, y, x2, y, lbl, col, fs=8.3, ly_off=0.17)

    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig_seq_cancel_review.png", dpi=220)
    plt.close(fig)


def draw_mobile_apk():
    fig, ax = _new_canvas(11.6, 6.0, (0, 12), (0, 6.6), "Kiến trúc Mobile App (React Native / Expo SDK 58) & Đóng gói Android .apk")
    _box(ax, 0.4, 4.1, 3.3, 1.65, "Điều hướng Root (AppNavigator)\n1. AuthScreen (Login + Server IP)\n2. MainTabs (Bottom Tabs):\n   Dashboard · Courses · Learning\n   Leaderboard · Settings\n3. CourseDetailScreen (NativeStack)", "#EFF6FF", "#2563EB", fs=8.6, bold=True)
    _box(ax, 4.3, 4.1, 3.4, 1.65, "Cấu hình Độc lập SDK 58\n- app.json: vn.educonnect.app\n- expo-build-properties:\n  android.usesCleartextTraffic=true\n- iOS: NSAllowsArbitraryLoads\n- Đồng bộ expo-font@58.0.12", "#F0FDF4", "#16A34A", fs=8.6, bold=True)
    _box(ax, 8.3, 4.1, 3.3, 1.65, "EAS Cloud Build (eas.json)\n- Profile 'preview': buildType='apk'\n- Vượt qua Gradle & R8 Minify\n- Build ID: 0b5012ad...\n- Xuất trực tiếp tệp .apk cài trên\n  Android không cần Expo Go", "#FEF3C7", "#D97706", fs=8.6, bold=True)

    _box(ax, 1.2, 1.1, 9.6, 1.65, "Giao tiếp API từ Android (.apk) → Máy chủ Flask LAN (http://192.168.1.25:5000)\n• Bearer Token lưu trong AsyncStorage + Tùy chỉnh URL Server tại màn hình Login\n• Đọc tài liệu/Video Study Gate · Quiz 3 ngày · Nâng hạng & BXH · Học bù & Gửi xem xét môn hủy kết quả", "#EEF2FF", "#4F46E5", fs=8.9, bold=True)
    _arrow(ax, 3.7, 4.9, 4.3, 4.9)
    _arrow(ax, 7.7, 4.9, 8.3, 4.9)
    _arrow(ax, 2.0, 4.1, 3.6, 2.75)
    _arrow(ax, 9.9, 4.1, 8.2, 2.75)

    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig_mobile_nav_apk.png", dpi=220)
    plt.close(fig)


def draw_sql_and_test_charts():
    # Chart 1: Quy mô dữ liệu SQL Server
    fig, ax = plt.subplots(figsize=(10.2, 4.8), dpi=220)
    labels = ["Bảng SQL\nServer", "Khóa học", "Bài học", "Tài liệu\nMarkdown", "Bài tập\ntrắc nghiệm", "Tiên quyết", "Chương trình\nđào tạo"]
    vals = [36, 19, 73, 138, 208, 16, 6]
    colors = ["#475569", "#2563EB", "#0891B2", "#16A34A", "#D97706", "#DB2777", "#4F46E5"]
    bars = ax.bar(labels, vals, color=colors, width=0.58)
    for bar, v in zip(bars, vals):
        ax.text(bar.get_x() + bar.get_width() / 2, v + 4, str(v), ha="center", va="bottom", fontweight="bold", fontsize=10.5)
    ax.set_title("Thống kê quy mô dữ liệu thực tế trong Microsoft SQL Server (EduConnect)", fontsize=12.5, fontweight="bold", pad=12)
    ax.set_ylabel("Số lượng bản ghi / thực thể", fontsize=10)
    ax.set_ylim(0, 235)
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig_sqlserver_stats_chart.png", dpi=220)
    plt.close(fig)

    # Chart 2: Tiến trình kiểm thử và kết quả 10/10 Integration Tests
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.5), dpi=220)
    stages = ["Tuần 6\n(Core MVC)", "Tuần 7\n(TA & Quiz)", "Tuần 10\n(AI Module)", "Tích hợp cuối\n(SQL/Mobile/AI)"]
    passed_counts = [40, 55, 34, 10]
    cov_rates = [99, 99, 100, 100]
    b1 = ax1.bar(stages, passed_counts, color=["#3B82F6", "#06B6D4", "#8B5CF6", "#16A34A"], width=0.52)
    for b, v in zip(b1, passed_counts):
        ax1.text(b.get_x() + b.get_width() / 2, v + 1.2, f"{v} Pass", ha="center", fontweight="bold", fontsize=9.5)
    ax1.set_title("Số ca kiểm thử đạt (100% Pass qua các giai đoạn)", fontsize=10.5, fontweight="bold")
    ax1.set_ylim(0, 65)
    ax1.grid(axis="y", linestyle="--", alpha=0.3)

    cats = ["Study Gate\n& Quiz", "Học bù\n& Xem xét", "Lộ trình Topo\n& Xếp hạng", "Tuyển GV/TG\n& Mobile API"]
    suites = [2, 2, 2, 4]
    b2 = ax2.barh(cats, suites, color=["#2563EB", "#DC2626", "#16A34A", "#D97706"], height=0.52)
    for b, v in zip(b2, suites):
        ax2.text(v + 0.1, b.get_y() + b.get_height() / 2, f"{v}/{v} OK", va="center", fontweight="bold", fontsize=9.5)
    ax2.set_title("Phân bổ 10/10 Integration Tests cuối cùng (5,986s)", fontsize=10.5, fontweight="bold")
    ax2.set_xlim(0, 5.2)
    ax2.grid(axis="x", linestyle="--", alpha=0.3)

    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig_test_results_chart.png", dpi=220)
    plt.close(fig)


def extract_weekly_figures():
    """Trích xuất toàn bộ sơ đồ UML và ảnh chụp màn hình từ Baocao/ sang FIG_DIR."""
    sources = [
        ("tuan3", ROOT / "Baocao" / "BaoCao_Tuan3_DoHuuTri_2205010 (1).docx"),
        ("tuan4", ROOT / "Baocao" / "BaoCao_Tuan4_DoHuuTri_2205010 (1).docx"),
        ("tuan6", ROOT / "Baocao" / "BaoCao_Tuan6_DoHuuTri_2205010.docx"),
        ("tuan7", ROOT / "Baocao" / "BaoCao_Tuan7_DoHuuTri_2205010.docx"),
        ("ai", ROOT / "Baocao" / "BaoCaoThuatToanAI_EduConnect_DoHuuTri_2205010.docx"),
    ]
    extracted = {}
    for tag, doc_path in sources:
        if not doc_path.exists():
            continue
        z = zipfile.ZipFile(doc_path)
        rels = z.read("word/_rels/document.xml.rels").decode("utf-8", "ignore")
        rel_map = dict(re.findall(r'Id="(rId\d+)"[^>]+Target="([^"]+)"', rels))
        d = Document(doc_path)
        idx_num = 1
        for p in d.paragraphs:
            for rid in re.findall(r'r:embed="(rId\d+)"', p._p.xml):
                tgt = rel_map.get(rid, "")
                if not tgt:
                    continue
                ext = Path(tgt).suffix or ".png"
                out_name = f"weekly_{tag}_{idx_num}{ext}"
                out_file = FIG_DIR / out_name
                out_file.write_bytes(z.read("word/" + tgt.lstrip("/")))
                extracted[f"{tag}_{idx_num}"] = out_file
                idx_num += 1
    return extracted


def generate_all():
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    draw_topo_roadmap()
    draw_monitoring_state()
    draw_hybrid_ai()
    draw_4tier_arch()
    draw_sqlserver_erd()
    draw_seq_study_gate()
    draw_seq_cancel_review()
    draw_mobile_apk()
    draw_sql_and_test_charts()
    extracted = extract_weekly_figures()
    all_pngs = sorted(FIG_DIR.glob("*"))
    print(f"GENERATED_AND_EXTRACTED: {len(all_pngs)} figures in {FIG_DIR}")
    return all_pngs, extracted


if __name__ == "__main__":
    generate_all()
