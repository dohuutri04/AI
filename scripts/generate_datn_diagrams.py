# -*- coding: utf-8 -*-
"""Sinh sơ đồ kiến trúc, thuật toán và biểu đồ số liệu thực tế cho Báo cáo ĐATN EduConnect.
Cỡ chữ chuẩn >= 13pt, canh lề rộng, đường gấp khúc sạch và tự động kiểm tra KHÔNG tràn viền / đè chữ.
"""
from __future__ import annotations

import re
import zipfile
from pathlib import Path
from docx import Document
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, FancyBboxPatch, Polygon, Rectangle

ROOT = Path(__file__).resolve().parent.parent
FIG_DIR = ROOT / "docs" / "datn_figures"

plt.rcParams["font.family"] = ["Segoe UI", "Arial", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


def _box(
    ax, x, y, w, h, text,
    fc="#EFF6FF", ec="#2563EB", tc="#0F172A",
    fs=13.0, bold=False, lw=1.45, pad=0.04, zorder=3,
):
    shadow = FancyBboxPatch(
        (x + pad + 0.07, y + pad - 0.07), max(0.2, w - 2 * pad), max(0.2, h - 2 * pad),
        boxstyle=f"round,pad={pad},rounding_size=0.14",
        facecolor="#CBD5E1", edgecolor="none", alpha=0.45, zorder=zorder - 1,
    )
    ax.add_patch(shadow)
    patch = FancyBboxPatch(
        (x + pad, y + pad), max(0.2, w - 2 * pad), max(0.2, h - 2 * pad),
        boxstyle=f"round,pad={pad},rounding_size=0.14",
        facecolor=fc, edgecolor=ec, linewidth=lw, zorder=zorder,
    )
    ax.add_patch(patch)
    txt = ax.text(
        x + w / 2, y + h / 2, text,
        ha="center", va="center", fontsize=fs,
        color=tc, fontweight="bold" if bold else "normal",
        linespacing=1.28, zorder=zorder + 1,
    )
    return patch, txt


def _arrow(
    ax, x1, y1, x2, y2, label="",
    color="#334155", rad=0.0, fs=13.0,
    lx=None, ly=None, lx_off=0.0, ly_off=0.35,
    ha="center", va="center",
    lw=2.0, zorder=2, pill_border="#E2E8F0",
):
    conn_style = f"arc3,rad={rad}" if rad else "arc3,rad=0"
    ax.annotate(
        "", xy=(x2, y2), xytext=(x1, y1),
        arrowprops=dict(
            arrowstyle="-|>,head_width=0.30,head_length=0.46",
            color=color, lw=lw, connectionstyle=conn_style, shrinkA=0, shrinkB=0,
        ),
        zorder=zorder,
    )
    if label:
        mx = lx if lx is not None else (x1 + x2) / 2 + lx_off
        my = ly if ly is not None else (y1 + y2) / 2 + ly_off
        ax.text(
            mx, my, label, ha=ha, va=va, fontsize=fs,
            color=color, fontweight="bold", linespacing=1.18,
            bbox=dict(
                boxstyle="round,pad=0.18",
                facecolor="white", edgecolor=pill_border, linewidth=0.9, alpha=0.98,
            ),
            zorder=zorder + 4,
        )


def _poly_arrow(
    ax, pts, label="", lx=None, ly=None,
    ha="center", va="center",
    color="#334155", fs=13.0, lw=2.0, zorder=2, pill_border="#E2E8F0",
):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    if len(pts) > 2:
        ax.plot(xs[:-1], ys[:-1], color=color, lw=lw, solid_capstyle="round", solid_joinstyle="round", zorder=zorder)
    p_prev, p_last = pts[-2], pts[-1]
    ax.annotate(
        "", xy=p_last, xytext=p_prev,
        arrowprops=dict(
            arrowstyle="-|>,head_width=0.30,head_length=0.46",
            color=color, lw=lw, shrinkA=0, shrinkB=0,
        ),
        zorder=zorder,
    )
    if label and lx is not None and ly is not None:
        ax.text(
            lx, ly, label, ha=ha, va=va, fontsize=fs,
            color=color, fontweight="bold", linespacing=1.18,
            bbox=dict(
                boxstyle="round,pad=0.18",
                facecolor="white", edgecolor=pill_border, linewidth=0.9, alpha=0.98,
            ),
            zorder=zorder + 4,
        )


def _new_canvas(w=11.0, h=8.8, xlim=(0, 15.6), ylim=(0, 12.0), title=""):
    fig, ax = plt.subplots(figsize=(w, h), dpi=220)
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.axis("off")
    if title:
        ax.text(
            (xlim[0] + xlim[1]) / 2, ylim[1] - 0.42, title,
            ha="center", va="center", fontsize=15.5, fontweight="bold", color="#0F172A",
        )
    return fig, ax


def _check_box_fit(fig, pairs, name):
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    warns = 0
    for patch, txt in pairs:
        tb = txt.get_window_extent(renderer=renderer)
        pb = patch.get_window_extent(renderer=renderer)
        if tb.x0 < pb.x0 + 12 or tb.x1 > pb.x1 - 12 or tb.y0 < pb.y0 + 10 or tb.y1 > pb.y1 - 10:
            warns += 1
            print(
                f"[WARN] Box overflow in {name}: text=({tb.x0:.1f},{tb.y0:.1f},{tb.x1:.1f},{tb.y1:.1f}) "
                f"vs box=({pb.x0:.1f},{pb.y0:.1f},{pb.x1:.1f},{pb.y1:.1f}) | {txt.get_text()[:40]!r}"
            )
    if warns == 0:
        print(f"[OK] {name}: 0 box overflows")


def draw_topo_roadmap():
    fig, ax = _new_canvas(11.4, 9.2, (0, 16.0), (0, 12.6), "Thuật toán Sắp xếp Topo (Kahn) & Chấm điểm Ưu tiên Lộ trình AI")
    pairs = []
    # Hàng 1 (y = 8.8 .. 11.4)
    pairs.append(_box(ax, 0.3, 8.8, 4.7, 2.6, "1. Nạp dữ liệu SQL Server\ncourses, enrollments,\ncourse_prerequisites,\ncourse_interests", "#EFF6FF", "#2563EB", fs=13.0, bold=True))
    pairs.append(_box(ax, 5.65, 8.8, 4.7, 2.6, "2. Tách môn xong (placed)\n& Tính Priority_Score(c)\n(HV + Quan tâm + Mở khóa)", "#F0FDF4", "#16A34A", fs=13.0, bold=True))
    pairs.append(_box(ax, 11.0, 8.8, 4.7, 2.6, "3. Lọc ứng viên Ready\nMọi môn tiên quyết\nđều nằm trong placed", "#FEF3C7", "#D97706", fs=13.0, bold=True))
    _arrow(ax, 5.0, 10.1, 5.65, 10.1)
    _arrow(ax, 10.35, 10.1, 11.0, 10.1)

    # Hàng 2 (y = 4.6 .. 7.1)
    pairs.append(_box(ax, 11.0, 4.6, 4.7, 2.5, "4. Sắp xếp giảm dần\n(đang học -> Priority\n-> tổng số học viên)", "#FDF2F8", "#DB2777", fs=13.0, bold=True))
    pairs.append(_box(ax, 5.65, 4.6, 4.7, 2.5, "5. Chọn môn đầu DS\nGán roadmap_order,\nthêm vào placed", "#EEF2FF", "#4F46E5", fs=13.0, bold=True))
    pairs.append(_box(ax, 0.3, 4.6, 4.7, 2.5, "6. Kiểm tra Chương trình\n(active_program_id)\nĐã xong 100% các môn?", "#ECFEFF", "#0891B2", fs=13.0, bold=True))

    _arrow(ax, 13.35, 8.8, 13.35, 7.1)
    _arrow(ax, 11.0, 5.85, 10.35, 5.85)
    _arrow(ax, 5.65, 5.85, 5.0, 5.85)

    # Đường lặp nằm ở y=7.65, chữ đặt phía TRÊN đường vẽ (y=8.22), tách hoàn toàn khỏi nét vẽ & viền hộp
    _poly_arrow(
        ax,
        [(8.0, 7.1), (8.0, 7.65), (12.2, 7.65), (12.2, 8.8)],
        label="Lặp đến hết", lx=10.1, ly=8.22, color="#4F46E5", fs=13.0, pill_border="#C7D2FE",
    )

    # Hàng 3 (y = 0.3 .. 2.9)
    pairs.append(_box(ax, 0.3, 0.3, 7.4, 2.6, "Chưa hoàn thành hết chương trình\n-> Hiện 'Môn mở khóa ngay' (can_learn_now)\n& 'Môn đang chờ tiên quyết' (locked_by_prereq)", "#F8FAFC", "#475569", fs=13.0))
    pairs.append(_box(ax, 8.3, 0.3, 7.4, 2.6, "Đã hoàn thành 100% chương trình (Demo1)\n-> Đề xuất Chương trình thay thế /\nnâng cao tiếp theo (alternative_programs)", "#DCFCE7", "#15803D", fs=13.0, bold=True))

    # Chữ 'Chưa xong' nằm bên TRÁI mũi tên dọc, chữ 'Hoàn thành 100%' nằm phía TRÊN nhánh ngang
    _arrow(ax, 2.35, 4.6, 2.35, 2.9, label="Chưa xong", lx=2.12, ly=3.75, ha="right", color="#475569", fs=13.0, pill_border="#CBD5E1")
    _poly_arrow(
        ax,
        [(4.1, 4.6), (4.1, 3.5), (12.0, 3.5), (12.0, 2.9)],
        label="Hoàn thành 100%", lx=8.1, ly=4.08, color="#15803D", fs=13.0, pill_border="#BBF7D0",
    )

    fig.tight_layout()
    _check_box_fit(fig, pairs, "fig_algo_topo_roadmap")
    fig.savefig(FIG_DIR / "fig_algo_topo_roadmap.png", dpi=220)
    plt.close(fig)


def draw_monitoring_state():
    fig, ax = _new_canvas(11.4, 9.6, (0, 16.0), (0, 13.0), "Máy trạng thái AI Giám sát Chuyên cần, Học bù & Hủy kết quả môn học")
    pairs = []

    # Hàng 1: 4 trạng thái (y = 9.7 .. 11.9)
    pairs.append(_box(ax, 0.3, 9.7, 3.1, 2.2, "Học bình thường\nwarnings = 0\nis_blocked = 0", "#DCFCE7", "#16A34A", fs=13.0, bold=True))
    pairs.append(_box(ax, 4.4, 9.7, 3.1, 2.2, "Nhắc lần 1/3\n(>= 3 ngày nghỉ)\nCảnh báo nhẹ", "#FEF9C3", "#CA8A04", fs=13.0, bold=True))
    pairs.append(_box(ax, 8.5, 9.7, 3.1, 2.2, "Nhắc lần 2/3\n(>= 5 ngày nghỉ)\nCảnh báo vừa", "#FFEDD5", "#EA580C", fs=13.0, bold=True))
    pairs.append(_box(ax, 12.6, 9.7, 3.1, 2.2, "Nhắc lần 3/3\n(>= 7 ngày nghỉ)\nNguy cơ hủy môn", "#FEE2E2", "#DC2626", fs=13.0, bold=True))

    _arrow(ax, 3.4, 10.65, 4.4, 10.65, ">= 3d", lx=3.9, ly=11.15, fs=13.0)
    _arrow(ax, 7.5, 10.65, 8.5, 10.65, ">= 5d", lx=8.0, ly=11.15, fs=13.0)
    _arrow(ax, 11.6, 10.65, 12.6, 10.65, ">= 7d", lx=12.1, ly=11.15, fs=13.0)

    # Hàng 2: Học bù (y = 5.1 .. 7.6)
    pairs.append(_box(
        ax, 2.7, 5.1, 10.0, 2.5,
        "HỌC BÙ CẢI THIỆN\n(Xem tài liệu / Video / Quiz / Học ở nhà)\n-> Gỡ 100% cảnh báo (0/3), ghi log makeup_study",
        "#DBEAFE", "#2563EB", fs=13.0, bold=True,
    ))

    # Nhãn đặt hẳn BÊN PHẢI hoặc BÊN TRÁI mũi tên dọc
    _poly_arrow(
        ax,
        [(2.7, 6.35), (1.35, 6.35), (1.35, 9.7)],
        label="Khôi phục", lx=1.58, ly=8.45, ha="left", color="#16A34A", fs=13.0, pill_border="#BBF7D0",
    )

    _arrow(ax, 5.95, 9.7, 5.95, 7.6, label="Học bù", lx=5.72, ly=8.65, ha="right", color="#2563EB", fs=13.0, pill_border="#BFDBFE")
    _arrow(ax, 10.05, 9.7, 10.05, 7.6, label="Học bù", lx=9.82, ly=8.65, ha="right", color="#2563EB", fs=13.0, pill_border="#BFDBFE")
    _poly_arrow(
        ax,
        [(13.2, 9.7), (13.2, 8.75), (11.75, 8.75), (11.75, 7.6)],
        label="Học bù kịp", lx=11.98, ly=8.15, ha="left", color="#2563EB", fs=13.0, pill_border="#BFDBFE",
    )

    # Hàng 3 (y = 0.35 .. 4.45)
    pairs.append(_box(
        ax, 10.9, 0.5, 4.8, 2.9,
        "HỦY KẾT QUẢ MÔN\n(KHÔNG cấm tài khoản)\nstatus = awaiting_appeal\nXóa tiến độ môn bị nhắc",
        "#FEE2E2", "#B91C1C", fs=13.0, bold=True,
    ))
    _arrow(
        ax, 15.05, 9.7, 15.05, 3.4,
        label="Sau 3 lần nhắc\nvẫn không học", lx=14.82, ly=6.4, ha="right", color="#B91C1C", fs=13.0, pill_border="#FECACA",
    )

    pairs.append(_box(
        ax, 5.6, 0.5, 4.5, 2.9,
        "Học viên xem chi tiết\n& điền lý do xem xét\n(status = pending)\n/xem-xet-mon-hoc/<id>",
        "#FEF3C7", "#B45309", fs=13.0, bold=True,
    ))
    _arrow(ax, 10.9, 1.95, 10.1, 1.95, color="#B91C1C")

    pairs.append(_box(
        ax, 0.3, 2.55, 4.0, 1.9,
        "Giảng viên DUYỆT\n-> Được học lại ngay\n(không phải ĐK lại)",
        "#DCFCE7", "#15803D", fs=13.0, bold=True,
    ))
    pairs.append(_box(
        ax, 0.3, 0.35, 4.0, 1.9,
        "Giảng viên TỪ CHỐI\n-> Xóa ĐK môn, buộc\nđăng ký lại (0%)",
        "#F1F5F9", "#475569", fs=13.0, bold=True,
    ))

    _poly_arrow(
        ax,
        [(5.6, 2.8), (4.95, 2.8), (4.95, 3.5), (4.3, 3.5)],
        label="Duyệt", lx=4.95, ly=4.15, color="#15803D", fs=13.0, pill_border="#BBF7D0",
    )
    _poly_arrow(
        ax,
        [(5.6, 1.3), (4.95, 1.3), (4.95, 1.3), (4.3, 1.3)],
        label="Từ chối", lx=4.95, ly=0.62, color="#475569", fs=13.0, pill_border="#CBD5E1",
    )

    fig.tight_layout()
    _check_box_fit(fig, pairs, "fig_ai_monitoring_state")
    fig.savefig(FIG_DIR / "fig_ai_monitoring_state.png", dpi=220)
    plt.close(fig)


def draw_weekly_ai_pipeline():
    """Vẽ lại Hình 2-5 (weekly_ai_1.png) cỡ chữ 13+, không tràn khung."""
    fig, ax = _new_canvas(11.4, 7.6, (0, 16.0), (0, 10.2), "Quy trình 6 bước: generate_ai_personalization(user_id, get_db, logger)")
    pairs = []
    # Hàng trên (y = 5.9 .. 8.7)
    pairs.append(_box(ax, 0.3, 5.9, 4.7, 2.8, "B1. Đọc SQL Server\n(đăng ký, tiến độ,\nkhóa học, đánh giá)", "#EFF6FF", "#1D4ED8", fs=13.0, bold=True))
    pairs.append(_box(ax, 5.65, 5.9, 4.7, 2.8, "B2. Phân đoạn HV\n(Segment) theo\n8 đặc trưng hành vi", "#EFF6FF", "#1D4ED8", fs=13.0, bold=True))
    pairs.append(_box(ax, 11.0, 5.9, 4.7, 2.8, "B3. Gợi ý khóa học\nTopological Sort (DAG)\n& Priority Score", "#EFF6FF", "#1D4ED8", fs=13.0, bold=True))
    _arrow(ax, 5.0, 7.3, 5.65, 7.3, color="#1D4ED8")
    _arrow(ax, 10.35, 7.3, 11.0, 7.3, color="#1D4ED8")

    # Hàng dưới (y = 2.2 .. 5.0)
    pairs.append(_box(ax, 11.0, 2.2, 4.7, 2.8, "B4. Tính Risk Score\n0–100 (f1 + f2 + f3)\n& Mức cảnh báo", "#EFF6FF", "#1D4ED8", fs=13.0, bold=True))
    pairs.append(_box(ax, 5.65, 2.2, 4.7, 2.8, "B5. Chọn bài kế tiếp\n(Next Lessons) &\nkiểm tra Study Gate", "#EFF6FF", "#1D4ED8", fs=13.0, bold=True))
    pairs.append(_box(ax, 0.3, 2.2, 4.7, 2.8, "B6. AI Coach Lai\nCache -> Gemini/Claude\n-> Rule Fallback", "#EFF6FF", "#1D4ED8", fs=13.0, bold=True))
    _arrow(ax, 13.35, 5.9, 13.35, 5.0, color="#1D4ED8")
    _arrow(ax, 11.0, 3.6, 10.35, 3.6, color="#1D4ED8")
    _arrow(ax, 5.65, 3.6, 5.0, 3.6, color="#1D4ED8")

    # Hộp đầu ra (y = 0.25 .. 1.65)
    pairs.append(_box(
        ax, 0.3, 0.25, 15.4, 1.4,
        "Đầu ra ai_profile: segment · risk_score · recommendations\nnext_lessons · reminder · coach_message",
        "#F0FDF4", "#15803D", fs=13.0, bold=True,
    ))
    _arrow(ax, 2.65, 2.2, 2.65, 1.65, color="#15803D")

    fig.tight_layout()
    _check_box_fit(fig, pairs, "weekly_ai_1")
    fig.savefig(FIG_DIR / "weekly_ai_1.png", dpi=220)
    plt.close(fig)


def draw_hybrid_ai():
    fig, ax = _new_canvas(11.6, 9.4, (0, 16.4), (0, 12.6), "Kiến trúc Hybrid AI Cá nhân hóa (Cloud LLM + Cache TTL + Rule Fallback)")
    pairs = []

    pairs.append(_box(ax, 0.3, 7.8, 4.7, 3.1, "1. Dữ liệu SQL Server\n• avg_progress, stalled\n• inactivity_days, quiz\n• rank & reliability", "#EFF6FF", "#2563EB", fs=13.0, bold=True))
    pairs.append(_box(ax, 0.3, 2.8, 4.7, 3.1, "2. Tầng Xác định\n• Decision List\n• Risk Score (f1+f2+f3)\n• Topo Roadmap & Next", "#F0FDF4", "#16A34A", fs=13.0, bold=True))
    _arrow(ax, 2.65, 7.8, 2.65, 5.9, color="#2563EB")

    # Cột giữa đặt ở x = 6.2 .. 11.0
    pairs.append(_box(ax, 6.2, 8.6, 4.8, 2.4, "3A. Bộ nhớ đệm (Cache)\nSignature 8 đặc trưng\nTTL = 300s (Max 500)", "#FEF3C7", "#D97706", fs=13.0, bold=True))
    pairs.append(_box(ax, 6.2, 4.5, 4.8, 2.4, "3B. Cloud LLM API\nClaude / Google Gemini\nTimeout <= 10s, ẩn PII", "#EEF2FF", "#4F46E5", fs=13.0, bold=True))
    pairs.append(_box(ax, 6.2, 0.4, 4.8, 2.4, "3C. Rule Fallback\nSinh lời khuyên 5 dòng\nHoạt động offline 100%", "#F1F5F9", "#475569", fs=13.0, bold=True))

    # Cột phải
    pairs.append(_box(ax, 12.1, 4.2, 4.0, 3.0, "4. Kết quả\nai_profile JSON\n• Web / Mobile App\n• Ghi coach_source", "#ECFEFF", "#0891B2", fs=13.0, bold=True))

    # Đặt toàn bộ nhãn sang BÊN TRÁI / BÊN PHẢI / PHÍA TRÊN mũi tên
    _poly_arrow(
        ax, [(5.0, 4.35), (5.65, 4.35), (5.65, 9.8), (6.2, 9.8)],
        label="Kiểm tra\nCache", lx=5.42, ly=6.85, ha="right", color="#D97706", fs=13.0, pill_border="#FDE68A",
    )
    _arrow(ax, 8.45, 8.6, 8.45, 6.9, label="Cache Miss", lx=8.68, ly=7.75, ha="left", color="#4F46E5", fs=13.0, pill_border="#C7D2FE")
    _arrow(ax, 8.45, 4.5, 8.45, 2.8, label="Lỗi / 402 / Offline", lx=8.68, ly=3.65, ha="left", color="#DC2626", fs=13.0, pill_border="#FECACA")

    _poly_arrow(
        ax, [(11.0, 9.8), (14.1, 9.8), (14.1, 7.2)],
        label="Cache Hit", lx=12.6, ly=10.35, color="#16A34A", fs=13.0, pill_border="#BBF7D0",
    )
    _arrow(ax, 11.0, 5.7, 12.1, 5.7, label="OK", lx=11.55, ly=6.28, color="#4F46E5", fs=13.0, pill_border="#C7D2FE")
    _poly_arrow(
        ax, [(11.0, 1.6), (14.1, 1.6), (14.1, 4.2)],
        label="Fallback", lx=12.6, ly=1.02, color="#475569", fs=13.0, pill_border="#CBD5E1",
    )

    fig.tight_layout()
    _check_box_fit(fig, pairs, "fig_hybrid_ai_flow")
    fig.savefig(FIG_DIR / "fig_hybrid_ai_flow.png", dpi=220)
    plt.close(fig)


def draw_4tier_arch():
    fig, ax = _new_canvas(11.4, 9.8, (0, 16.0), (0, 13.4), "Kiến trúc Tổng thể 4 Tầng & Triển khai Hệ thống EduConnect")
    pairs = []

    pairs.append(_box(
        ax, 0.3, 9.8, 7.4, 2.5,
        "Tầng 1A: Web Client (HTML5/CSS3/Jinja2)\nHọc tập, Study Gate, Quiz 3 ngày,\nXem xét môn & Admin (/admin/*)",
        "#EFF6FF", "#2563EB", fs=13.0, bold=True,
    ))
    pairs.append(_box(
        ax, 8.3, 9.8, 7.4, 2.5,
        "Tầng 1B: Mobile App (Android .apk / Expo 58)\nReact Native 0.88, TypeScript,\nEAS Build, LAN HTTP Cleartext",
        "#EEF2FF", "#4F46E5", fs=13.0, bold=True,
    ))

    pairs.append(_box(
        ax, 0.3, 6.4, 15.4, 2.0,
        "Tầng 2: Cổng API & Xác thực Kép (Flask 129 Routes · 0.0.0.0:5000)\nCookie Session (Web) + Bearer Token itsdangerous (Mobile) + Study Gate & Quyền GV",
        "#F0FDF4", "#16A34A", fs=13.0, bold=True,
    ))
    # Nhãn đặt hẳn BÊN PHẢI mũi tên dọc (ha="left") nên không bao giờ cắt ngang mũi tên
    _arrow(ax, 3.6, 9.8, 3.6, 8.4, label="Session Cookie", lx=3.85, ly=9.1, ha="left", color="#2563EB", fs=13.0, pill_border="#BFDBFE")
    _arrow(ax, 11.1, 9.8, 11.1, 8.4, label="REST + Bearer Token", lx=11.35, ly=9.1, ha="left", color="#4F46E5", fs=13.0, pill_border="#C7D2FE")

    pairs.append(_box(
        ax, 0.3, 3.0, 7.4, 2.4,
        "Tầng 3A: Nghiệp vụ Học tập\nlearning_ecosystem.py · upload_service\nNâng hạng, BXH, Học tại nhà, Tuyển GV/TG",
        "#FEF3C7", "#D97706", fs=13.0, bold=True,
    ))
    pairs.append(_box(
        ax, 8.3, 3.0, 7.4, 2.4,
        "Tầng 3B: AI Cá nhân hóa & Giám sát\nai_personalization.py (Topo, Risk, Gemini)\nCảnh báo 3 lần, Học bù, Hủy kết quả môn",
        "#FDF2F8", "#DB2777", fs=13.0, bold=True,
    ))
    _arrow(ax, 4.0, 6.4, 4.0, 5.4, color="#16A34A")
    _arrow(ax, 12.0, 6.4, 12.0, 5.4, color="#16A34A")

    pairs.append(_box(
        ax, 0.3, 0.25, 15.4, 2.0,
        "Tầng 4: Dual DB Adapter -> Microsoft SQL Server (SSMS 21 · .\\SQLEXPRESS · 36 bảng)\nBiên dịch tự động SQLite <-> T-SQL (ODBC Driver 17 / pyodbc) · 10/10 Unit Tests",
        "#F1F5F9", "#334155", fs=13.0, bold=True,
    ))
    _arrow(ax, 4.0, 3.0, 4.0, 2.25, color="#334155")
    _arrow(ax, 12.0, 3.0, 12.0, 2.25, color="#334155")

    fig.tight_layout()
    _check_box_fit(fig, pairs, "fig_system_arch_4tier")
    fig.savefig(FIG_DIR / "fig_system_arch_4tier.png", dpi=220)
    plt.close(fig)


def draw_sqlserver_erd():
    fig, ax = _new_canvas(12.2, 10.6, (0, 17.6), (0, 14.6), "Sơ đồ Quan hệ Dữ liệu Mở rộng trên SQL Server (EduConnect - 36 bảng)")
    pairs = []
    # 3 cột rộng 4.7 đơn vị, khoảng hở ngang 1.45 đơn vị để nhãn không đè viền/mũi tên
    pairs.append(_box(ax, 0.3, 10.2, 4.7, 3.2, "dbo.courses (PK: id)\ntitle, slug, price, level\ntotal_lessons, students\ninterest_count, rating\nFK: instructor_id, cat_id", "#F0FDF4", "#16A34A", fs=13.0, bold=True))
    pairs.append(_box(ax, 6.45, 10.2, 4.7, 3.2, "dbo.users (PK: id)\nname, email, wallet\nstudent_rank, points\nreliability, quality\ninactivity_warnings", "#EFF6FF", "#2563EB", fs=13.0, bold=True))
    pairs.append(_box(ax, 12.6, 10.2, 4.7, 3.2, "dbo.training_programs\ntitle, slug, level\n<-> program_courses\n(program_id, course_id,\nstep_order)", "#FEF3C7", "#D97706", fs=13.0, bold=True))

    pairs.append(_box(ax, 0.3, 5.2, 4.7, 3.4, "dbo.lessons -> materials\n& dbo.lesson_exercises\nTài liệu MD + Quiz\n<-> study_tracking\n(video, materials_viewed)", "#ECFEFF", "#0891B2", fs=13.0))
    pairs.append(_box(ax, 6.45, 5.2, 4.7, 3.4, "dbo.enrollments (u, c)\nprogress, enrolled_at\n<-> course_prerequisites\n(course_id, prereq_id)\n<-> course_interests", "#EEF2FF", "#4F46E5", fs=13.0))
    pairs.append(_box(ax, 12.6, 5.2, 4.7, 3.4, "dbo.course_review_requests\nuser_id, course_id\nstatus, cancel_reason\nstudent_reason, reviewer\n(awaiting/pending/approved)", "#FEE2E2", "#DC2626", fs=13.0, bold=True))

    pairs.append(_box(ax, 0.3, 0.3, 4.7, 3.4, "dbo.lesson_quiz_attempts\n& dbo.lesson_study_plans\nscore_pct, passed\nweak_points\nplan_json (3 ngày)", "#F8FAFC", "#475569", fs=13.0))
    pairs.append(_box(ax, 6.45, 0.3, 4.7, 3.4, "dbo.learner_monitoring_logs\n& dbo.ai_notifications\nevent_type, focus_delta\nwarning_step, is_read", "#FDF2F8", "#DB2777", fs=13.0))
    pairs.append(_box(ax, 12.6, 0.3, 4.7, 3.4, "dbo.user_evaluations,\nrank_history & home_study\ndaily_goal_mins, streak\nteacher_job_posts", "#F0FDF4", "#15803D", fs=13.0))

    # Nhãn ngang nằm phía TRÊN mũi tên; nhãn dọc nằm BÊN PHẢI / BÊN TRÁI mũi tên
    _arrow(ax, 5.0, 11.75, 6.45, 11.75, label="instructor", lx=5.72, ly=12.35, fs=13.0)
    _arrow(ax, 11.15, 11.75, 12.6, 11.75, label="active", lx=11.88, ly=12.35, fs=13.0)

    _arrow(ax, 2.65, 10.2, 2.65, 8.6, label="1..N", lx=2.88, ly=9.4, ha="left", fs=13.0)
    _arrow(ax, 8.8, 10.2, 8.8, 8.6, label="1..N", lx=8.57, ly=9.4, ha="right", fs=13.0)
    _poly_arrow(ax, [(10.1, 10.2), (10.1, 9.2), (14.95, 9.2), (14.95, 8.6)], label="1..N", lx=12.5, ly=9.72, fs=13.0)

    _arrow(ax, 5.0, 6.85, 6.45, 6.85, label="prereq", lx=5.72, ly=7.45, fs=13.0)
    _arrow(ax, 11.15, 6.65, 12.6, 6.65, label="cancel /\nappeal", lx=11.88, ly=7.55, fs=13.0)

    _arrow(ax, 2.65, 5.2, 2.65, 3.7)
    _arrow(ax, 8.8, 5.2, 8.8, 3.7)
    _arrow(ax, 14.95, 5.2, 14.95, 3.7)

    fig.tight_layout()
    _check_box_fit(fig, pairs, "fig_sqlserver_erd_new")
    fig.savefig(FIG_DIR / "fig_sqlserver_erd_new.png", dpi=220)
    plt.close(fig)


def _draw_sequence(filename, title, actors_spec, steps_spec, box_fc, box_ec):
    fig, ax = _new_canvas(11.6, 10.0, (0, 16.4), (0, 14.0), title)
    pairs = []
    for x, name in actors_spec:
        pairs.append(_box(ax, x - 1.65, 11.8, 3.3, 1.25, name, box_fc, box_ec, fs=13.0, bold=True, zorder=3))
        ax.plot([x, x], [0.35, 11.8], linestyle="--", color="#94A3B8", lw=1.4, zorder=1)

    for y, x1, x2, lbl, col in steps_spec:
        ax.annotate(
            "", xy=(x2, y), xytext=(x1, y),
            arrowprops=dict(
                arrowstyle="-|>,head_width=0.30,head_length=0.45",
                color=col, lw=2.2, shrinkA=0, shrinkB=0,
            ),
            zorder=3,
        )
        mx = (x1 + x2) / 2
        ax.text(
            mx, y + 0.42, lbl, ha="center", va="center", fontsize=13.0,
            color=col, fontweight="bold", linespacing=1.18,
            bbox=dict(
                boxstyle="round,pad=0.18",
                facecolor="white", edgecolor="#E2E8F0", linewidth=0.9, alpha=1.0,
            ),
            zorder=6,
        )

    fig.tight_layout()
    _check_box_fit(fig, pairs, filename)
    fig.savefig(FIG_DIR / filename, dpi=220)
    plt.close(fig)


def draw_seq_study_gate():
    actors = [(1.85, "Học viên"), (5.95, "Web / Mobile"), (10.25, "Flask & Gate"), (14.55, "SQL Server")]
    steps = [
        (10.55, 1.85, 5.95, "1. Mở bài học & đọc tài liệu", "#0F172A"),
        (9.20, 5.95, 10.25, "2. POST /api/study-progress", "#2563EB"),
        (7.85, 10.25, 14.55, "3. Lưu tracking & gỡ cảnh báo", "#16A34A"),
        (6.50, 10.25, 5.95, "4. Trả can_take_quiz = True", "#16A34A"),
        (5.15, 1.85, 5.95, "5. Làm & nộp bài trắc nghiệm", "#0F172A"),
        (3.80, 5.95, 10.25, "6. POST /submit-lesson-quiz", "#D97706"),
        (2.45, 10.25, 14.55, "7. Chấm điểm, lưu & sync 3 ngày", "#4F46E5"),
        (1.10, 10.25, 5.95, "8. Trả điểm, AI & XP/Rank", "#0F172A"),
    ]
    _draw_sequence(
        "fig_seq_study_gate_quiz.png",
        "Sơ đồ tuần tự: Học tài liệu/Video, Study Gate & Chấm điểm Quiz 3 ngày",
        actors, steps, "#EFF6FF", "#2563EB",
    )


def draw_seq_cancel_review():
    actors = [(1.85, "Học viên"), (5.95, "AI Giám sát"), (10.25, "Flask & SQL"), (14.55, "Giảng viên / Admin")]
    steps = [
        (10.55, 5.95, 10.25, "1. Quét 3 lần nhắc -> Hủy kết quả", "#DC2626"),
        (9.20, 10.25, 1.85, "2. Thông báo & nút 'Xem & Gửi xem xét'", "#B91C1C"),
        (7.85, 1.85, 10.25, "3. POST /review-request (điền lý do)", "#2563EB"),
        (6.50, 10.25, 14.55, "4. Đẩy đơn pending lên Quản lý", "#D97706"),
        (5.15, 14.55, 10.25, "5A. [DUYỆT] Mở lại enrollment học lại", "#16A34A"),
        (3.80, 10.25, 1.85, "6A. Thông báo 'Được học lại ngay'", "#16A34A"),
        (2.45, 14.55, 10.25, "5B. [TỪ CHỐI] Xóa enrollment môn đó", "#64748B"),
        (1.10, 10.25, 1.85, "6B. Buộc ĐK lại & học từ đầu (0%)", "#64748B"),
    ]
    _draw_sequence(
        "fig_seq_cancel_review.png",
        "Sơ đồ tuần tự: Hủy kết quả môn học, Gửi xem xét & Quyết định Giảng viên",
        actors, steps, "#FEF2F2", "#DC2626",
    )


def draw_mobile_apk():
    fig, ax = _new_canvas(11.6, 8.8, (0, 16.2), (0, 11.8), "Kiến trúc Mobile App (React Native / Expo SDK 58) & Đóng gói Android .apk")
    pairs = []
    # Hàng 1: 3 cột rộng 4.8 đơn vị
    pairs.append(_box(ax, 0.3, 5.7, 4.8, 4.5, "Điều hướng Root\n1. AuthScreen (IP)\n2. MainTabs:\n   Dashboard · Courses\n   Learning · Settings\n3. CourseDetailScreen", "#EFF6FF", "#2563EB", fs=13.0, bold=True))
    pairs.append(_box(ax, 5.7, 5.7, 4.8, 4.5, "Cấu hình Độc lập SDK 58\n- ID: vn.educonnect.app\n- usesCleartextTraffic\n- iOS ArbitraryLoads\n- expo-font@58.0.12\n- TypeScript React 19", "#F0FDF4", "#16A34A", fs=13.0, bold=True))
    pairs.append(_box(ax, 11.1, 5.7, 4.8, 4.5, "EAS Cloud Build\n- Profile 'preview': APK\n- Vượt Gradle & R8\n- Build ID: 0b5012ad\n- Xuất .apk cài trực tiếp\n  không cần Expo Go", "#FEF3C7", "#D97706", fs=13.0, bold=True))

    # Hàng 2 (rộng 15.6)
    pairs.append(_box(
        ax, 0.3, 0.4, 15.6, 3.6,
        "Giao tiếp API từ Android (.apk) -> Máy chủ Flask LAN (http://192.168.1.25:5000)\n"
        "• Bearer Token lưu trong AsyncStorage + Tùy chỉnh URL Server tại màn hình Login\n"
        "• Tài liệu/Video Study Gate · Quiz 3 ngày · Nâng hạng & BXH · Học bù & Xem xét",
        "#EEF2FF", "#4F46E5", fs=13.0, bold=True,
    ))

    _arrow(ax, 5.1, 7.95, 5.7, 7.95)
    _arrow(ax, 10.5, 7.95, 11.1, 7.95)
    _arrow(ax, 2.7, 5.7, 2.7, 4.0, color="#4F46E5")
    _arrow(ax, 13.5, 5.7, 13.5, 4.0, color="#4F46E5")

    fig.tight_layout()
    _check_box_fit(fig, pairs, "fig_mobile_nav_apk")
    fig.savefig(FIG_DIR / "fig_mobile_nav_apk.png", dpi=220)
    plt.close(fig)


def draw_sql_and_test_charts():
    fig, ax = plt.subplots(figsize=(10.6, 5.8), dpi=220)
    labels = ["Bảng SQL\nServer", "Khóa học", "Bài học", "Tài liệu\nMD", "Bài tập\nQuiz", "Tiên quyết", "Chương\ntrình ĐT"]
    vals = [36, 14, 70, 137, 208, 16, 6]
    colors = ["#475569", "#2563EB", "#0891B2", "#16A34A", "#D97706", "#DB2777", "#4F46E5"]
    bars = ax.bar(labels, vals, color=colors, width=0.56)
    for bar, v in zip(bars, vals):
        ax.text(bar.get_x() + bar.get_width() / 2, v + 5, str(v), ha="center", va="bottom", fontweight="bold", fontsize=13.5)
    ax.set_title("Thống kê quy mô dữ liệu thực tế trong Microsoft SQL Server (EduConnect)", fontsize=15.0, fontweight="bold", pad=14)
    ax.set_ylabel("Số lượng bản ghi / thực thể", fontsize=13.0)
    ax.tick_params(axis="both", labelsize=13.0)
    ax.set_ylim(0, 245)
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig_sqlserver_stats_chart.png", dpi=220)
    plt.close(fig)

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10.2, 8.2), dpi=220)
    stages = ["Tuần 6\n(Core MVC)", "Tuần 7\n(TA & Quiz)", "Tuần 10\n(AI Module)", "Tích hợp cuối\n(SQL/Mobile/AI)"]
    passed_counts = [40, 55, 34, 10]
    b1 = ax1.bar(stages, passed_counts, color=["#3B82F6", "#06B6D4", "#8B5CF6", "#16A34A"], width=0.46)
    for b, v in zip(b1, passed_counts):
        ax1.text(b.get_x() + b.get_width() / 2, v + 1.8, f"{v} Pass", ha="center", fontweight="bold", fontsize=13.0)
    ax1.set_title("Số ca kiểm thử đạt (100% Pass qua các giai đoạn)", fontsize=14.5, fontweight="bold", pad=10)
    ax1.tick_params(axis="both", labelsize=13.0)
    ax1.set_ylim(0, 70)
    ax1.grid(axis="y", linestyle="--", alpha=0.3)

    cats = ["Study Gate & Quiz", "Học bù & Xem xét", "Lộ trình Topo & Xếp hạng", "Tuyển GV/TG & Mobile API"]
    suites = [2, 2, 2, 4]
    b2 = ax2.barh(cats, suites, color=["#2563EB", "#DC2626", "#16A34A", "#D97706"], height=0.52)
    for b, v in zip(b2, suites):
        ax2.text(v + 0.12, b.get_y() + b.get_height() / 2, f"{v}/{v} OK", va="center", fontweight="bold", fontsize=13.0)
    ax2.set_title("Phân bổ 10/10 Integration Tests cuối cùng (5,986s)", fontsize=14.5, fontweight="bold", pad=10)
    ax2.tick_params(axis="both", labelsize=13.0)
    ax2.set_xlim(0, 5.2)
    ax2.grid(axis="x", linestyle="--", alpha=0.3)

    fig.tight_layout(h_pad=2.2)
    fig.savefig(FIG_DIR / "fig_test_results_chart.png", dpi=220)
    plt.close(fig)


