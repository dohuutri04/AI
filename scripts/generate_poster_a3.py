# -*- coding: utf-8 -*-
"""Tạo Poster A3 (29,7 x 42,0 cm, 300 DPI) Bảo vệ Đồ án Tốt nghiệp EduConnect (PNG + PDF)."""
from pathlib import Path
from PIL import Image
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle

ROOT = Path(__file__).resolve().parent.parent
FIG_DIR = ROOT / "docs" / "datn_figures"
OUT_PNG = ROOT / "Poster_DATN_EduConnect_DoHuuTri_22050010.png"
OUT_PDF = ROOT / "Poster_DATN_EduConnect_DoHuuTri_22050010.pdf"

# Exact A3 portrait: 29.7 cm x 42.0 cm
W_IN = 29.7 / 2.54  # 11.6929 in
H_IN = 42.0 / 2.54  # 16.5354 in

plt.rcParams["font.family"] = ["Segoe UI", "Arial", "DejaVu Sans"]


def _card(ax, x, y, w, h, title, accent="#1E3A8A", bg="#FFFFFF"):
    sh = FancyBboxPatch(
        (x + 0.12, y - 0.12), w, h,
        boxstyle="round,pad=0.0,rounding_size=0.32",
        facecolor="#CBD5E1", edgecolor="none", alpha=0.45, zorder=1,
    )
    ax.add_patch(sh)
    box = FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.0,rounding_size=0.32",
        facecolor=bg, edgecolor="#CBD5E1", lw=1.2, zorder=2,
    )
    ax.add_patch(box)
    hdr = FancyBboxPatch(
        (x, y + h - 0.85), w, 0.85,
        boxstyle="round,pad=0.0,rounding_size=0.32",
        facecolor=accent, edgecolor="none", zorder=3,
    )
    ax.add_patch(hdr)
    # Square off bottom corners of header strip
    ax.add_patch(Rectangle((x, y + h - 0.85), w, 0.30, facecolor=accent, edgecolor="none", zorder=3))
    ax.text(
        x + 0.35, y + h - 0.42, title,
        ha="left", va="center", fontsize=13.5, fontweight="bold", color="#FFFFFF", zorder=4,
    )


def _embed_img(fig, ax, img_path: Path, x, y, w, h):
    im = Image.open(img_path).convert("RGB")
    iw, ih = im.size
    box_ratio = w / h
    img_ratio = iw / ih
    if img_ratio > box_ratio:
        dw = w
        dh = w / img_ratio
    else:
        dh = h
        dw = h * img_ratio
    dx = x + (w - dw) / 2
    dy = y + (h - dh) / 2
    ax.imshow(im, extent=(dx, dx + dw, dy, dy + dh), aspect="auto", zorder=4)


