# -*- coding: utf-8 -*-
"""Tạo Poster A3 (29,7 x 42,0 cm, 300 DPI) theo phong cách trực quan, nhiều hình ảnh, ít chữ."""
from pathlib import Path
from PIL import Image, ImageDraw
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch, Polygon, Rectangle

ROOT = Path(__file__).resolve().parent.parent
FIG_DIR = ROOT / "docs" / "datn_figures"
HERO_IMG = Path(r"C:\Users\huutr\.gemini\antigravity\brain\27e189f9-b9fc-49a5-9784-87c451b4b52e\educonnect_hero_bg_1797838227618.jpg")
OUT_PNG = ROOT / "Poster_DATN_EduConnect_DoHuuTri_22050010.png"
OUT_PDF = ROOT / "Poster_DATN_EduConnect_DoHuuTri_22050010.pdf"

W_IN = 29.7 / 2.54
H_IN = 42.0 / 2.54

plt.rcParams["font.family"] = ["Segoe UI", "Arial", "DejaVu Sans"]


def _pill_banner(ax, cx, cy, w, h, text, bg="#0369A1", fs=14.5):
    sh = FancyBboxPatch(
        (cx - w / 2 + 0.08, cy - h / 2 - 0.08), w, h,
        boxstyle=f"round,pad=0.0,rounding_size={h/2}",
        facecolor="#93C5FD", edgecolor="none", alpha=0.55, zorder=4,
    )
    ax.add_patch(sh)
    pill = FancyBboxPatch(
        (cx - w / 2, cy - h / 2), w, h,
        boxstyle=f"round,pad=0.0,rounding_size={h/2}",
        facecolor=bg, edgecolor="#FFFFFF", lw=1.8, zorder=5,
    )
    ax.add_patch(pill)
    ax.text(cx, cy, text, ha="center", va="center", fontsize=fs, fontweight="bold", color="#FFFFFF", zorder=6)