def _draw_stickman(ax, x, y, label, side="left", fs=13.0, color="#0F172A"):
    """Vẽ tác nhân Use Case (người que) với nhãn đặt bên ngoài hoàn toàn (không bao giờ cắt đường nối)."""
    # Đầu (tâm y + 0.42, bán kính 0.19)
    head = Circle((x, y + 0.42), 0.19, facecolor="white", edgecolor=color, lw=1.8, zorder=4)
    ax.add_patch(head)
    # Thân, tay, chân
    ax.plot([x, x], [y - 0.12, y + 0.23], color=color, lw=1.8, zorder=4)
    ax.plot([x - 0.30, x + 0.30], [y + 0.10, y + 0.10], color=color, lw=1.8, zorder=4)
    ax.plot([x, x - 0.24], [y - 0.12, y - 0.48], color=color, lw=1.8, zorder=4)
    ax.plot([x, x + 0.24], [y - 0.12, y - 0.48], color=color, lw=1.8, zorder=4)

    if side == "left":
        lx, ly, ha, va = x - 0.40, y + 0.05, "right", "center"
    elif side == "right":
        lx, ly, ha, va = x + 0.40, y + 0.05, "left", "center"
    else:  # "bottom"
        lx, ly, ha, va = x, y - 0.62, "center", "top"
    ax.text(
        lx, ly, label, ha=ha, va=va, fontsize=fs, color=color,
        fontweight="bold", linespacing=1.18, zorder=6,
    )