def build_poster():
    # Coordinate space: 0..29.7 (x in cm), 0..42.0 (y in cm)
    fig = plt.figure(figsize=(W_IN, H_IN), dpi=300)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 29.7)
    ax.set_ylim(0, 42.0)
    ax.axis("off")
    fig.patch.set_facecolor("#F1F5F9")
    ax.add_patch(Rectangle((0, 0), 29.7, 42.0, facecolor="#F1F5F9", edgecolor="none", zorder=0))

    # =========================================================================
    # HEADER BANNER (y = 35.4 .. 41.3)
    # =========================================================================
    banner = FancyBboxPatch(
        (0.7, 35.4), 28.3, 5.9,
        boxstyle="round,pad=0.0,rounding_size=0.4",
        facecolor="#0F172A", edgecolor="none", zorder=2,
    )
    ax.add_patch(banner)
    ax.add_patch(Rectangle((0.7, 35.4), 28.3, 0.18, facecolor="#2563EB", edgecolor="none", zorder=3))

    ax.text(
        14.85, 40.65,
        "TRƯỜNG ĐẠI HỌC BÌNH DƯƠNG  ·  VIỆN TRÍ TUỆ NHÂN TẠO VÀ CHUYỂN ĐỔI SỐ\nKHOA CÔNG NGHỆ THÔNG TIN, ROBOT VÀ TRÍ TUỆ NHÂN TẠO",
        ha="center", va="center", fontsize=11.5, fontweight="bold", color="#93C5FD", linespacing=1.35, zorder=4,
    )
    ax.text(
        14.85, 38.65,
        "HỆ THỐNG QUẢN LÝ HỌC TẬP TRỰC TUYẾN SỬ DỤNG AI ĐỂ CÁ NHÂN HÓA\nVÀ THEO DÕI TIẾN ĐỘ HỌC TẬP CHO SINH VIÊN (EDUCONNECT)",
        ha="center", va="center", fontsize=18.5, fontweight="bold", color="#FFFFFF", linespacing=1.28, zorder=4,
    )
    ax.text(
        14.85, 36.45,
        "SVTH: Đỗ Hữu Trí  |  MSSV: 22050010  |  Lớp: 25TH02     •     GVHD: ThS. Nguyễn Hồ Hải     •     TP.HCM, 12/2026",
        ha="center", va="center", fontsize=11.5, fontweight="bold", color="#E2E8F0", zorder=4,
    )

    # =========================================================================
    # ROW 1 (y = 26.8 .. 34.7): LÝ DO & MỤC TIÊU (left) | KIẾN TRÚC 4 TẦNG (right)
    # =========================================================================
    _card(ax, 0.7, 26.8, 13.7, 7.9, "1. LÝ DO THỰC HIỆN & MỤC TIÊU CHÍNH", accent="#1E3A8A")
    txt_r1 = (
        "• Thực trạng LMS truyền thống: Nội dung rời rạc, thiếu kiểm soát\n"
        "  tiên quyết; thiếu giám sát chủ động dẫn đến tỷ lệ bỏ dở cao.\n\n"
        "• Mục tiêu & Giải pháp EduConnect:\n"
        "  – LMS đa vai trò (Web Flask 129 routes + SQL Server 36 bảng).\n"
        "  – Sắp xếp Topo (Kahn) + Priority_Score gợi ý lộ trình tiên quyết.\n"
        "  – Study Gate, nhắc học 3 lần (3/5/7 ngày), Học bù & Đơn xem xét.\n"
        "  – AI Hybrid: Cache TTL 300s → Gemini/Claude → Rule Fallback.\n"
        "  – Đóng gói Mobile App Android APK (React Native Expo SDK 58)."
    )
    ax.text(1.05, 33.55, txt_r1, ha="left", va="top", fontsize=10.8, color="#0F172A", linespacing=1.42, zorder=4)

    _card(ax, 15.0, 26.8, 14.0, 7.9, "2. KIẾN TRÚC HỆ THỐNG 4 TẦNG & CSDL", accent="#0F766E")
    _embed_img(fig, ax, FIG_DIR / "fig_system_arch_4tier.png", 15.2, 27.0, 13.6, 6.75)

    # =========================================================================
    # ROW 2 (y = 17.6 .. 26.2): TOPO DAG (left) | GIÁM SÁT & AI HYBRID (right)
    # =========================================================================
    _card(ax, 0.7, 17.6, 13.7, 8.6, "3. THUẬT TOÁN SẮP XẾP TOPO (KAHN) & LỘ TRÌNH", accent="#2563EB")
    _embed_img(fig, ax, FIG_DIR / "fig_algo_topo_roadmap.png", 0.9, 17.8, 13.3, 7.45)

    _card(ax, 15.0, 17.6, 14.0, 8.6, "4. MÁY TRẠNG THÁI GIÁM SÁT 3 LẦN & HỌC BÙ", accent="#B45309")
    _embed_img(fig, ax, FIG_DIR / "fig_ai_monitoring_state.png", 15.2, 17.8, 13.6, 7.45)

    # =========================================================================
    # ROW 3 (y = 8.4 .. 17.0): KẾT QUẢ THỰC NGHIỆM (left) | GIAO DIỆN WEB & APK (right)
    # =========================================================================
    _card(ax, 0.7, 8.4, 13.7, 8.6, "5. KẾT QUẢ THỰC NGHIỆM & KIỂM THỬ", accent="#1E3A8A")
    _embed_img(fig, ax, FIG_DIR / "fig_sqlserver_stats_chart.png", 0.9, 11.4, 13.3, 4.6)

    # KPI badges inside card 5 bottom
    kpis = [
        ("14 Khóa · 70 Bài", "137 Tài liệu · 208 Quiz", "#EFF6FF", "#1D4ED8"),
        ("10 / 10 PASS", "Integration Tests (0 lỗi TS)", "#F0FDF4", "#15803D"),
        ("Android APK", "EAS Build f07df3d1", "#FEF3C7", "#B45309"),
    ]
    for idx, (k_top, k_bot, k_bg, k_col) in enumerate(kpis):
        kx = 1.05 + idx * 4.42
        kb = FancyBboxPatch((kx, 8.75), 4.15, 2.2, boxstyle="round,pad=0.0,rounding_size=0.22",
                            facecolor=k_bg, edgecolor=k_col, lw=1.2, zorder=3)
        ax.add_patch(kb)
        ax.text(kx + 2.075, 10.25, k_top, ha="center", va="center", fontsize=12.5, fontweight="bold", color=k_col, zorder=4)
        ax.text(kx + 2.075, 9.35, k_bot, ha="center", va="center", fontsize=9.8, color="#334155", zorder=4)

    _card(ax, 15.0, 8.4, 14.0, 8.6, "6. MINH HỌA SẢN PHẨM WEB & ANDROID APK", accent="#0F766E")
    _embed_img(fig, ax, FIG_DIR / "fig_4_17_dag_roadmap.jpg", 15.25, 8.75, 8.2, 7.15)
    _embed_img(fig, ax, FIG_DIR / "fig_4_22_android_dashboard.jpg", 23.75, 8.75, 5.0, 7.15)

    # =========================================================================
    # ROW 4 (y = 1.5 .. 7.8): KẾT LUẬN & HƯỚNG PHÁT TRIỂN
    # =========================================================================
    _card(ax, 0.7, 1.5, 28.3, 6.3, "7. KẾT LUẬN, HẠN CHẾ & HƯỚNG PHÁT TRIỂN", accent="#0F172A")
    txt_col1 = (
        "ĐÓNG GÓP CHÍNH:\n"
        "• Hoàn thiện LMS đa nền tảng (Web Flask 129 routes,\n"
        "  SQL Server 36 bảng, Android APK Build f07df3d1).\n"
        "• Kết hợp thuật toán đồ thị Kahn + Risk Score với quy\n"
        "  trình sư phạm (Study Gate, Học bù, Đơn xem xét).\n"
        "• AI Hybrid (Cache 300s → LLM → Rule Fallback) ổn định."
    )
    txt_col2 = (
        "HẠN CHẾ & HƯỚNG PHÁT TRIỂN:\n"
        "• Thu thập dữ liệu học kỳ thực tế để huấn luyện mô hình ML\n"
        "  (XGBoost / Logistic Regression) tự động hóa trọng số.\n"
        "• Nâng cấp bảo mật Production: HTTPS, CSRF, Rate Limit,\n"
        "  Refresh Token; chuyển SQLAlchemy ORM & phát hành iOS."
    )
    ax.text(1.05, 6.6, txt_col1, ha="left", va="top", fontsize=10.6, color="#0F172A", linespacing=1.42, zorder=4)
    ax.text(15.2, 6.6, txt_col2, ha="left", va="top", fontsize=10.6, color="#0F172A", linespacing=1.42, zorder=4)

    # Footer bar
    ax.text(
        14.85, 0.75,
        "Đồ án Tốt nghiệp Ngành Công nghệ Thông tin  ·  EduConnect (Web & Mobile Android APK)  ·  Khổ Poster A3 (29,7 × 42,0 cm)",
        ha="center", va="center", fontsize=10.5, fontweight="bold", color="#475569", zorder=4,
    )

    fig.savefig(OUT_PNG, dpi=300)
    fig.savefig(OUT_PDF, dpi=300)
    plt.close(fig)
    im_chk = Image.open(OUT_PNG)
    print(f"Generated Poster: {OUT_PNG} ({im_chk.size[0]}x{im_chk.size[1]} px) and {OUT_PDF}")


if __name__ == "__main__":
    build_poster()