def _draw_icon(ax, cx, cy, kind, color="#2563EB"):
    """Vẽ icon vector sắc nét bên trong badge tròn/vuông."""
    badge = FancyBboxPatch(
        (cx - 0.72, cy - 0.72), 1.44, 1.44,
        boxstyle="round,pad=0.0,rounding_size=0.32",
        facecolor="#EFF6FF", edgecolor="#BFDBFE", lw=1.2, zorder=5,
    )
    ax.add_patch(badge)
    if kind == "dag":
        pts = [(cx - 0.35, cy + 0.25), (cx + 0.35, cy + 0.25), (cx, cy - 0.30)]
        ax.plot([pts[0][0], pts[2][0]], [pts[0][1], pts[2][1]], color=color, lw=2.0, zorder=6)
        ax.plot([pts[1][0], pts[2][0]], [pts[1][1], pts[2][1]], color=color, lw=2.0, zorder=6)
        for px, py in pts:
            ax.add_patch(Circle((px, py), 0.16, facecolor=color, edgecolor="#FFFFFF", lw=1.2, zorder=7))
    elif kind == "lock":
        ax.add_patch(FancyBboxPatch((cx - 0.34, cy - 0.38), 0.68, 0.50, boxstyle="round,pad=0.0,rounding_size=0.10",
                                    facecolor=color, edgecolor="none", zorder=6))
        theta = np.linspace(0, np.pi, 30)
        ax.plot(cx + 0.22 * np.cos(theta), cy + 0.12 + 0.24 * np.sin(theta), color=color, lw=2.6, zorder=6)
        ax.add_patch(Circle((cx, cy - 0.13), 0.08, facecolor="#FFFFFF", zorder=7))
    elif kind == "bell":
        pts = [(cx - 0.35, cy - 0.22), (cx + 0.35, cy - 0.22), (cx + 0.24, cy + 0.22), (cx - 0.24, cy + 0.22)]
        ax.add_patch(Polygon(pts, closed=True, facecolor="#D97706", edgecolor="none", zorder=6))
        ax.add_patch(Circle((cx, cy + 0.26), 0.16, facecolor="#D97706", zorder=6))
        ax.add_patch(Circle((cx, cy - 0.32), 0.10, facecolor="#B45309", zorder=6))
    elif kind == "doc":
        ax.add_patch(FancyBboxPatch((cx - 0.32, cy - 0.40), 0.64, 0.80, boxstyle="round,pad=0.0,rounding_size=0.08",
                                    facecolor="#0F766E", edgecolor="none", zorder=6))
        for dy in (0.16, -0.02, -0.20):
            ax.plot([cx - 0.18, cx + 0.18], [cy + dy, cy + dy], color="#FFFFFF", lw=2.0, zorder=7)
    elif kind == "ai":
        ax.add_patch(FancyBboxPatch((cx - 0.36, cy - 0.36), 0.72, 0.72, boxstyle="round,pad=0.0,rounding_size=0.14",
                                    facecolor="#1D4ED8", edgecolor="none", zorder=6))
        ax.text(cx, cy, "AI", ha="center", va="center", fontsize=11.5, fontweight="bold", color="#FFFFFF", zorder=7)
    elif kind == "trophy":
        pts = [(cx - 0.32, cy + 0.32), (cx + 0.32, cy + 0.32), (cx + 0.18, cy - 0.08), (cx - 0.18, cy - 0.08)]
        ax.add_patch(Polygon(pts, closed=True, facecolor="#F59E0B", edgecolor="none", zorder=6))
        ax.plot([cx, cx], [cy - 0.08, cy - 0.32], color="#B45309", lw=3.0, zorder=6)
        ax.plot([cx - 0.22, cx + 0.22], [cy - 0.34, cy - 0.34], color="#B45309", lw=3.0, zorder=6)
    elif kind == "devices":
        ax.add_patch(FancyBboxPatch((cx - 0.42, cy - 0.15), 0.62, 0.46, boxstyle="round,pad=0.0,rounding_size=0.06",
                                    facecolor="#0284C7", edgecolor="none", zorder=6))
        ax.add_patch(FancyBboxPatch((cx + 0.05, cy - 0.38), 0.32, 0.56, boxstyle="round,pad=0.0,rounding_size=0.06",
                                    facecolor="#0F172A", edgecolor="#FFFFFF", lw=1.2, zorder=7))
    elif kind == "shield":
        pts = [(cx, cy + 0.42), (cx + 0.35, cy + 0.24), (cx + 0.28, cy - 0.20), (cx, cy - 0.42), (cx - 0.28, cy - 0.20), (cx - 0.35, cy + 0.24)]
        ax.add_patch(Polygon(pts, closed=True, facecolor="#0284C7", edgecolor="none", zorder=6))
        ax.plot([cx - 0.12, cx - 0.02, cx + 0.16], [cy - 0.02, cy - 0.12, cy + 0.12], color="#FFFFFF", lw=2.4, zorder=7)
    elif kind == "chart":
        for i, bh in enumerate((0.28, 0.48, 0.68)):
            ax.add_patch(Rectangle((cx - 0.34 + i * 0.24, cy - 0.36), 0.18, bh, facecolor="#2563EB", zorder=6))
    elif kind == "rocket":
        pts = [(cx, cy + 0.44), (cx + 0.24, cy - 0.08), (cx, cy - 0.32), (cx - 0.24, cy - 0.08)]
        ax.add_patch(Polygon(pts, closed=True, facecolor="#2563EB", edgecolor="none", zorder=6))
        ax.add_patch(Circle((cx, cy + 0.06), 0.09, facecolor="#FFFFFF", zorder=7))
    elif kind == "heart":
        ax.add_patch(Circle((cx - 0.14, cy + 0.10), 0.18, facecolor="#0F766E", zorder=6))
        ax.add_patch(Circle((cx + 0.14, cy + 0.10), 0.18, facecolor="#0F766E", zorder=6))
        ax.add_patch(Polygon([(cx - 0.31, cy + 0.02), (cx + 0.31, cy + 0.02), (cx, cy - 0.34)], closed=True, facecolor="#0F766E", zorder=6))