def _draw_usecase(ax, cx, cy, rx, ry, label, fs=13.0, fc="#FFFFFF", ec="#334155"):
    sh = Ellipse((cx + 0.06, cy - 0.06), rx * 2, ry * 2, facecolor="#CBD5E1", edgecolor="none", alpha=0.45, zorder=2)
    ax.add_patch(sh)
    ell = Ellipse((cx, cy), rx * 2, ry * 2, facecolor=fc, edgecolor=ec, lw=1.4, zorder=3)
    ax.add_patch(ell)
    txt = ax.text(
        cx, cy, label, ha="center", va="center", fontsize=fs,
        color="#0F172A", linespacing=1.22, zorder=4,
    )
    return ell, txt


def _uc_canvas(w, h, xlim, ylim, sys_box, sys_title):
    fig, ax = plt.subplots(figsize=(w, h), dpi=220)
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.axis("off")
    sx, sy, sw, sh = sys_box
    rect = Rectangle((sx, sy), sw, sh, facecolor="#F8FAFC", edgecolor="#334155", lw=1.6, zorder=1)
    ax.add_patch(rect)
    top_pad = 0.56 if "\n" in sys_title else 0.42
    ax.text(
        sx + sw / 2, sy + sh - top_pad, sys_title,
        ha="center", va="center", fontsize=14.0, fontweight="bold", color="#0F172A",
        linespacing=1.2, zorder=5,
    )
    return fig, ax


def draw_weekly_use_cases():
    # ---- Hình 3-1: Use Case tổng quát (tách hoàn toàn chữ tác nhân & tiêu đề khỏi mọi đường nối / viền) ----
    fig, ax = _uc_canvas(
        11.8, 11.2, (0, 19.0), (0, 16.0),
        sys_box=(4.7, 0.35, 9.2, 15.3),
        sys_title="Hệ thống quản lý học tập trực tuyến\nEduConnect",
    )
    uc_x, rx, ry = 9.3, 3.45, 0.71
    uc_ys = [13.5, 11.75, 10.0, 8.25, 6.5, 4.75, 3.0, 1.25]
    uc_labels = [
        "Quản lý tài khoản & vai trò",
        "Tìm kiếm & đăng ký khóa học",
        "Học tập & làm bài kiểm tra",
        "Mở & quản lý khóa học",
        "Thống kê, báo cáo & giám sát",
        "Tuyển & quản lý trợ giảng",
        "Hỗ trợ giảng dạy &\ncảnh báo nguy cơ",
        "Theo dõi tiến độ &\ngợi ý cá nhân hóa",
    ]
    for cy, lbl in zip(uc_ys, uc_labels):
        _draw_usecase(ax, uc_x, cy, rx, ry, lbl, fs=13.0)

    # Đặt nhãn hợp lý để KHÔNG đường nối / kế thừa nào đi qua chữ
    _draw_stickman(ax, 2.7, 13.0, "Khách", side="left", fs=13.0)
    _draw_stickman(ax, 3.4, 9.2, "Người dùng\n(Sinh viên)", side="left", fs=13.0)
    _draw_stickman(ax, 3.4, 5.2, "Giảng viên", side="bottom", fs=13.0)
    _draw_stickman(ax, 2.0, 1.9, "Trợ giảng", side="bottom", fs=13.0)

    _draw_stickman(ax, 15.1, 9.8, "Quản trị viên", side="right", fs=13.0)
    _draw_stickman(ax, 15.1, 2.8, "Mô-đun AI", side="right", fs=13.0)

    # Kế thừa gộp sạch vào 1 mũi tên đi lên chân Người dùng (không cắt qua chữ Giảng viên / Người dùng)
    ax.plot([2.0, 2.0, 3.4], [2.55, 6.65, 6.65], color="#0F172A", lw=1.6, zorder=2)
    ax.plot([3.4, 3.4], [5.85, 6.65], color="#0F172A", lw=1.6, zorder=2)
    ax.annotate("", xy=(3.4, 8.50), xytext=(3.4, 6.65),
                arrowprops=dict(arrowstyle="-|>,head_width=0.30,head_length=0.45", facecolor="white", edgecolor="#0F172A", lw=1.6), zorder=2)

    lx_in = uc_x - rx
    rx_in = uc_x + rx
    for i in (0, 1):
        ax.plot([3.1, lx_in], [13.0, uc_ys[i]], color="#0F172A", lw=1.5, zorder=2)
    for i in (0, 1, 2, 5, 7):
        ax.plot([3.8, lx_in], [9.2, uc_ys[i]], color="#0F172A", lw=1.5, zorder=2)
    for i in (3, 4, 5, 6):
        ax.plot([3.8, lx_in], [5.2, uc_ys[i]], color="#0F172A", lw=1.5, zorder=2)
    ax.plot([2.4, lx_in], [1.9, uc_ys[6]], color="#0F172A", lw=1.5, zorder=2)
    for i in (0, 3, 4):
        ax.plot([14.7, rx_in], [9.8, uc_ys[i]], color="#0F172A", lw=1.5, zorder=2)
    for i in (4, 6, 7):
        ax.plot([14.7, rx_in], [2.8, uc_ys[i]], color="#0F172A", lw=1.5, zorder=2)

    fig.tight_layout()
    fig.savefig(FIG_DIR / "weekly_tuan3_1.png", dpi=220)
    plt.close(fig)

    # ---- Hình 3-2: Tài khoản & vai trò (chữ lớn ~13pt trên Word, Admin nối đủ UC02-UC05) ----
    fig, ax = plt.subplots(figsize=(7.6, 6.2), dpi=240)
    ax.set_xlim(0, 15.2); ax.set_ylim(0, 12.4); ax.axis("off")
    sx2, sy2, sw2, sh2 = 3.5, 0.35, 8.2, 11.7
    ax.add_patch(Rectangle((sx2, sy2), sw2, sh2, facecolor="#F8FAFC", edgecolor="#334155", lw=1.4, zorder=1))
    ax.text(sx2 + sw2 / 2, sy2 + sh2 - 0.55, "Phân hệ Quản lý tài khoản & vai trò",
            ha="center", va="center", fontsize=14.0, fontweight="bold", color="#0F172A", zorder=5)
    ys = [10.0, 8.0, 6.0, 3.9, 1.7]
    lbls = [
        "UC01. Đăng ký tài khoản",
        "UC02. Đăng nhập",
        "UC03. Đăng xuất",
        "UC04. Quản lý hồ sơ\ncá nhân",
        "UC05. Quản lý tài khoản\n& vai trò",
    ]
    cx_uc2, rx2, ry2 = sx2 + sw2 / 2, 3.35, 0.80
    for cy, lbl in zip(ys, lbls):
        _draw_usecase(ax, cx_uc2, cy, rx2, ry2, lbl, fs=13.5)
    _draw_stickman(ax, 2.1, 9.0, "Khách", side="left", fs=13.5, color="#1E293B")
    _draw_stickman(ax, 2.1, 5.4, "Người dùng", side="left", fs=13.5, color="#1E293B")
    _draw_stickman(ax, 12.8, 4.9, "Quản trị viên", side="right", fs=13.5, color="#1E293B")
    for i in (0, 1):
        ax.plot([2.5, cx_uc2 - rx2], [9.0, ys[i]], color="#334155", lw=1.3)
    for i in (1, 2, 3):
        ax.plot([2.5, cx_uc2 - rx2], [5.4, ys[i]], color="#334155", lw=1.3)
    for i in (1, 2, 3, 4):
        ax.plot([12.4, cx_uc2 + rx2], [4.9, ys[i]], color="#334155", lw=1.3)
    fig.savefig(FIG_DIR / "weekly_tuan3_2.png", dpi=240, bbox_inches="tight", pad_inches=0.12)
    plt.close(fig)

    # ---- Hình 3-3: Học tập & theo dõi tiến độ (<<extend>>, <<include>> đặt lệch nét đứt!) ----
    fig, ax = _uc_canvas(11.6, 10.6, (0, 17.8), (0, 15.0), (4.4, 0.4, 13.0, 14.2), "Phân hệ Học tập, Study Gate & theo dõi tiến độ")
    ys3 = [12.7, 10.6, 8.5, 6.0, 3.7, 1.6]
    lbls3 = [
        "UC06. Tìm kiếm & xem\nchi tiết khóa học",
        "UC07. Đăng ký tham gia\nkhóa học",
        "UC10. Đặt câu hỏi\ntrong bài học",
        "UC08. Học bài giảng",
        "UC11. Làm bài tập /\ntrắc nghiệm",
        "UC13. Xem tiến độ\nhọc tập cá nhân",
    ]
    for cy, lbl in zip(ys3, lbls3):
        _draw_usecase(ax, 7.6, cy, 2.7, 0.78, lbl, fs=13.0)
    _draw_usecase(ax, 14.3, 6.0, 2.65, 0.78, "UC09. Ghi nhận\ntiến độ học tập", fs=13.0)
    _draw_usecase(ax, 14.3, 3.7, 2.65, 0.78, "UC12. Chấm điểm\ntự động", fs=13.0)

    _draw_stickman(ax, 2.4, 12.2, "Khách", side="left", fs=13.0)
    _draw_stickman(ax, 2.4, 5.6, "Người dùng\n(Sinh viên)", side="left", fs=13.0)
    ax.plot([2.8, 4.9], [12.2, ys3[0]], color="#0F172A", lw=1.5)
    for cy in ys3:
        ax.plot([2.8, 4.9], [5.6, cy], color="#0F172A", lw=1.5)

    # <<extend>> & <<include>>: đặt nhãn BÊN PHẢI hoặc PHÍA TRÊN mũi tên nét đứt
    ax.annotate("", xy=(7.6, 6.78), xytext=(7.6, 7.72),
                arrowprops=dict(arrowstyle="->,head_width=0.25", linestyle="--", color="#0F172A", lw=1.5))
    ax.text(7.85, 7.25, "«extend»", ha="left", va="center", fontsize=13.0, style="italic", color="#0F172A")

    ax.annotate("", xy=(11.65, 6.0), xytext=(10.3, 6.0),
                arrowprops=dict(arrowstyle="->,head_width=0.25", linestyle="--", color="#0F172A", lw=1.5))
    ax.text(10.97, 6.45, "«include»", ha="center", va="bottom", fontsize=13.0, style="italic", color="#0F172A")

    ax.annotate("", xy=(11.65, 3.7), xytext=(10.3, 3.7),
                arrowprops=dict(arrowstyle="->,head_width=0.25", linestyle="--", color="#0F172A", lw=1.5))
    ax.text(10.97, 4.15, "«include»", ha="center", va="bottom", fontsize=13.0, style="italic", color="#0F172A")

    fig.tight_layout()
    fig.savefig(FIG_DIR / "weekly_tuan3_3.png", dpi=220)
    plt.close(fig)

    # ---- Hình 3-4: Phân hệ AI cá nhân hóa & cảnh báo ----
    fig, ax = _uc_canvas(11.2, 7.8, (0, 17.2), (0, 10.6), (4.8, 0.4, 7.6, 9.8), "Phân hệ AI: cá nhân hóa & cảnh báo")
    ys4 = [8.0, 4.9, 1.8]
    lbls4 = [
        "UC14. Xem gợi ý lộ trình\nhọc tập cá nhân hóa",
        "UC15. Nhận cảnh báo nguy cơ\nhọc tập kém",
        "UC16. Giám sát & cập nhật\nmô hình AI",
    ]
    for cy, lbl in zip(ys4, lbls4):
        _draw_usecase(ax, 8.6, cy, 3.2, 0.85, lbl, fs=13.0)
    _draw_stickman(ax, 3.0, 8.0, "Người dùng\n(Sinh viên)", side="left", fs=13.0)
    _draw_stickman(ax, 3.0, 4.9, "Giảng viên", side="left", fs=13.0)
    _draw_stickman(ax, 3.0, 1.8, "Trợ giảng", side="left", fs=13.0)
    _draw_stickman(ax, 14.1, 6.2, "Mô-đun AI", side="right", fs=13.0)
    _draw_stickman(ax, 14.1, 1.8, "Quản trị viên", side="right", fs=13.0)
    ax.plot([3.4, 5.4], [8.0, ys4[0]], color="#0F172A", lw=1.5)
    ax.plot([3.4, 5.4], [4.9, ys4[1]], color="#0F172A", lw=1.5)
    ax.plot([3.4, 5.4], [1.8, ys4[1]], color="#0F172A", lw=1.5)
    for i in (0, 1, 2):
        ax.plot([13.7, 11.8], [6.2, ys4[i]], color="#0F172A", lw=1.5)
    ax.plot([13.7, 11.8], [1.8, ys4[2]], color="#0F172A", lw=1.5)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "weekly_tuan3_4.png", dpi=220)
    plt.close(fig)

    # ---- Hình 3-5: Mở & quản lý khóa học ----
    fig, ax = _uc_canvas(11.0, 10.0, (0, 16.8), (0, 14.0), (4.6, 0.4, 7.6, 13.2), "Phân hệ Mở & quản lý khóa học")
    ys5 = [11.6, 9.6, 7.6, 5.6, 3.6, 1.6]
    lbls5 = [
        "UC17. Đăng ký mở khóa học",
        "UC18. Duyệt yêu cầu mở khóa",
        "UC19. Quản lý thông tin khóa",
        "UC20. Quản lý chương,\nbài giảng & tài liệu",
        "UC21. Quản lý bài tập /\ntrắc nghiệm",
        "UC22. Theo dõi tiến độ\nsinh viên trong khóa",
    ]
    for cy, lbl in zip(ys5, lbls5):
        _draw_usecase(ax, 8.4, cy, 3.25, 0.78, lbl, fs=13.0)
    _draw_stickman(ax, 2.8, 11.6, "Người dùng", side="left", fs=13.0)
    _draw_stickman(ax, 2.8, 5.4, "Giảng viên", side="left", fs=13.0)
    _draw_stickman(ax, 2.8, 1.6, "Trợ giảng", side="left", fs=13.0)
    _draw_stickman(ax, 13.8, 9.6, "Quản trị viên", side="right", fs=13.0)
    ax.plot([3.2, 5.15], [11.6, ys5[0]], color="#0F172A", lw=1.5)
    for i in (2, 3, 4, 5):
        ax.plot([3.2, 5.15], [5.4, ys5[i]], color="#0F172A", lw=1.5)
    ax.plot([3.2, 5.15], [1.6, ys5[5]], color="#0F172A", lw=1.5)
    ax.plot([13.4, 11.65], [9.6, ys5[1]], color="#0F172A", lw=1.5)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "weekly_tuan3_5.png", dpi=220)
    plt.close(fig)

    # ---- Hình 3-6: Tuyển & quản lý trợ giảng ----
    fig, ax = _uc_canvas(11.0, 10.2, (0, 16.8), (0, 14.2), (4.6, 0.4, 7.6, 13.4), "Phân hệ Tuyển & quản lý trợ giảng")
    ys6 = [11.8, 9.8, 7.4, 5.4, 3.4, 1.4]
    lbls6 = [
        "UC23. Đăng tin tuyển trợ giảng",
        "UC24. Ứng tuyển làm trợ giảng",
        "UC25. Theo dõi trạng thái\nđơn ứng tuyển",
        "UC26. Xét duyệt đơn ứng tuyển\ntrợ giảng",
        "UC27. Quản lý trợ giảng\n& phân quyền",
        "UC28. Giải đáp thắc mắc\n& chấm bài tập",
    ]
    for cy, lbl in zip(ys6, lbls6):
        _draw_usecase(ax, 8.4, cy, 3.25, 0.76, lbl, fs=13.0)
    _draw_stickman(ax, 2.8, 8.6, "Người dùng", side="left", fs=13.0)
    _draw_stickman(ax, 2.8, 1.4, "Trợ giảng", side="left", fs=13.0)
    _draw_stickman(ax, 13.9, 6.2, "Giảng viên", side="right", fs=13.0)
    ax.plot([3.2, 5.15], [8.6, ys6[1]], color="#0F172A", lw=1.5)
    ax.plot([3.2, 5.15], [8.6, ys6[2]], color="#0F172A", lw=1.5)
    ax.plot([3.2, 5.15], [1.4, ys6[5]], color="#0F172A", lw=1.5)
    for i in (0, 3, 4, 5):
        ax.plot([13.5, 11.65], [6.2, ys6[i]], color="#0F172A", lw=1.5)
    ax.annotate("", xy=(8.4, ys6[1] - 0.76), xytext=(8.4, ys6[2] + 0.76),
                arrowprops=dict(arrowstyle="->,head_width=0.25", linestyle="--", color="#0F172A", lw=1.5))
    ax.text(8.65, (ys6[1] + ys6[2]) / 2, "«extend»", ha="left", va="center", fontsize=13.0, style="italic", color="#0F172A")
    fig.tight_layout()
    fig.savefig(FIG_DIR / "weekly_tuan3_6.png", dpi=220)
    plt.close(fig)

    # ---- Hình 3-7: Quản trị & thống kê ----
    fig, ax = _uc_canvas(10.8, 6.2, (0, 16.4), (0, 8.4), (4.6, 0.4, 7.2, 7.6), "Phân hệ Quản trị & thống kê")
    ys7 = [5.4, 2.2]
    lbls7 = ["UC29. Quản lý danh mục &\nthông báo", "UC30. Xem thống kê, báo cáo"]
    for cy, lbl in zip(ys7, lbls7):
        _draw_usecase(ax, 8.2, cy, 3.1, 0.85, lbl, fs=13.0)
    _draw_stickman(ax, 2.8, 3.8, "Quản trị viên", side="left", fs=13.0)
    _draw_stickman(ax, 13.7, 2.2, "Giảng viên", side="right", fs=13.0)
    ax.plot([3.2, 5.1], [3.8, ys7[0]], color="#0F172A", lw=1.5)
    ax.plot([3.2, 5.1], [3.8, ys7[1]], color="#0F172A", lw=1.5)
    ax.plot([13.3, 11.3], [2.2, ys7[1]], color="#0F172A", lw=1.5)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "weekly_tuan3_7.png", dpi=220)
    plt.close(fig)