def _feature_card(ax, x, y, w, h, icon_kind, label):
    sh = FancyBboxPatch((x + 0.08, y - 0.08), w, h, boxstyle="round,pad=0.0,rounding_size=0.35",
                        facecolor="#CBD5E1", edgecolor="none", alpha=0.38, zorder=3)
    ax.add_patch(sh)
    box = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.0,rounding_size=0.35",
                         facecolor="#FFFFFF", edgecolor="#E2E8F0", lw=1.2, zorder=4)
    ax.add_patch(box)
    _draw_icon(ax, x + 1.05, y + h / 2, icon_kind)
    ax.text(x + 2.02, y + h / 2, label, ha="left", va="center", fontsize=11.0, fontweight="bold",
            color="#0F172A", linespacing=1.25, zorder=6)


def _embed_device_mockup(ax, img_path: Path, x, y, w, is_phone=False, crop_top_frac=1.0):
    im = Image.open(img_path).convert("RGB")
    if crop_top_frac < 1.0:
        im = im.crop((0, 0, im.width, int(im.height * crop_top_frac)))
    iw, ih = im.size
    pad = 0.18 if is_phone else 0.24
    sw = w - 2 * pad
    sh_in = sw * (ih / iw)
    h = sh_in + 2 * pad

    # Outer shadow
    sh = FancyBboxPatch((x + 0.16, y - 0.16), w, h, boxstyle="round,pad=0.0,rounding_size=0.40",
                        facecolor="#0F172A", edgecolor="none", alpha=0.25, zorder=4)
    ax.add_patch(sh)
    # Device bezel sized exactly to the image aspect ratio (0 white bars!)
    bezel = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.0,rounding_size=0.40",
                           facecolor="#0F172A", edgecolor="#334155", lw=1.8, zorder=5)
    ax.add_patch(bezel)
    sx, sy = x + pad, y + pad
    ax.imshow(im, extent=(sx, sx + sw, sy, sy + sh_in), aspect="auto", zorder=7)

    if not is_phone:
        # Laptop/monitor stand base
        ax.add_patch(Polygon([
            (x + w * 0.42, y), (x + w * 0.58, y),
            (x + w * 0.64, y - 0.55), (x + w * 0.36, y - 0.55),
        ], closed=True, facecolor="#94A3B8", edgecolor="#64748B", lw=1.0, zorder=4))
        ax.add_patch(FancyBboxPatch((x + w * 0.28, y - 0.70), w * 0.44, 0.18,
                                    boxstyle="round,pad=0.0,rounding_size=0.08",
                                    facecolor="#CBD5E1", edgecolor="#94A3B8", lw=1.0, zorder=5))