def draw_weekly_mvcs_arch():
    """Vẽ lại Hình 3-8 (weekly_tuan4_1.png) cỡ chữ 13+, chữ đọc dữ liệu / gọi hàm tách khỏi đường kẻ."""
    fig, ax = _new_canvas(11.6, 11.2, (0, 16.6), (0, 15.6), "")
    pairs = []

    # Trình duyệt người dùng (y = 13.3 .. 15.2)
    pairs.append(_box(
        ax, 1.5, 13.3, 13.6, 1.9,
        "Trình duyệt người dùng\nSinh viên · Giảng viên · Trợ giảng · Quản trị viên\nHTML5, CSS3, JavaScript thuần, Chart.js",
        "#EFF6FF", "#1E293B", fs=13.0, bold=True,
    ))

    # Khung lớn Ứng dụng web EduConnect (y = 3.2 .. 12.1)
    outer = FancyBboxPatch(
        (0.4, 3.2), 15.8, 8.9,
        boxstyle="round,pad=0.05,rounding_size=0.20",
        facecolor="#F8FAFC", edgecolor="#0F172A", linewidth=2.0, zorder=1,
    )
    ax.add_patch(outer)
    ax.text(0.8, 11.6, "Ứng dụng web EduConnect — Python Flask (mô hình MVC, Blueprint)",
            ha="left", va="center", fontsize=14.0, fontweight="bold", color="#0F172A", zorder=3)

    # Cột trái trong Flask (x = 0.9 .. 7.3)
    pairs.append(_box(ax, 0.9, 9.2, 6.4, 1.9, "Routes (Blueprint)\nauth, khoa_hoc, hoc_tap, trac_nghiem,\ntro_giang, goi_y, canh_bao, admin", "#FFFFFF", "#334155", fs=13.0))
    pairs.append(_box(ax, 0.9, 6.9, 6.4, 1.7, "Decorators phân quyền\nlogin_required, admin_required,\ncourse_role_required", "#FFFFFF", "#334155", fs=13.0))
    pairs.append(_box(ax, 0.9, 4.8, 6.4, 1.5, "Services\n(nghiệp vụ, giao dịch)", "#FFFFFF", "#334155", fs=13.0))
    pairs.append(_box(ax, 0.9, 3.45, 6.4, 1.0, "Models (DB truy vấn tham số hóa)", "#FFFFFF", "#334155", fs=13.0))

    # Cột phải trong Flask (x = 8.9 .. 15.7)
    pairs.append(_box(ax, 8.9, 9.2, 6.8, 1.9, "Templates (Jinja2)\nkết xuất giao diện HTML", "#FFFFFF", "#334155", fs=13.0))
    pairs.append(_box(ax, 8.9, 6.9, 6.8, 1.7, "Scheduler (APScheduler)\nchạy dự đoán nguy cơ hằng ngày", "#FFFFFF", "#334155", fs=13.0))
    pairs.append(_box(
        ax, 8.9, 3.45, 6.8, 2.85,
        "Mô-đun AI (package ai/ & services/)\nfeatures.py · recommend.py · risk.py\ntrain.py · Gemini / Claude · Rule Engine",
        "#FFFFFF", "#334155", fs=13.0, bold=True,
    ))

    # Hàng đáy (y = 0.3 .. 2.0)
    pairs.append(_box(ax, 0.9, 0.3, 6.4, 1.7, "CSDL Hệ thống (SQL Server — 36 bảng)\ntài khoản, khóa học, vai trò, học tập, AI...", "#EFF6FF", "#1E293B", fs=13.0))
    pairs.append(_box(ax, 8.9, 0.3, 6.8, 1.7, "Thư mục static/ và uploads/\n(CSS, JS, ảnh; video, tài liệu tải lên)", "#EFF6FF", "#1E293B", fs=13.0))

    # Mũi tên hai chiều Trình duyệt <-> Flask (nhãn đặt BÊN PHẢI mũi tên)
    ax.annotate("", xy=(8.3, 12.1), xytext=(8.3, 13.3),
                arrowprops=dict(arrowstyle="<->,head_width=0.28", color="#0F172A", lw=1.8), zorder=4)
    ax.text(8.55, 12.7, "HTTP/HTTPS (HTML, JSON)", ha="left", va="center", fontsize=13.0, style="italic", color="#0F172A")

    # Mũi tên nội bộ cột trái & ngang
    _arrow(ax, 7.3, 10.15, 8.9, 10.15, color="#0F172A")
    _arrow(ax, 4.1, 9.2, 4.1, 8.6, color="#0F172A")
    _arrow(ax, 4.1, 6.9, 4.1, 6.3, color="#0F172A")
    _arrow(ax, 4.1, 4.8, 4.1, 4.45, color="#0F172A")

    # Scheduler -> Services (đi đường gấp khúc, không cắt chữ)
    _poly_arrow(ax, [(8.9, 7.75), (8.1, 7.75), (8.1, 5.85), (7.3, 5.85)], color="#0F172A")

    # Services <-> Mô-đun AI ('gọi hàm' đặt phía DƯỚI mũi tên)
    ax.annotate("", xy=(8.9, 5.2), xytext=(7.3, 5.2),
                arrowprops=dict(arrowstyle="<->,head_width=0.25", color="#0F172A", lw=1.8), zorder=4)
    ax.text(8.1, 4.78, "gọi hàm", ha="center", va="top", fontsize=13.0, style="italic", color="#0F172A")

    # Models <-> CSDL (nhãn đặt BÊN TRÁI mũi tên)
    ax.annotate("", xy=(3.8, 2.0), xytext=(3.8, 3.45),
                arrowprops=dict(arrowstyle="<->,head_width=0.28", color="#0F172A", lw=1.8), zorder=4)
    ax.text(3.55, 2.72, "truy vấn tham số hóa", ha="right", va="center", fontsize=13.0, style="italic", color="#0F172A")

    # Đường nét đứt Mô-đun AI -> CSDL: nhãn 'đọc dữ liệu huấn luyện' đặt hoàn toàn PHÍA TRÊN nét đứt!
    ax.plot([10.8, 10.8, 5.6], [3.45, 2.48, 2.48], linestyle="--", color="#0F172A", lw=1.6, zorder=2)
    ax.annotate("", xy=(5.6, 2.0), xytext=(5.6, 2.48),
                arrowprops=dict(arrowstyle="-|>,head_width=0.26", linestyle="--", color="#0F172A", lw=1.6), zorder=2)
    ax.text(8.2, 2.76, "đọc dữ liệu huấn luyện", ha="center", va="bottom", fontsize=13.0, style="italic", color="#0F172A")

    # Flask <-> static/uploads ('ghi/đọc tệp' đặt BÊN PHẢI mũi tên)
    ax.annotate("", xy=(14.1, 2.0), xytext=(14.1, 3.2),
                arrowprops=dict(arrowstyle="<->,head_width=0.28", color="#0F172A", lw=1.8), zorder=4)
    ax.text(14.35, 2.6, "ghi/đọc tệp", ha="left", va="center", fontsize=13.0, style="italic", color="#0F172A")

    fig.tight_layout()
    _check_box_fit(fig, pairs, "weekly_tuan4_1")
    fig.savefig(FIG_DIR / "weekly_tuan4_1.png", dpi=220)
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


def draw_risk_components_chart():
    """Vẽ lại Hình 2-3 (weekly_ai_3.png) khớp hoàn toàn với Bảng 4-4 (B=4.0, D=27.0, E=71.5, C=100.0)."""
    fig, ax = plt.subplots(figsize=(9.2, 4.8), dpi=220)
    labels = [
        "C (Khẩn cấp, nghỉ 16 ngày)",
        "E (Nguy cơ cao, nghỉ 9 ngày)",
        "D (Chậm nhẹ, nghỉ 4 ngày)",
        "B (Ổn định, nghỉ 1 ngày)",
    ]
    f1 = [45.0, 24.5, 7.0, 0.0]
    f2 = [35.0, 31.0, 12.0, 0.0]
    f3 = [20.0, 16.0, 8.0, 4.0]
    totals = [a + b + c for a, b, c in zip(f1, f2, f3)]
    y = range(len(labels))
    ax.barh(y, f1, color="#1E4E79", height=0.56, label="f1: Thiếu hụt tiến độ")
    ax.barh(y, f2, left=f1, color="#E59800", height=0.56, label="f2: Khóa chưa bắt đầu / tồn")
    left3 = [a + b for a, b in zip(f1, f2)]
    ax.barh(y, f3, left=left3, color="#C0392B", height=0.56, label="f3: Ngày không hoạt động")
    for yi, tot in zip(y, totals):
        ax.text(tot + 1.8, yi, f"R = {tot:.1f}", va="center", ha="left", fontsize=12.5, fontweight="bold", color="#0F172A")
    ax.set_yticks(list(y))
    ax.set_yticklabels(labels, fontsize=12.5)
    ax.set_xlim(0, 122)
    ax.set_xlabel("Điểm đóng góp thành phần (f1 + f2 + f3 = R)", fontsize=12.5)
    ax.set_title("Mức đóng góp chi tiết ba thành phần f1, f2, f3 vào tổng điểm rủi ro R", fontsize=13.5, fontweight="bold", pad=10)
    ax.legend(loc="upper right", fontsize=11.5)
    ax.grid(axis="x", linestyle="--", alpha=0.35)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "weekly_ai_3.png", dpi=220)
    plt.close(fig)


def generate_all():
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    extracted = extract_weekly_figures()
    draw_risk_components_chart()
    draw_topo_roadmap()
    draw_monitoring_state()
    draw_weekly_ai_pipeline()
    draw_hybrid_ai()
    draw_4tier_arch()
    draw_sqlserver_erd()
    draw_seq_study_gate()
    draw_seq_cancel_review()
    draw_mobile_apk()
    draw_sql_and_test_charts()
    draw_weekly_use_cases()
    draw_weekly_mvcs_arch()
    from generate_week4_uml import generate_week4_all
    generate_week4_all()
    all_pngs = sorted(FIG_DIR.glob("*"))
    print(f"GENERATED_AND_EXTRACTED: {len(all_pngs)} figures in {FIG_DIR}")
    return all_pngs, extracted


if __name__ == "__main__":
    generate_all()