def build_poster():
    fig = plt.figure(figsize=(W_IN, H_IN), dpi=300)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 29.7)
    ax.set_ylim(0, 42.0)
    ax.axis("off")

    # Background light blue-white gradient
    grad = np.linspace(0, 1, 256).reshape(-1, 1)
    # Top light sky (#D9ECFF) -> middle (#F4F9FF) -> bottom (#E0F2FE)
    bg_arr = np.zeros((256, 1, 3))
    bg_arr[:, 0, 0] = np.interp(np.linspace(0, 1, 256), [0, 0.5, 1], [0.85, 0.97, 0.88])
    bg_arr[:, 0, 1] = np.interp(np.linspace(0, 1, 256), [0, 0.5, 1], [0.93, 0.99, 0.95])
    bg_arr[:, 0, 2] = 1.0
    ax.imshow(bg_arr, extent=(0, 29.7, 0, 42.0), aspect="auto", zorder=0)

    # =========================================================================
    # 1. TOP UNIVERSITY HEADER & HERO TITLE (y = 33.4 .. 41.4)
    # =========================================================================
    ax.text(14.85, 40.90, "TRƯỜNG ĐẠI HỌC BÌNH DƯƠNG", ha="center", va="center",
            fontsize=13.5, fontweight="bold", color="#0F172A", zorder=5)
    ax.plot([1.2, 5.0], [40.25, 40.25], color="#64748B", lw=1.2, zorder=5)
    ax.plot([24.7, 28.5], [40.25, 40.25], color="#64748B", lw=1.2, zorder=5)
    ax.text(14.85, 40.25, "KHOA CÔNG NGHỆ THÔNG TIN, ROBOT VÀ TRÍ TUỆ NHÂN TẠO",
            ha="center", va="center", fontsize=12.0, fontweight="bold", color="#1E293B", zorder=5)

    # Giant Hero Title
    ax.text(14.85, 38.05, "EDUCONNECT AI", ha="center", va="center",
            fontsize=46.0, fontweight="bold", color="#0369A1", zorder=5)
    ax.text(14.78, 38.12, "EDUCONNECT AI", ha="center", va="center",
            fontsize=46.0, fontweight="bold", color="#1D4ED8", zorder=6)

    # Pill Tagline
    _pill_banner(ax, 14.85, 35.85, 22.0, 1.35, "Học tập thông minh  –  Giám sát chủ động", bg="#0284C7", fs=16.5)

    # Concise Subtitle
    ax.text(
        14.85, 34.15,
        "Hệ thống quản lý học tập trực tuyến sử dụng AI để cá nhân hóa\nvà theo dõi tiến độ học tập cho sinh viên",
        ha="center", va="center", fontsize=13.5, fontweight="bold", color="#0F172A", linespacing=1.32, zorder=5,
    )

    # =========================================================================
    # 2. CENTER VISUAL SHOWCASE: 3D ROBOT + WEB MONITOR + ANDROID PHONE (y = 21.8 .. 33.2)
    # =========================================================================
    hero_im = Image.open(HERO_IMG).convert("RGB")
    # Place full-width hero artwork softly blended in center band
    ax.imshow(hero_im, extent=(0.4, 29.3, 21.4, 33.4), aspect="auto", alpha=0.92, zorder=2)

    # Overlay Web Monitor (Trang chủ EduConnect) + Android Phone (full portrait, edge-to-edge)
    _embed_device_mockup(ax, FIG_DIR / "poster_home_web.png", 9.6, 23.0, 14.8, is_phone=False, crop_top_frac=1.0)
    _embed_device_mockup(ax, FIG_DIR / "poster_android_tri.jpg", 22.8, 22.1, 6.2, is_phone=True, crop_top_frac=0.92)

    # =========================================================================
    # 3. SECTION: TÍNH NĂNG NỔI BẬT (y = 12.2 .. 21.2)
    # =========================================================================
    panel1 = FancyBboxPatch((0.8, 12.3), 28.1, 8.3, boxstyle="round,pad=0.0,rounding_size=0.5",
                            facecolor="#FFFFFF", edgecolor="#BFDBFE", lw=1.6, alpha=0.82, zorder=2)
    ax.add_patch(panel1)
    _pill_banner(ax, 14.85, 20.6, 10.5, 1.15, "TÍNH NĂNG NỔI BẬT", bg="#0369A1", fs=15.0)

    # Row 1: 4 cards
    r1_cards = [
        ("dag", "Lộ trình AI\n(Topo Kahn)"),
        ("lock", "Study Gate\nKhóa Quiz"),
        ("bell", "Giám sát 3 lần\n& Học bù"),
        ("doc", "Hủy môn &\nĐơn xem xét"),
    ]
    cw1 = 6.55
    for i, (ik, lbl) in enumerate(r1_cards):
        _feature_card(ax, 1.2 + i * 6.92, 16.5, cw1, 2.75, ik, lbl)

    # Row 2: 3 wider cards centered
    r2_cards = [
        ("ai", "AI Coach Hybrid\n(Gemini + Fallback)"),
        ("trophy", "Xếp hạng 5 cấp\n& Góc học ở nhà"),
        ("devices", "Đồng bộ Web\n& Android APK"),
    ]
    cw2 = 8.6
    for i, (ik, lbl) in enumerate(r2_cards):
        _feature_card(ax, 1.55 + i * 9.0, 12.95, cw2, 2.75, ik, lbl)

    # =========================================================================
    # 4. SECTION: LỢI ÍCH VƯỢT TRỘI (y = 5.4 .. 11.4)
    # =========================================================================
    panel2 = FancyBboxPatch((0.8, 5.3), 28.1, 5.5, boxstyle="round,pad=0.0,rounding_size=0.5",
                            facecolor="#FFFFFF", edgecolor="#BFDBFE", lw=1.6, alpha=0.88, zorder=2)
    ax.add_patch(panel2)
    _pill_banner(ax, 14.85, 10.8, 10.5, 1.15, "LỢI ÍCH VƯỢT TRỘI", bg="#0369A1", fs=15.0)

    benefits = [
        ("rocket", "Học đúng lộ trình\ntiên quyết (DAG)"),
        ("chart", "Phát hiện sớm\nnguy cơ bỏ dở"),
        ("heart", "Quy trình xử lý\nnhân văn, minh bạch"),
        ("shield", "Bảo mật cao,\nchạy đa nền tảng"),
    ]
    col_w = 28.1 / 4
    for i, (ik, lbl) in enumerate(benefits):
        bx = 0.8 + col_w * (i + 0.5)
        _draw_icon(ax, bx, 8.65, ik)
        ax.text(bx, 6.75, lbl, ha="center", va="center", fontsize=11.5, fontweight="bold",
                color="#0F172A", linespacing=1.28, zorder=5)
        if i < 3:
            vx = 0.8 + col_w * (i + 1)
            ax.plot([vx, vx], [5.85, 9.6], color="#CBD5E1", lw=1.3, zorder=4)

    # =========================================================================
    # 5. BOTTOM FOOTER BAR (y = 0 .. 4.7)
    # =========================================================================
    footer = FancyBboxPatch((0.0, 0.0), 29.7, 4.6, boxstyle="round,pad=0.0,rounding_size=0.0",
                            facecolor="#0F295C", edgecolor="none", zorder=2)
    ax.add_patch(footer)
    ax.add_patch(Rectangle((0, 4.55), 29.7, 0.14, facecolor="#38BDF8", edgecolor="none", zorder=3))

    # Graduation cap icon on left
    ax.add_patch(Polygon([(1.3, 2.55), (2.7, 3.15), (4.1, 2.55), (2.7, 1.95)], closed=True, facecolor="#FFFFFF", zorder=4))
    ax.add_patch(FancyBboxPatch((1.95, 1.45), 1.5, 0.60, boxstyle="round,pad=0.0,rounding_size=0.12",
                                facecolor="#FFFFFF", edgecolor="none", zorder=4))

    ax.text(
        4.7, 2.35,
        "SVTH: Đỗ Hữu Trí\nMSSV: 22050010  –  LỚP: 25TH02\nGVHD: ThS. Nguyễn Hồ Hải",
        ha="left", va="center", fontsize=14.0, fontweight="bold", color="#FFFFFF", linespacing=1.45, zorder=5,
    )

    ax.plot([18.4, 18.4], [0.7, 3.9], color="#60A5FA", lw=1.4, zorder=4)

    # Right summary badge box (clean white card like QR/info frame)
    qbox = FancyBboxPatch((19.2, 0.65), 9.6, 3.3, boxstyle="round,pad=0.0,rounding_size=0.35",
                          facecolor="#FFFFFF", edgecolor="#38BDF8", lw=2.0, zorder=4)
    ax.add_patch(qbox)
    ax.text(
        24.0, 2.30,
        "SẢN PHẨM HOÀN THIỆN\n• Web Flask MVCS (129 Routes)\n• SQL Server (36 Bảng · 14 Khóa học)\n• Android APK (Build f07df3d1)\n• github.com/dohuutri04/AI",
        ha="center", va="center", fontsize=10.8, fontweight="bold", color="#0F172A", linespacing=1.35, zorder=5,
    )

    fig.savefig(OUT_PNG, dpi=300)
    fig.savefig(OUT_PDF, dpi=300)
    plt.close(fig)
    im_chk = Image.open(OUT_PNG)
    print(f"Generated Visual A3 Poster: {OUT_PNG} ({im_chk.size[0]}x{im_chk.size[1]} px)")


if __name__ == "__main__":
    build_poster()
