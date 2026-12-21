# -*- coding: utf-8 -*-
"""Vẽ lại toàn bộ 20 sơ đồ UML Tuần 4 (Class, ERD, Sequence, Activity)
với cỡ chữ >= 13pt, bố cục gọn (không thừa khoảng trắng) và nhãn tách khỏi đường kẻ.
"""
from __future__ import annotations

from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch, Polygon, Rectangle

ROOT = Path(__file__).resolve().parent.parent
FIG_DIR = ROOT / "docs" / "datn_figures"

plt.rcParams["font.family"] = ["Segoe UI", "Arial", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


# =========================================================================
# HELPERS CHUNG & KIỂM TRA KHÔNG TRÀN VIỀN
# =========================================================================

def _box_fit_check(fig, checks, name):
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    warns = 0
    for patch, txt in checks:
        tb = txt.get_window_extent(renderer=renderer)
        pb = patch.get_window_extent(renderer=renderer)
        if tb.x0 < pb.x0 + 6 or tb.x1 > pb.x1 - 6 or tb.y0 < pb.y0 + 4 or tb.y1 > pb.y1 - 4:
            warns += 1
            print(
                f"[WARN] Overflow in {name}: text=({tb.x0:.1f},{tb.y0:.1f},{tb.x1:.1f},{tb.y1:.1f}) "
                f"vs box=({pb.x0:.1f},{pb.y0:.1f},{pb.x1:.1f},{pb.y1:.1f}) | {txt.get_text()[:35]!r}"
            )
    if warns == 0:
        print(f"[OK] {name}: 0 overflows")


def _draw_entity_box(ax, cx, top_y, w, title, sections, is_dashed=False, fs=13.0):
    """Vẽ hộp Class/Table căn giữa theo (cx, top_y); trả về (bbox_dict, checks)."""
    x0 = cx - w / 2
    checks = []
    if is_dashed:
        h = 0.85
        y0 = top_y - h
        shadow = Rectangle((x0 + 0.07, y0 - 0.07), w, h, facecolor="#E2E8F0", edgecolor="none", alpha=0.65, zorder=2)
        ax.add_patch(shadow)
        rect = Rectangle(
            (x0, y0), w, h, facecolor="#FFFFFF", edgecolor="#475569",
            lw=1.35, linestyle="--", zorder=3,
        )
        ax.add_patch(rect)
        t = ax.text(cx, y0 + h / 2, title, ha="center", va="center",
                    fontsize=fs, style="italic", fontweight="bold", color="#1E293B", zorder=4)
        checks.append((rect, t))
        return {"x0": x0, "x1": x0 + w, "y0": y0, "y1": top_y, "cx": cx, "cy": (y0 + top_y) / 2}, checks

    hdr_h = 0.72
    sec_heights = [max(0.62, len(lines) * 0.49 + 0.32) for lines in sections if lines]
    total_h = hdr_h + sum(sec_heights)
    y0 = top_y - total_h

    # Bóng đổ nhẹ kiểu Draw.io + thân nền + viền thanh thoát
    shadow = Rectangle((x0 + 0.08, y0 - 0.08), w, total_h, facecolor="#CBD5E1", edgecolor="none", alpha=0.50, zorder=2)
    ax.add_patch(shadow)
    body = Rectangle((x0, y0), w, total_h, facecolor="#FFFFFF", edgecolor="#334155", lw=1.35, zorder=3)
    ax.add_patch(body)
    hdr = Rectangle((x0, top_y - hdr_h), w, hdr_h, facecolor="#FFFFFF", edgecolor="#334155", lw=1.35, zorder=3)
    ax.add_patch(hdr)
    th = ax.text(cx, top_y - hdr_h / 2, title, ha="center", va="center",
                 fontsize=fs, fontweight="bold", color="#0F172A", zorder=4)
    checks.append((hdr, th))

    cur_top = top_y - hdr_h
    for idx, (lines, sh) in enumerate(zip([s for s in sections if s], sec_heights)):
        sec_bot = cur_top - sh
        if idx > 0:
            ax.plot([x0, x0 + w], [cur_top, cur_top], color="#94A3B8", lw=1.0, zorder=3)
        sec_rect = Rectangle((x0, sec_bot), w, sh, facecolor="none", edgecolor="none", zorder=2)
        ax.add_patch(sec_rect)
        tb = ax.text(
            x0 + 0.20, cur_top - 0.14, "\n".join(lines),
            ha="left", va="top", fontsize=fs, color="#0F172A", linespacing=1.28, zorder=4,
        )
        checks.append((body, tb))
        cur_top = sec_bot

    return {"x0": x0, "x1": x0 + w, "y0": y0, "y1": top_y, "cx": cx, "cy": (y0 + top_y) / 2}, checks


def _rel_line(ax, p1, p2, label="", lx=None, ly=None, m1="", lx1=None, ly1=None,
              m2="", lx2=None, ly2=None, ha="center", va="center", fs=13.0,
              diamond=None, arrow_end=False):
    """Vẽ đường liên kết Class/ERD; nhãn và bội số đặt tách khỏi nét vẽ."""
    ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color="#0F172A", lw=1.6, zorder=2)
    if arrow_end:
        ax.annotate("", xy=p2, xytext=p1,
                    arrowprops=dict(arrowstyle="-|>,head_width=0.25", color="#0F172A", lw=1.6, shrinkA=0, shrinkB=0), zorder=2)
    if diamond == "start":
        dx, dy = p2[0] - p1[0], p2[1] - p1[1]
        L = max((dx ** 2 + dy ** 2) ** 0.5, 1e-6)
        ux, uy = dx / L, dy / L
        px, py = -uy, ux
        dpts = [p1, (p1[0] + ux * 0.28 + px * 0.15, p1[1] + uy * 0.28 + py * 0.15),
                (p1[0] + ux * 0.56, p1[1] + uy * 0.56),
                (p1[0] + ux * 0.28 - px * 0.15, p1[1] + uy * 0.28 - py * 0.15)]
        ax.add_patch(Polygon(dpts, closed=True, facecolor="#0F172A", edgecolor="#0F172A", zorder=5))
    elif diamond == "end":
        dx, dy = p1[0] - p2[0], p1[1] - p2[1]
        L = max((dx ** 2 + dy ** 2) ** 0.5, 1e-6)
        ux, uy = dx / L, dy / L
        px, py = -uy, ux
        dpts = [p2, (p2[0] + ux * 0.28 + px * 0.15, p2[1] + uy * 0.28 + py * 0.15),
                (p2[0] + ux * 0.56, p2[1] + uy * 0.56),
                (p2[0] + ux * 0.28 - px * 0.15, p2[1] + uy * 0.28 - py * 0.15)]
        ax.add_patch(Polygon(dpts, closed=True, facecolor="#0F172A", edgecolor="#0F172A", zorder=5))
    if label:
        mx = lx if lx is not None else (p1[0] + p2[0]) / 2
        my = ly if ly is not None else (p1[1] + p2[1]) / 2
        ax.text(mx, my, label, ha=ha, va=va, fontsize=fs, style="italic", color="#0F172A",
                bbox=dict(boxstyle="round,pad=0.12", facecolor="white", edgecolor="none", alpha=0.95), zorder=6)
    if m1 and lx1 is not None and ly1 is not None:
        ax.text(lx1, ly1, m1, ha="center", va="center", fontsize=fs, color="#0F172A", fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.06", facecolor="white", edgecolor="none", alpha=0.92), zorder=6)
    if m2 and lx2 is not None and ly2 is not None:
        ax.text(lx2, ly2, m2, ha="center", va="center", fontsize=fs, color="#0F172A", fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.06", facecolor="white", edgecolor="none", alpha=0.92), zorder=6)


def _finalize_tight(fig, filename, checks):
    _box_fit_check(fig, checks, filename)
    fig.savefig(FIG_DIR / filename, dpi=220, bbox_inches="tight", pad_inches=0.16)
    plt.close(fig)


# =========================================================================
# 1. SƠ ĐỒ LỚP (CLASS DIAGRAMS - weekly_tuan4_2..5)
# =========================================================================

def draw_class_diagrams():
    # ---- weekly_tuan4_2: Tài khoản, khóa học, vai trò & tuyển TG ----
    fig, ax = plt.subplots(figsize=(12.6, 15.0), dpi=220)
    ax.set_xlim(0, 19.2); ax.set_ylim(-6.0, 20.6); ax.axis("off")
    checks = []

    tb, c = _draw_entity_box(ax, 3.2, 20.2, 5.4, "ThongBao", [
        ["-loai: string", "-noi_dung: string", "-da_doc: bool", "-thoi_diem: date"],
        ["+gui()", "+danh_dau_da_doc()"],
    ]); checks += c

    r2_y = tb["y0"] - 1.65
    nd, c = _draw_entity_box(ax, 3.2, r2_y, 5.4, "NguoiDung", [
        ["-ho_ten: string", "-email: string", "-mat_khau_bam: string", "-la_quan_tri: bool", "-trang_thai: enum"],
        ["+dang_ky()", "+dang_nhap()", "+cap_nhat_ho_so()", "+doi_mat_khau()"],
    ]); checks += c
    kh, c = _draw_entity_box(ax, 10.9, r2_y, 5.4, "KhoaHoc", [
        ["-ten: string", "-mo_ta: string", "-trang_thai: enum", "-ngay_tao: date"],
        ["+gui_yeu_cau_mo()", "+duyet()", "+tu_choi(ly_do)", "+cap_nhat()", "+an()"],
    ]); checks += c
    dm, c = _draw_entity_box(ax, 16.6, r2_y - 0.6, 3.8, "DanhMuc", [
        ["-ten: string", "-mo_ta: string"],
        ["+them()", "+sua()", "+xoa()"],
    ]); checks += c

    r3_y = min(nd["y0"], kh["y0"]) - 1.85
    vt, c = _draw_entity_box(ax, 7.2, r3_y, 6.4, "VaiTroKhoaHoc", [
        ["-vai_tro: enum", "-quyen_xem_tien_do: bool", "-quyen_nhan_canh_bao: bool",
         "-quyen_hoi_dap: bool", "-quyen_cham_bai: bool", "-trang_thai: enum"],
        ["+gan()", "+thu_hoi()", "+cap_nhat_quyen()", "+kiem_tra_quyen(hanh_dong)"],
    ]); checks += c

    r4_y = vt["y0"] - 1.35
    dut, c = _draw_entity_box(ax, 3.2, r4_y, 5.4, "DonUngTuyen", [
        ["-gioi_thieu: string", "-kinh_nghiem: string", "-trang_thai: enum", "-ly_do: string", "-ngay_nop: date"],
        ["+nop()", "+chap_thuan()", "+tu_choi(ly_do)"],
    ]); checks += c
    tt, c = _draw_entity_box(ax, 11.8, r4_y, 5.4, "TinTuyenTroGiang", [
        ["-so_luong: int", "-nhiem_vu: string", "-yeu_cau: string", "-han_nop: date", "-trang_thai: enum"],
        ["+dang()", "+dong()", "+con_chi_tieu()"],
    ]); checks += c

    ax.set_ylim(min(dut["y0"], tt["y0"]) - 0.4, 20.5)

    _rel_line(ax, (3.2, tb["y0"]), (3.2, nd["y1"]), "nhận", lx=2.85, ly=(tb["y0"] + nd["y1"]) / 2, ha="right",
              m1="0..*", lx1=3.75, ly1=tb["y0"] - 0.35, m2="1", lx2=3.55, ly2=nd["y1"] + 0.35)
    y_kh = (nd["y1"] + nd["y0"]) / 2
    _rel_line(ax, (nd["x1"], y_kh), (kh["x0"], y_kh), "tạo", lx=7.05, ly=y_kh + 0.48,
              m1="1", lx1=nd["x1"] + 0.32, ly1=y_kh - 0.42, m2="0..*", lx2=kh["x0"] - 0.42, ly2=y_kh - 0.42)
    y_dm = (dm["y1"] + dm["y0"]) / 2
    _rel_line(ax, (kh["x1"], y_dm), (dm["x0"], y_dm), m1="0..*", lx1=kh["x1"] + 0.42, ly1=y_dm + 0.4, m2="1", lx2=dm["x0"] - 0.3, ly2=y_dm - 0.4)
    _rel_line(ax, (4.3, nd["y0"]), (5.4, vt["y1"]), "giữ vai trò", lx=4.1, ly=(nd["y0"] + vt["y1"]) / 2, ha="right",
              m1="1", lx1=4.75, ly1=nd["y0"] - 0.35, m2="0..*", lx2=5.85, ly2=vt["y1"] + 0.35)
    _rel_line(ax, (10.2, kh["y0"]), (9.0, vt["y1"]), "phân vai trò", lx=10.3, ly=(kh["y0"] + vt["y1"]) / 2, ha="left",
              m1="1", lx1=9.75, ly1=kh["y0"] - 0.35, m2="0..*", lx2=9.45, ly2=vt["y1"] + 0.35)
    _rel_line(ax, (1.8, nd["y0"]), (1.8, dut["y1"]), "ứng tuyển", lx=1.5, ly=(nd["y0"] + dut["y1"]) / 2, ha="right",
              m1="1", lx1=2.15, ly1=nd["y0"] - 0.38, m2="0..*", lx2=2.25, ly2=dut["y1"] + 0.38)
    _rel_line(ax, (12.4, kh["y0"]), (12.4, tt["y1"]), "có tin tuyển", lx=12.75, ly=(kh["y0"] + tt["y1"]) / 2, ha="left",
              m1="1", lx1=11.95, ly1=kh["y0"] - 0.42, m2="0..*", lx2=12.85, ly2=tt["y1"] + 0.38, diamond="start")
    y_du = (dut["y1"] + dut["y0"]) / 2
    _rel_line(ax, (dut["x1"], y_du), (tt["x0"], y_du), "nhận đơn", lx=7.5, ly=y_du + 0.48,
              m1="0..*", lx1=dut["x1"] + 0.45, ly1=y_du - 0.42, m2="1", lx2=tt["x0"] - 0.72, ly2=y_du - 0.42, diamond="end")

    _finalize_tight(fig, "weekly_tuan4_2.png", checks)

    # ---- weekly_tuan4_3: Nội dung, hỏi đáp và tiến độ học tập ----
    fig, ax = plt.subplots(figsize=(12.2, 11.4), dpi=220)
    ax.set_xlim(0, 18.8); ax.set_ylim(-2.0, 16.0); ax.axis("off")
    checks = []

    kh3, c = _draw_entity_box(ax, 2.8, 15.6, 4.2, "KhoaHoc", [], is_dashed=True); checks += c
    ch, c = _draw_entity_box(ax, 2.8, kh3["y0"] - 1.5, 4.8, "Chuong", [
        ["-tieu_de: string", "-thu_tu: int"],
        ["+them()", "+sap_xep()"],
    ]); checks += c
    bg, c = _draw_entity_box(ax, 9.2, 13.8, 5.4, "BaiGiang", [
        ["-tieu_de: string", "-loai_noi_dung: enum", "-thoi_luong_phut: int", "-thu_tu: int"],
        ["+hien_thi()", "+them_tai_lieu()"],
    ]); checks += c
    tl, c = _draw_entity_box(ax, 15.8, 13.6, 4.8, "TaiLieu", [
        ["-ten_tep: string", "-duong_dan: string", "-kich_thuoc: int"],
        ["+tai_len()", "+xoa()"],
    ]); checks += c

    r3_top = bg["y0"] - 2.0
    hd, c = _draw_entity_box(ax, 4.2, r3_top, 5.4, "HoiDap", [
        ["-noi_dung: string", "-ngay_tao: date"],
        ["+dat()", "+tra_loi()"],
    ]); checks += c
    td, c = _draw_entity_box(ax, 13.6, r3_top, 6.2, "TienDoHocTap", [
        ["-trang_thai: enum", "-tong_thoi_luong_giay: int", "-so_lan_truy_cap: int", "-hoan_thanh_luc: date"],
        ["+ghi_nhan()", "+danh_dau_hoan_thanh()", "+tinh_phan_tram()"],
    ]); checks += c
    nd3, c = _draw_entity_box(ax, 8.8, min(hd["y0"], td["y0"]) - 2.0, 4.6, "NguoiDung", [], is_dashed=True); checks += c
    ax.set_ylim(nd3["y0"] - 0.35, 16.0)

    _rel_line(ax, (2.8, kh3["y0"]), (2.8, ch["y1"]), "gồm", lx=2.3, ly=(kh3["y0"] + ch["y1"]) / 2, ha="right",
              m1="1", lx1=3.25, ly1=kh3["y0"] - 0.38, m2="0..*", lx2=3.3, ly2=ch["y1"] + 0.32, diamond="start")
    y_cb = (ch["y1"] + ch["y0"]) / 2
    _rel_line(ax, (ch["x1"], y_cb), (bg["x0"], y_cb), "gồm", lx=5.85, ly=y_cb + 0.45,
              m1="1", lx1=ch["x1"] + 0.25, ly1=y_cb - 0.4, m2="0..*", lx2=bg["x0"] - 0.5, ly2=y_cb - 0.4, diamond="end")
    _rel_line(ax, (bg["x1"], y_cb), (tl["x0"], y_cb), "đính kèm", lx=12.65, ly=y_cb + 0.45,
              m1="1", lx1=bg["x1"] + 0.25, ly1=y_cb - 0.4, m2="0..*", lx2=tl["x0"] - 0.5, ly2=y_cb - 0.4, diamond="end")
    _rel_line(ax, (7.4, bg["y0"]), (5.2, hd["y1"]), "có hỏi đáp", lx=5.7, ly=(bg["y0"] + hd["y1"]) / 2, ha="right",
              m1="1", lx1=7.75, ly1=bg["y0"] - 0.35, m2="0..*", lx2=5.75, ly2=hd["y1"] + 0.32)
    _rel_line(ax, (10.8, bg["y0"]), (12.4, td["y1"]), "được ghi nhận", lx=12.1, ly=(bg["y0"] + td["y1"]) / 2, ha="left",
              m1="1", lx1=10.4, ly1=bg["y0"] - 0.35, m2="0..*", lx2=12.6, ly2=td["y1"] + 0.32)

    hd_mid = (hd["y1"] + hd["y0"]) / 2
    ax.plot([hd["x1"], hd["x1"] + 0.85, hd["x1"] + 0.85, hd["x1"]], [hd_mid + 0.55, hd_mid + 0.55, hd_mid - 0.55, hd_mid - 0.55], color="#0F172A", lw=1.5, zorder=2)
    ax.text(hd["x1"] + 1.0, hd_mid, "trả lời\n(cha-con)", ha="left", va="center", fontsize=13.0, style="italic", color="#0F172A")

    _rel_line(ax, (5.2, hd["y0"]), (8.1, nd3["y1"]), "đặt / trả lời", lx=5.9, ly=(hd["y0"] + nd3["y1"]) / 2, ha="right",
              m1="0..*", lx1=5.75, ly1=hd["y0"] - 0.35, m2="1", lx2=7.6, ly2=nd3["y1"] + 0.32)
    _rel_line(ax, (12.2, td["y0"]), (9.5, nd3["y1"]), "có tiến độ", lx=11.3, ly=(td["y0"] + nd3["y1"]) / 2, ha="left",
              m1="0..*", lx1=11.6, ly1=td["y0"] - 0.35, m2="1", lx2=10.0, ly2=nd3["y1"] + 0.32)

    _finalize_tight(fig, "weekly_tuan4_3.png", checks)

    # ---- weekly_tuan4_4: Bài trắc nghiệm và lượt làm bài ----
    fig, ax = plt.subplots(figsize=(12.2, 12.2), dpi=220)
    ax.set_xlim(0, 18.2); ax.set_ylim(-3.0, 16.8); ax.axis("off")
    checks = []

    ch4, c = _draw_entity_box(ax, 9.1, 16.5, 4.4, "Chuong", [], is_dashed=True); checks += c
    r2_4 = ch4["y0"] - 1.65
    btn, c = _draw_entity_box(ax, 3.6, r2_4, 6.0, "BaiTracNghiem", [
        ["-tieu_de: string", "-so_cau: int", "-thoi_gian_phut: int", "-so_lan_toi_da: int", "-han_nop: date"],
        ["+cau_hinh()", "+tao_de()"],
    ]); checks += c
    ch_q, c = _draw_entity_box(ax, 14.4, r2_4 - 0.2, 5.8, "CauHoi", [
        ["-noi_dung: string", "-muc_do: enum", "-giai_thich: string"],
        ["+them()", "+sua()"],
    ]); checks += c

    llb, c = _draw_entity_box(ax, 3.6, btn["y0"] - 1.8, 5.6, "LuotLamBai", [
        ["-lan_thu: int", "-bat_dau: date", "-nop_luc: date", "-diem: decimal", "-trang_thai: enum"],
        ["+bat_dau()", "+nop()", "+cham_diem()"],
    ]); checks += c
    lc, c = _draw_entity_box(ax, 14.4, ch_q["y0"] - 2.0, 5.6, "LuaChon", [
        ["-noi_dung: string", "-la_dap_an_dung: bool"],
    ]); checks += c
    ctl, c = _draw_entity_box(ax, 9.8, llb["y0"] - 1.8, 5.6, "ChiTietLuotLam", [
        ["-dung: bool"],
    ]); checks += c
    nd4, c = _draw_entity_box(ax, 3.2, llb["y0"] - 2.5, 4.6, "NguoiDung", [], is_dashed=True); checks += c
    ax.set_ylim(min(ctl["y0"], nd4["y0"]) - 0.35, 16.8)

    _rel_line(ax, (7.6, ch4["y0"]), (5.2, btn["y1"]), "có bài", lx=5.8, ly=(ch4["y0"] + btn["y1"]) / 2, ha="right",
              m1="1", lx1=7.85, ly1=ch4["y0"] - 0.35, m2="0..*", lx2=5.65, ly2=btn["y1"] + 0.3, diamond="start")
    _rel_line(ax, (10.6, ch4["y0"]), (13.0, ch_q["y1"]), "có ngân hàng", lx=12.4, ly=(ch4["y0"] + ch_q["y1"]) / 2, ha="left",
              m1="1", lx1=10.45, ly1=ch4["y0"] - 0.35, m2="0..*", lx2=12.55, ly2=ch_q["y1"] + 0.32, diamond="start")
    _rel_line(ax, (3.6, btn["y0"]), (3.6, llb["y1"]), "được làm", lx=3.25, ly=(btn["y0"] + llb["y1"]) / 2, ha="right",
              m1="1", lx1=3.95, ly1=btn["y0"] - 0.32, m2="0..*", lx2=4.05, ly2=llb["y1"] + 0.32)
    _rel_line(ax, (14.4, ch_q["y0"]), (14.4, lc["y1"]), "gồm", lx=14.05, ly=(ch_q["y0"] + lc["y1"]) / 2, ha="right",
              m1="1", lx1=14.8, ly1=ch_q["y0"] - 0.42, m2="2..*", lx2=14.9, ly2=lc["y1"] + 0.32, diamond="start")
    _rel_line(ax, (5.2, llb["y0"]), (8.2, ctl["y1"]), "gồm", lx=6.5, ly=ctl["y1"] + 0.4, ha="right",
              m1="1", lx1=5.75, ly1=llb["y0"] - 0.3, m2="1..*", lx2=8.0, ly2=ctl["y1"] + 0.4, diamond="start")
    _rel_line(ax, (13.4, lc["y0"]), (10.8, ctl["y1"]), "chọn", lx=12.4, ly=(lc["y0"] + ctl["y1"]) / 2, ha="left",
              m1="0..1", lx1=12.75, ly1=lc["y0"] - 0.35, m2="0..*", lx2=11.35, ly2=ctl["y1"] + 0.32)
    _rel_line(ax, (2.4, llb["y0"]), (2.4, nd4["y1"]), "làm bài", lx=2.1, ly=(llb["y0"] + nd4["y1"]) / 2, ha="right",
              m1="0..*", lx1=2.9, ly1=llb["y0"] - 0.35, m2="1", lx2=2.8, ly2=nd4["y1"] + 0.32)

    _finalize_tight(fig, "weekly_tuan4_4.png", checks)

    # ---- weekly_tuan4_5: AI gợi ý lộ trình và cảnh báo nguy cơ ----
    fig, ax = plt.subplots(figsize=(12.0, 10.6), dpi=220)
    ax.set_xlim(0, 17.8); ax.set_ylim(-2.0, 15.0); ax.axis("off")
    checks = []

    ai5, c = _draw_entity_box(ax, 8.9, 14.7, 6.0, "MoHinhAI", [
        ["-loai: enum", "-phien_ban: string", "-thuat_toan: string", "-chi_so: json", "-trang_thai: enum"],
        ["+huan_luyen_lai()", "+lay_chi_so()"],
    ]); checks += c
    r2_5 = ai5["y0"] - 1.85
    gy, c = _draw_entity_box(ax, 3.8, r2_5, 6.2, "GoiYHocTap", [
        ["-thu_hang: int", "-ly_do: string", "-do_tin_cay: decimal", "-phan_hoi: enum", "-thoi_diem: date"],
        ["+sinh()", "+ghi_phan_hoi()"],
    ]); checks += c
    cb, c = _draw_entity_box(ax, 14.0, r2_5, 6.4, "CanhBaoNguyCo", [
        ["-muc_do: enum", "-xac_suat: decimal", "-yeu_to: json", "-trang_thai_xu_ly: enum", "-ghi_chu: string"],
        ["+tao()", "+cap_nhat_xu_ly()"],
    ]); checks += c

    r3_5 = min(gy["y0"], cb["y0"]) - 2.35
    bg5, c = _draw_entity_box(ax, 2.5, r3_5, 4.2, "BaiGiang", [], is_dashed=True); checks += c
    nd5, c = _draw_entity_box(ax, 8.9, r3_5, 4.2, "NguoiDung", [], is_dashed=True); checks += c
    kh5, c = _draw_entity_box(ax, 15.2, r3_5, 4.2, "KhoaHoc", [], is_dashed=True); checks += c
    ax.set_ylim(bg5["y0"] - 0.35, 15.0)

    _rel_line(ax, (7.4, ai5["y0"]), (5.2, gy["y1"]), "sinh gợi ý", lx=5.8, ly=(ai5["y0"] + gy["y1"]) / 2, ha="right",
              m1="1", lx1=7.65, ly1=ai5["y0"] - 0.32, m2="0..*", lx2=5.65, ly2=gy["y1"] + 0.32)
    _rel_line(ax, (10.4, ai5["y0"]), (12.6, cb["y1"]), "sinh cảnh báo", lx=12.0, ly=(ai5["y0"] + cb["y1"]) / 2, ha="left",
              m1="1", lx1=10.15, ly1=ai5["y0"] - 0.32, m2="0..*", lx2=12.15, ly2=cb["y1"] + 0.32)
    _rel_line(ax, (2.6, gy["y0"]), (2.2, bg5["y1"]), "gợi ý bài", lx=2.1, ly=(gy["y0"] + bg5["y1"]) / 2, ha="right",
              m1="0..*", lx1=3.05, ly1=gy["y0"] - 0.32, m2="1", lx2=2.6, ly2=bg5["y1"] + 0.32)
    _rel_line(ax, (4.2, gy["y0"]), (7.6, nd5["y1"]), "nhận", lx=5.3, ly=(gy["y0"] + nd5["y1"]) / 2, ha="right",
              m1="0..*", lx1=4.75, ly1=gy["y0"] - 0.32, m2="1", lx2=7.15, ly2=nd5["y1"] + 0.32)
    _rel_line(ax, (5.6, gy["y0"]), (13.6, kh5["y1"]), "áp dụng khóa", lx=8.3, ly=gy["y0"] - 1.15,
              m1="0..*", lx1=6.15, ly1=gy["y0"] - 0.32, m2="1", lx2=12.8, ly2=kh5["y1"] + 0.32)
    _rel_line(ax, (12.4, cb["y0"]), (9.6, nd5["y1"]), "bị cảnh báo", lx=11.5, ly=(cb["y0"] + nd5["y1"]) / 2, ha="left",
              m1="0..*", lx1=11.85, ly1=cb["y0"] - 0.32, m2="1", lx2=10.1, ly2=nd5["y1"] + 0.32)
    _rel_line(ax, (14.4, cb["y0"]), (15.0, kh5["y1"]), "tại khóa", lx=15.0, ly=(cb["y0"] + kh5["y1"]) / 2, ha="left",
              m1="0..*", lx1=14.0, ly1=cb["y0"] - 0.32, m2="1", lx2=15.4, ly2=kh5["y1"] + 0.32)

    _finalize_tight(fig, "weekly_tuan4_5.png", checks)


# =========================================================================
# 2. SƠ ĐỒ ERD PHÂN HỆ (weekly_tuan4_14..18 — BỐ CỤC GỌN, KHÔNG KHOẢNG TRỐNG)
# =========================================================================

def draw_erd_diagrams():
    # ---- weekly_tuan4_14: ERD Tài khoản, khóa học & vai trò ----
    fig, ax = plt.subplots(figsize=(12.4, 12.6), dpi=220)
    ax.set_xlim(0, 18.4); ax.set_ylim(-4.0, 18.2); ax.axis("off")
    checks = []

    tb, c = _draw_entity_box(ax, 4.0, 17.8, 5.4, "thong_bao", [
        ["PK id", "FK nguoi_nhan_id", "loai", "noi_dung", "da_doc", "thoi_diem"],
    ]); checks += c
    r2_14 = tb["y0"] - 1.5
    nd, c = _draw_entity_box(ax, 4.0, r2_14, 5.8, "nguoi_dung", [
        ["PK id", "ho_ten", "email (UQ)", "mat_khau_bam", "la_quan_tri", "trang_thai", "so_lan_dang_nhap_sai", "ngay_tao"],
    ]); checks += c
    kh, c = _draw_entity_box(ax, 11.4, r2_14, 5.4, "khoa_hoc", [
        ["PK id", "ten", "FK danh_muc_id", "FK nguoi_tao_id", "trang_thai", "ngay_tao", "ngay_duyet"],
    ]); checks += c
    dm, c = _draw_entity_box(ax, 16.4, r2_14 - 0.6, 3.4, "danh_muc", [
        ["PK id", "ten (UQ)", "mo_ta"],
    ]); checks += c

    vt, c = _draw_entity_box(ax, 7.6, min(nd["y0"], kh["y0"]) - 1.65, 6.6, "vai_tro_khoa_hoc", [
        ["PK id", "FK nguoi_dung_id", "FK khoa_hoc_id", "vai_tro", "quyen_xem_tien_do", "quyen_nhan_canh_bao", "quyen_hoi_dap", "quyen_cham_bai", "trang_thai"],
    ]); checks += c

    uq_y = vt["y0"] - 1.0
    uq = FancyBboxPatch((3.2, uq_y), 8.8, 0.72, boxstyle="round,pad=0.05,rounding_size=0.12",
                        facecolor="#FEF3C7", edgecolor="#D97706", lw=1.3, zorder=3)
    ax.add_patch(uq)
    t_uq = ax.text(7.6, uq_y + 0.36, "UQ(nguoi_dung_id, khoa_hoc_id, vai_tro)",
                   ha="center", va="center", fontsize=13.0, style="italic", fontweight="bold", color="#92400E", zorder=4)
    checks.append((uq, t_uq))
    ax.set_ylim(uq_y - 0.35, 18.2)

    _rel_line(ax, (4.0, tb["y0"]), (4.0, nd["y1"]), "nhận", lx=3.65, ly=(tb["y0"] + nd["y1"]) / 2, ha="right",
              m1="N", lx1=4.38, ly1=tb["y0"] - 0.35, m2="1", lx2=4.38, ly2=nd["y1"] + 0.35)
    y_nk = (kh["y1"] + kh["y0"]) / 2
    _rel_line(ax, (nd["x1"], y_nk), (kh["x0"], y_nk), "tạo", lx=7.8, ly=y_nk + 0.45,
              m1="1", lx1=nd["x1"] + 0.32, ly1=y_nk - 0.4, m2="N", lx2=kh["x0"] - 0.32, ly2=y_nk - 0.4)
    y_kd = (dm["y1"] + dm["y0"]) / 2
    _rel_line(ax, (kh["x1"], y_kd), (dm["x0"], y_kd), m1="N", lx1=kh["x1"] + 0.3, ly1=y_kd + 0.38, m2="1", lx2=dm["x0"] - 0.3, ly2=y_kd - 0.38)
    _rel_line(ax, (4.6, nd["y0"]), (5.8, vt["y1"]), m1="1", lx1=4.35, ly1=nd["y0"] - 0.35, m2="N", lx2=6.15, ly2=vt["y1"] + 0.35)
    _rel_line(ax, (10.8, kh["y0"]), (9.4, vt["y1"]), m1="1", lx1=11.0, ly1=kh["y0"] - 0.35, m2="N", lx2=9.1, ly2=vt["y1"] + 0.35)

    _finalize_tight(fig, "weekly_tuan4_14.png", checks)

    # ---- weekly_tuan4_15: Tuyển dụng và phân công Trợ giảng ----
    fig, ax = plt.subplots(figsize=(11.8, 10.6), dpi=220)
    ax.set_xlim(0, 17.8); ax.set_ylim(-2.0, 15.2); ax.axis("off")
    checks = []

    kh15, c = _draw_entity_box(ax, 5.6, 14.9, 4.6, "khoa_hoc", [], is_dashed=True); checks += c
    tt15, c = _draw_entity_box(ax, 5.6, kh15["y0"] - 1.5, 6.4, "tin_tuyen_tro_giang", [
        ["PK id", "FK khoa_hoc_id", "so_luong", "nhiem_vu · yeu_cau", "han_nop · trang_thai"],
    ]); checks += c
    dut15, c = _draw_entity_box(ax, 5.6, tt15["y0"] - 1.5, 7.6, "don_ung_tuyen", [
        ["PK id", "FK tin_tuyen_id", "FK nguoi_dung_id", "gioi_thieu · kinh_nghiem",
         "dinh_kem_ket_qua", "trang_thai (cho_duyet/", "  chap_thuan / tu_choi)", "ly_do · ngay_nop"],
    ]); checks += c
    nd15, c = _draw_entity_box(ax, 5.6, dut15["y0"] - 1.6, 4.6, "nguoi_dung", [], is_dashed=True); checks += c
    ax.set_ylim(nd15["y0"] - 0.35, 15.2)

    uq15_y = (dut15["y1"] + dut15["y0"]) / 2 - 0.58
    uq15 = FancyBboxPatch((10.4, uq15_y), 6.2, 1.15, boxstyle="round,pad=0.05,rounding_size=0.14",
                          facecolor="#FEF3C7", edgecolor="#D97706", lw=1.3, zorder=3)
    ax.add_patch(uq15)
    t15 = ax.text(13.5, uq15_y + 0.58, "UQ(tin_tuyen_id,\nnguoi_dung_id)",
                  ha="center", va="center", fontsize=13.0, style="italic", fontweight="bold", color="#92400E", zorder=4)
    checks.append((uq15, t15))

    _rel_line(ax, (5.6, kh15["y0"]), (5.6, tt15["y1"]), "có tin tuyển", lx=5.3, ly=(kh15["y0"] + tt15["y1"]) / 2, ha="right",
              m1="1", lx1=5.95, ly1=kh15["y0"] - 0.35, m2="N", lx2=5.95, ly2=tt15["y1"] + 0.35)
    _rel_line(ax, (5.6, tt15["y0"]), (5.6, dut15["y1"]), "nhận đơn", lx=5.3, ly=(tt15["y0"] + dut15["y1"]) / 2, ha="right",
              m1="1", lx1=5.95, ly1=tt15["y0"] - 0.35, m2="N", lx2=5.95, ly2=dut15["y1"] + 0.35)
    _rel_line(ax, (5.6, dut15["y0"]), (5.6, nd15["y1"]), "ứng tuyển", lx=5.3, ly=(dut15["y0"] + nd15["y1"]) / 2, ha="right",
              m1="N", lx1=5.95, ly1=dut15["y0"] - 0.35, m2="1", lx2=5.95, ly2=nd15["y1"] + 0.35)

    _finalize_tight(fig, "weekly_tuan4_15.png", checks)

    # ---- weekly_tuan4_16: Nội dung bài giảng, hỏi đáp và tiến độ ----
    fig, ax = plt.subplots(figsize=(12.6, 12.2), dpi=220)
    ax.set_xlim(0, 19.6); ax.set_ylim(-3.0, 17.5); ax.axis("off")
    checks = []

    kh16, c = _draw_entity_box(ax, 3.0, 17.2, 4.4, "khoa_hoc", [], is_dashed=True); checks += c
    ch16, c = _draw_entity_box(ax, 3.0, kh16["y0"] - 1.5, 4.8, "chuong", [
        ["PK id", "FK khoa_hoc_id", "tieu_de · thu_tu"],
    ]); checks += c
    bg16, c = _draw_entity_box(ax, 9.5, 15.4, 6.2, "bai_giang", [
        ["PK id · FK chuong_id", "tieu_de · loai_noi_dung", "duong_dan_video", "thoi_luong_phut · thu_tu"],
    ]); checks += c
    tl16, c = _draw_entity_box(ax, 16.3, 15.1, 5.4, "tai_lieu", [
        ["PK id · FK bai_giang_id", "ten_tep · duong_dan", "kich_thuoc"],
    ]); checks += c

    r3_16 = bg16["y0"] - 1.85
    hd16, c = _draw_entity_box(ax, 4.0, r3_16, 5.8, "hoi_dap", [
        ["PK id · FK bai_giang_id", "FK nguoi_dung_id · cha_id", "noi_dung · ngay_tao"],
    ]); checks += c
    td16, c = _draw_entity_box(ax, 13.8, r3_16, 6.6, "tien_do_hoc_tap", [
        ["PK id · FK nguoi_dung_id", "FK bai_giang_id", "trang_thai", "tong_thoi_luong_giay", "so_lan_truy_cap", "lan_cuoi · hoan_thanh_luc"],
    ]); checks += c

    nd16, c = _draw_entity_box(ax, 7.6, min(hd16["y0"], td16["y0"]) - 1.9, 4.6, "nguoi_dung", [], is_dashed=True); checks += c
    uq16_y = nd16["y0"] + 0.05
    uq16 = FancyBboxPatch((11.3, uq16_y), 7.6, 0.74, boxstyle="round,pad=0.05,rounding_size=0.12",
                          facecolor="#FEF3C7", edgecolor="#D97706", lw=1.3, zorder=3)
    ax.add_patch(uq16)
    t16 = ax.text(15.1, uq16_y + 0.37, "UQ(nguoi_dung_id, bai_giang_id)",
                  ha="center", va="center", fontsize=13.0, style="italic", fontweight="bold", color="#92400E", zorder=4)
    checks.append((uq16, t16))
    ax.set_ylim(nd16["y0"] - 0.35, 17.5)

    _rel_line(ax, (3.0, kh16["y0"]), (3.0, ch16["y1"]), m1="1", lx1=3.35, ly1=kh16["y0"] - 0.35, m2="N", lx2=3.35, ly2=ch16["y1"] + 0.35)
    y_cb16 = (ch16["y1"] + ch16["y0"]) / 2
    _rel_line(ax, (ch16["x1"], y_cb16), (bg16["x0"], y_cb16), m1="1", lx1=ch16["x1"] + 0.3, ly1=y_cb16 + 0.38, m2="N", lx2=bg16["x0"] - 0.3, ly2=y_cb16 + 0.38)
    _rel_line(ax, (bg16["x1"], y_cb16), (tl16["x0"], y_cb16), m1="1", lx1=bg16["x1"] + 0.3, ly1=y_cb16 + 0.38, m2="N", lx2=tl16["x0"] - 0.3, ly2=y_cb16 + 0.38)
    _rel_line(ax, (7.8, bg16["y0"]), (5.2, hd16["y1"]), m1="1", lx1=8.0, ly1=bg16["y0"] - 0.35, m2="N", lx2=5.65, ly2=hd16["y1"] + 0.32)
    _rel_line(ax, (11.2, bg16["y0"]), (12.6, td16["y1"]), m1="1", lx1=11.0, ly1=bg16["y0"] - 0.35, m2="N", lx2=12.8, ly2=td16["y1"] + 0.32)
    hd_mid16 = (hd16["y1"] + hd16["y0"]) / 2
    ax.plot([hd16["x1"], hd16["x1"] + 0.85, hd16["x1"] + 0.85, hd16["x1"]], [hd_mid16 + 0.5, hd_mid16 + 0.5, hd_mid16 - 0.5, hd_mid16 - 0.5], color="#0F172A", lw=1.5)
    ax.text(hd16["x1"] + 1.02, hd_mid16, "cha_id", ha="left", va="center", fontsize=13.0, style="italic", color="#0F172A")
    _rel_line(ax, (4.8, hd16["y0"]), (6.8, nd16["y1"]), m1="N", lx1=4.4, ly1=hd16["y0"] - 0.35, m2="1", lx2=6.4, ly2=nd16["y1"] + 0.35)
    _rel_line(ax, (11.4, td16["y0"]), (8.6, nd16["y1"]), m1="N", lx1=11.7, ly1=td16["y0"] - 0.35, m2="1", lx2=9.1, ly2=nd16["y1"] + 0.35)

    _finalize_tight(fig, "weekly_tuan4_16.png", checks)

    # ---- weekly_tuan4_17: Đánh giá trắc nghiệm & lịch sử ----
    fig, ax = plt.subplots(figsize=(12.2, 12.0), dpi=220)
    ax.set_xlim(0, 18.6); ax.set_ylim(-3.0, 17.0); ax.axis("off")
    checks = []

    ch17, c = _draw_entity_box(ax, 9.3, 16.7, 4.4, "chuong", [], is_dashed=True); checks += c
    r2_17 = ch17["y0"] - 1.5
    btn17, c = _draw_entity_box(ax, 3.8, r2_17, 6.4, "bai_trac_nghiem", [
        ["PK id · FK chuong_id", "FK bai_giang_id (NULL)", "tieu_de · so_cau", "thoi_gian_phut", "so_lan_toi_da · han_nop"],
    ]); checks += c
    q17, c = _draw_entity_box(ax, 14.6, r2_17, 5.8, "cau_hoi", [
        ["PK id · FK chuong_id", "noi_dung · muc_do", "giai_thich"],
    ]); checks += c

    llb17, c = _draw_entity_box(ax, 3.8, btn17["y0"] - 1.65, 6.6, "luot_lam_bai", [
        ["PK id", "FK bai_trac_nghiem_id", "FK nguoi_dung_id", "lan_thu · bat_dau", "nop_luc · diem · trang_thai"],
    ]); checks += c
    lc17, c = _draw_entity_box(ax, 14.6, q17["y0"] - 2.3, 5.8, "lua_chon", [
        ["PK id · FK cau_hoi_id", "noi_dung", "la_dap_an_dung"],
    ]); checks += c
    ctl17, c = _draw_entity_box(ax, 10.2, min(llb17["y0"], lc17["y0"]) - 1.75, 6.8, "chi_tiet_luot_lam", [
        ["PK id · FK luot_lam_bai_id", "FK cau_hoi_id", "FK lua_chon_id (NULL)", "dung"],
    ]); checks += c
    nd17, c = _draw_entity_box(ax, 3.4, llb17["y0"] - 2.3, 4.6, "nguoi_dung", [], is_dashed=True); checks += c
    ax.set_ylim(min(ctl17["y0"], nd17["y0"]) - 0.35, 17.0)

    _rel_line(ax, (8.0, ch17["y0"]), (5.4, btn17["y1"]), m1="1", lx1=8.2, ly1=ch17["y0"] - 0.35, m2="N", lx2=5.8, ly2=btn17["y1"] + 0.32)
    _rel_line(ax, (10.6, ch17["y0"]), (13.2, q17["y1"]), m1="1", lx1=10.5, ly1=ch17["y0"] - 0.35, m2="N", lx2=12.9, ly2=q17["y1"] + 0.32)
    _rel_line(ax, (3.8, btn17["y0"]), (3.8, llb17["y1"]), m1="1", lx1=4.18, ly1=btn17["y0"] - 0.35, m2="N", lx2=4.18, ly2=llb17["y1"] + 0.35)
    _rel_line(ax, (14.6, q17["y0"]), (14.6, lc17["y1"]), m1="1", lx1=14.98, ly1=q17["y0"] - 0.35, m2="N", lx2=14.98, ly2=lc17["y1"] + 0.35)
    _rel_line(ax, (5.4, llb17["y0"]), (8.6, ctl17["y1"]), m1="1", lx1=5.95, ly1=llb17["y0"] - 0.3, m2="N", lx2=8.1, ly2=ctl17["y1"] + 0.35)
    _rel_line(ax, (14.0, lc17["y0"]), (11.4, ctl17["y1"]), m1="0..1", lx1=13.35, ly1=lc17["y0"] - 0.35, m2="N", lx2=11.95, ly2=ctl17["y1"] + 0.35)
    _rel_line(ax, (2.8, llb17["y0"]), (2.8, nd17["y1"]), m1="N", lx1=3.2, ly1=llb17["y0"] - 0.35, m2="1", lx2=3.15, ly2=nd17["y1"] + 0.35)

    _finalize_tight(fig, "weekly_tuan4_17.png", checks)

    # ---- weekly_tuan4_18: ERD AI gợi ý và cảnh báo ban đầu ----
    fig, ax = plt.subplots(figsize=(12.6, 11.2), dpi=220)
    ax.set_xlim(0, 19.4); ax.set_ylim(-2.0, 15.8); ax.axis("off")
    checks = []

    ai18, c = _draw_entity_box(ax, 9.7, 15.5, 6.4, "mo_hinh_ai", [
        ["PK id", "loai (goi_y / nguy_co)", "phien_ban · thuat_toan", "chi_so (JSON)", "trang_thai · ngay_huan_luyen"],
    ]); checks += c
    r2_18 = ai18["y0"] - 1.7
    gy18, c = _draw_entity_box(ax, 4.4, r2_18, 7.2, "goi_y_hoc_tap", [
        ["PK id · FK nguoi_dung_id", "FK khoa_hoc_id · FK bai_giang_id",
         "FK mo_hinh_id · thu_hang", "ly_do · do_tin_cay · phan_hoi"],
    ]); checks += c
    cb18, c = _draw_entity_box(ax, 15.0, r2_18, 7.4, "canh_bao_nguy_co", [
        ["PK id · FK nguoi_dung_id", "FK khoa_hoc_id · FK mo_hinh_id",
         "FK nguoi_xu_ly_id (NULL)", "muc_do · xac_suat · trang_thai"],
    ]); checks += c

    r3_18 = min(gy18["y0"], cb18["y0"]) - 2.35
    bg18, c = _draw_entity_box(ax, 2.6, r3_18, 4.4, "bai_giang", [], is_dashed=True); checks += c
    nd18, c = _draw_entity_box(ax, 9.7, r3_18, 4.4, "nguoi_dung", [], is_dashed=True); checks += c
    kh18, c = _draw_entity_box(ax, 16.4, r3_18, 4.4, "khoa_hoc", [], is_dashed=True); checks += c
    ax.set_ylim(bg18["y0"] - 0.35, 15.8)

    _rel_line(ax, (8.0, ai18["y0"]), (5.8, gy18["y1"]), m1="1", lx1=8.2, ly1=ai18["y0"] - 0.35, m2="N", lx2=5.4, ly2=gy18["y1"] + 0.35)
    _rel_line(ax, (11.4, ai18["y0"]), (13.6, cb18["y1"]), m1="1", lx1=11.2, ly1=ai18["y0"] - 0.35, m2="N", lx2=14.0, ly2=cb18["y1"] + 0.35)
    _rel_line(ax, (2.6, gy18["y0"]), (2.4, bg18["y1"]), m1="N", lx1=2.95, ly1=gy18["y0"] - 0.38, m2="1", lx2=2.75, ly2=bg18["y1"] + 0.35)
    _rel_line(ax, (5.0, gy18["y0"]), (8.2, nd18["y1"]), m1="N", lx1=4.55, ly1=gy18["y0"] - 0.38, m2="1", lx2=7.75, ly2=nd18["y1"] + 0.35)
    _rel_line(ax, (6.5, gy18["y0"]), (15.0, kh18["y1"]), m1="N", lx1=7.15, ly1=gy18["y0"] - 0.38, m2="1", lx2=14.1, ly2=kh18["y1"] + 0.35)
    _rel_line(ax, (13.4, cb18["y0"]), (10.6, nd18["y1"]), m1="N", lx1=12.9, ly1=cb18["y0"] - 0.38, m2="1", lx2=11.1, ly2=nd18["y1"] + 0.35)
    _rel_line(ax, (15.8, cb18["y0"]), (16.4, kh18["y1"]), m1="N", lx1=15.4, ly1=cb18["y0"] - 0.38, m2="1", lx2=16.75, ly2=kh18["y1"] + 0.35)

    _finalize_tight(fig, "weekly_tuan4_18.png", checks)


# =========================================================================
# 3. SƠ ĐỒ TUẦN TỰ TUẦN 4 (weekly_tuan4_6..13 — CHỮ 13pt, KHÔNG CẮT NÉT ĐỨT)
# =========================================================================

def _render_uml_seq(filename, participants, events):
    """events list:
    ('msg', from_idx, to_idx, text, dashed_bool)
    ('self', idx, text)
    ('block_start', kind, guard_text, left_span_idx, right_span_idx)
    ('block_else', guard_text)
    ('block_end',)
    """
    n_p = len(participants)
    col_step = 4.9 if n_p <= 4 else 4.3
    xs = [2.0 + i * col_step for i in range(n_p)]
    max_x = xs[-1] + 2.4

    # Tính y động từ trên xuống dưới -> KHÔNG BAO GIỜ thừa khoảng trắng dưới đáy!
    y = 0.0
    placed = []
    block_stack = []
    y_cur = 0.0
    for ev in events:
        kind = ev[0]
        if kind == "msg":
            _, f_i, t_i, txt, is_dash = ev
            lines = txt.count("\n") + 1
            step = 1.05 if lines == 1 else 1.32
            y_cur -= step
            placed.append(("msg", y_cur, xs[f_i], xs[t_i], txt, is_dash))
        elif kind == "self":
            _, idx, txt = ev
            y_cur -= 1.25
            placed.append(("self", y_cur, xs[idx], txt))
        elif kind == "block_start":
            _, bkind, guard, li, ri = ev
            y_cur -= 0.72
            block_stack.append({"kind": bkind, "guard": guard, "y_top": y_cur + 0.35,
                                "x0": max(0.25, xs[li] - 1.35), "x1": min(max_x - 0.25, xs[ri] + 1.35), "elses": []})
        elif kind == "block_else":
            _, guard = ev
            y_cur -= 0.85
            block_stack[-1]["elses"].append((y_cur + 0.35, guard))
        elif kind == "block_end":
            y_cur -= 0.45
            blk = block_stack.pop()
            blk["y_bot"] = y_cur + 0.15
            placed.append(("block", blk))

    y_bot = y_cur - 0.35
    y_head_bot = 0.55
    y_head_top = 1.75
    total_h = (y_head_top - y_bot)

    fig_w = max(11.4, max_x * 0.70)
    fig_h = max(7.2, total_h * 0.66)
    fig, ax = plt.subplots(figsize=(fig_w, fig_h), dpi=220)
    ax.set_xlim(0, max_x); ax.set_ylim(y_bot, y_head_top + 0.2); ax.axis("off")

    checks = []
    box_w = min(4.2, col_step - 0.35)
    # Tính khoảng hoạt động (activation bar) cho từng lifeline
    act_ranges = {x: [None, None] for x in xs}
    for item in placed:
        if item[0] == "msg":
            _, yv, x1, x2, _, _ = item
            for xv in (x1, x2):
                lo, hi = act_ranges[xv]
                act_ranges[xv] = [yv if lo is None else min(lo, yv), yv if hi is None else max(hi, yv)]
        elif item[0] == "self":
            _, yv, xv, _ = item
            lo, hi = act_ranges[xv]
            act_ranges[xv] = [yv - 0.25 if lo is None else min(lo, yv - 0.25), yv + 0.25 if hi is None else max(hi, yv + 0.25)]

    for x, name in zip(xs, participants):
        sh = FancyBboxPatch((x - box_w / 2 + 0.07, y_head_bot - 0.07), box_w, y_head_top - y_head_bot,
                            boxstyle="round,pad=0.04,rounding_size=0.14",
                            facecolor="#CBD5E1", edgecolor="none", alpha=0.50, zorder=3)
        ax.add_patch(sh)
        p = FancyBboxPatch((x - box_w / 2, y_head_bot), box_w, y_head_top - y_head_bot,
                           boxstyle="round,pad=0.04,rounding_size=0.14",
                           facecolor="#FFFFFF", edgecolor="#334155", lw=1.35, zorder=4)
        ax.add_patch(p)
        t = ax.text(x, (y_head_bot + y_head_top) / 2, name, ha="center", va="center",
                    fontsize=13.0, fontweight="bold", color="#0F172A", zorder=5)
        checks.append((p, t))
        ax.plot([x, x], [y_bot + 0.15, y_head_bot], linestyle="--", color="#64748B", lw=1.2, zorder=1)
        lo, hi = act_ranges[x]
        if lo is not None and hi is not None:
            bar_y0 = lo - 0.22
            bar_h = max(0.44, (hi + 0.22) - bar_y0)
            act_bar = Rectangle((x - 0.11, bar_y0), 0.22, bar_h,
                                facecolor="#FFFFFF", edgecolor="#475569", lw=1.1, zorder=2)
            ax.add_patch(act_bar)

    for item in placed:
        if item[0] == "block":
            blk = item[1]
            rect = Rectangle((blk["x0"], blk["y_bot"]), blk["x1"] - blk["x0"], blk["y_top"] - blk["y_bot"],
                             facecolor="none", edgecolor="#334155", lw=1.5, zorder=2)
            ax.add_patch(rect)
            tag_w = 1.05
            tag = Polygon([
                (blk["x0"], blk["y_top"]), (blk["x0"] + tag_w, blk["y_top"]),
                (blk["x0"] + tag_w, blk["y_top"] - 0.35), (blk["x0"] + tag_w - 0.22, blk["y_top"] - 0.52),
                (blk["x0"], blk["y_top"] - 0.52),
            ], closed=True, facecolor="#FFFFFF", edgecolor="#334155", lw=1.3, zorder=5)
            ax.add_patch(tag)
            ax.text(blk["x0"] + 0.45, blk["y_top"] - 0.26, blk["kind"], ha="center", va="center",
                    fontsize=13.0, fontweight="bold", color="#0F172A", zorder=6)
            if blk["guard"]:
                ax.text(blk["x0"] + 1.25, blk["y_top"] - 0.26, blk["guard"], ha="left", va="center",
                        fontsize=13.0, color="#0F172A",
                        bbox=dict(boxstyle="round,pad=0.10", facecolor="white", edgecolor="none", alpha=0.98), zorder=6)
            for ey, eguard in blk["elses"]:
                ax.plot([blk["x0"], blk["x1"]], [ey, ey], linestyle="--", color="#334155", lw=1.3, zorder=2)
                if eguard:
                    ax.text(blk["x0"] + 0.25, ey - 0.28, eguard, ha="left", va="center",
                            fontsize=13.0, color="#0F172A",
                            bbox=dict(boxstyle="round,pad=0.10", facecolor="white", edgecolor="none", alpha=0.98), zorder=6)
        elif item[0] == "msg":
            _, yv, x1, x2, txt, is_dash = item
            ls = "--" if is_dash else "-"
            ax.annotate("", xy=(x2, yv), xytext=(x1, yv),
                        arrowprops=dict(arrowstyle="-|>,head_width=0.25,head_length=0.40",
                                        linestyle=ls, color="#0F172A", lw=1.8, shrinkA=0, shrinkB=0), zorder=3)
            mx = (x1 + x2) / 2
            ax.text(mx, yv + 0.22, txt, ha="center", va="bottom", fontsize=13.0, color="#0F172A",
                    linespacing=1.18,
                    bbox=dict(boxstyle="round,pad=0.12", facecolor="white", edgecolor="none", alpha=0.98), zorder=6)
        elif item[0] == "self":
            _, yv, xv, txt = item
            ax.plot([xv, xv + 0.85, xv + 0.85], [yv + 0.25, yv + 0.25, yv - 0.22], color="#0F172A", lw=1.7, zorder=3)
            ax.annotate("", xy=(xv, yv - 0.22), xytext=(xv + 0.85, yv - 0.22),
                        arrowprops=dict(arrowstyle="-|>,head_width=0.24", color="#0F172A", lw=1.7, shrinkA=0, shrinkB=0), zorder=3)
            ax.text(xv + 1.0, yv + 0.02, txt, ha="left", va="center", fontsize=13.0, color="#0F172A",
                    bbox=dict(boxstyle="round,pad=0.12", facecolor="white", edgecolor="none", alpha=0.98), zorder=6)

    _finalize_tight(fig, filename, checks)


def draw_sequence_diagrams():
    # weekly_tuan4_6: Đăng nhập
    _render_uml_seq("weekly_tuan4_6.png", ["Người dùng", "auth_routes", "nguoi_dung_service", "SQL Server"], [
        ("msg", 0, 1, "1: Gửi email, mật khẩu (POST /login)", False),
        ("msg", 1, 2, "2: xac_thuc(email, mat_khau)", False),
        ("msg", 2, 3, "3: SELECT nguoi_dung WHERE email=?", False),
        ("msg", 3, 2, "4: bản ghi người dùng", True),
        ("self", 2, "5: kiểm tra khóa;\nPBKDF2-SHA256"),
        ("block_start", "alt", "[mật khẩu đúng]", 0, 3),
        ("msg", 2, 3, "6: SELECT vai_tro WHERE user_id=?", False),
        ("msg", 3, 2, "7: danh sách vai trò", True),
        ("msg", 2, 1, "8: người dùng + vai trò", True),
        ("self", 1, "9: tạo session,\nnạp vai trò"),
        ("msg", 1, 0, "10: chuyển đến trang chủ", True),
        ("block_else", "[sai mật khẩu]"),
        ("msg", 2, 3, "11: UPDATE so_lan_sai (+1;\nkhóa 15 phút nếu >= 5)", False),
        ("msg", 2, 1, "12: lỗi xác thực", True),
        ("msg", 1, 0, "13: \"Email hoặc mật khẩu không đúng\"", True),
        ("block_end",),
    ])

    # weekly_tuan4_7: Đăng ký mở khóa học
    _render_uml_seq("weekly_tuan4_7.png", ["Người dùng", "khoa_hoc_routes", "khoa_hoc_service", "SQL Server", "Quản trị viên"], [
        ("msg", 0, 1, "1: Gửi form mở khóa (POST /khoa-hoc)", False),
        ("msg", 1, 2, "2: gui_yeu_cau_mo(du_lieu, user_id)", False),
        ("self", 2, "3: kiểm tra hợp lệ,\ntrùng tên"),
        ("msg", 2, 3, "4: INSERT khoa_hoc ('cho_duyet')", False),
        ("msg", 2, 3, "5: INSERT thong_bao cho Admin", False),
        ("msg", 2, 1, "6: mã khóa học", True),
        ("msg", 1, 0, "7: xác nhận đã gửi yêu cầu", True),
        ("msg", 4, 1, "8: Chấp thuận (POST /admin/khoa-hoc/<id>/duyet)", False),
        ("msg", 1, 2, "9: duyet(khoa_hoc_id, admin_id)", False),
        ("msg", 2, 3, "10: BEGIN", False),
        ("block_start", "alt", "[ghi thành công]", 0, 4),
        ("msg", 2, 3, "11: UPDATE khoa_hoc SET 'da_duyet'", False),
        ("msg", 2, 3, "12: INSERT vai_tro ('giang_vien')", False),
        ("msg", 2, 3, "13: INSERT thong_bao; COMMIT", False),
        ("block_else", "[lỗi ghi CSDL]"),
        ("msg", 2, 3, "14: ROLLBACK (giữ chờ duyệt)", False),
        ("block_end",),
        ("msg", 2, 1, "15: kết quả", True),
        ("msg", 1, 4, "16: cập nhật danh sách chờ duyệt", True),
    ])

    # weekly_tuan4_8: Ứng tuyển trợ giảng
    _render_uml_seq("weekly_tuan4_8.png", ["Người dùng", "tro_giang_routes", "tro_giang_service", "SQL Server"], [
        ("msg", 0, 1, "1: Nhấn 'Ứng tuyển trợ giảng'", False),
        ("msg", 1, 2, "2: nop_don(tin_id, user_id, ho_so)", False),
        ("msg", 2, 3, "3: kiểm tra tin còn hạn & chỉ tiêu", False),
        ("msg", 3, 2, "4: kết quả kiểm tra", True),
        ("block_start", "alt", "[đủ điều kiện]", 0, 3),
        ("msg", 2, 3, "5: INSERT don_ung_tuyen ('cho_duyet')", False),
        ("msg", 2, 3, "6: INSERT thong_bao cho GV", False),
        ("msg", 2, 1, "7: đơn đã ghi nhận", True),
        ("msg", 1, 0, "8: xác nhận đã nộp đơn", True),
        ("block_else", "[vi phạm điều kiện]"),
        ("msg", 2, 1, "9: lý do từ chối", True),
        ("msg", 1, 0, "10: thông báo lý do", True),
        ("block_end",),
    ])

    # weekly_tuan4_9: GV xét duyệt đơn
    _render_uml_seq("weekly_tuan4_9.png", ["Giảng viên", "tro_giang_routes", "tro_giang_service", "SQL Server", "Ứng viên"], [
        ("msg", 0, 1, "1: Chấp thuận đơn (POST /chap-thuan)", False),
        ("msg", 1, 2, "2: chap_thuan(don_id, gv_id)", False),
        ("msg", 2, 3, "3: kiểm tra quyền GV & chỉ tiêu", False),
        ("msg", 2, 3, "4: BEGIN", False),
        ("block_start", "alt", "[ghi thành công]", 0, 4),
        ("msg", 2, 3, "5: UPDATE don_ung_tuyen ('chap_thuan')", False),
        ("msg", 2, 3, "6: INSERT vai_tro ('tro_giang')", False),
        ("msg", 2, 3, "7: INSERT thong_bao; COMMIT", False),
        ("msg", 2, 4, "8: thông báo được chấp thuận", True),
        ("block_else", "[lỗi ghi CSDL]"),
        ("msg", 2, 3, "9: ROLLBACK (giữ chờ duyệt)", False),
        ("block_end",),
        ("msg", 2, 1, "10: kết quả", True),
        ("msg", 1, 0, "11: cập nhật danh sách đơn", True),
    ])

    # weekly_tuan4_10: Học bài giảng & ghi nhận tiến độ
    _render_uml_seq("weekly_tuan4_10.png", ["Sinh viên", "hoc_tap_routes", "tien_do_service", "SQL Server"], [
        ("msg", 0, 1, "1: Mở bài giảng (GET /bai-giang/<id>)", False),
        ("msg", 1, 2, "2: kiem_tra_quyen(user_id, khoa_id)", False),
        ("msg", 2, 3, "3: SELECT vai_tro_khoa_hoc", False),
        ("msg", 3, 2, "4: vai trò trong khóa", True),
        ("block_start", "alt", "[đã đăng ký]", 0, 3),
        ("msg", 1, 2, "5: lay_bai_giang(id)", False),
        ("msg", 2, 3, "6: SELECT bai_giang, tai_lieu", False),
        ("msg", 1, 0, "7: hiển thị nội dung bài giảng", True),
        ("block_start", "loop", "[mỗi 30 giây khi đang học]", 0, 3),
        ("msg", 0, 1, "8: gửi mốc thời gian (POST /ghi-nhan)", False),
        ("msg", 1, 2, "9: ghi_nhan(user_id, bai_id, tg)", False),
        ("msg", 2, 3, "10: UPSERT tien_do_hoc_tap (+tg)", False),
        ("block_end",),
        ("msg", 0, 1, "11: đạt ngưỡng hoàn thành bài", False),
        ("msg", 1, 2, "12: danh_dau_hoan_thanh()", False),
        ("msg", 2, 3, "13: UPDATE tien_do ('hoan_thanh')", False),
        ("msg", 1, 0, "14: mở bài kế tiếp", True),
        ("block_else", "[chưa đăng ký]"),
        ("msg", 1, 0, "15: từ chối, hiện nút đăng ký", True),
        ("block_end",),
    ])

    # weekly_tuan4_11: Làm bài trắc nghiệm
    _render_uml_seq("weekly_tuan4_11.png", ["Sinh viên", "trac_nghiem_routes", "trac_nghiem_service", "SQL Server"], [
        ("msg", 0, 1, "1: Chọn bài, nhấn 'Bắt đầu'", False),
        ("msg", 1, 2, "2: bat_dau(user_id, bai_id)", False),
        ("msg", 2, 3, "3: đếm luot_lam_bai, kiểm tra hạn", False),
        ("msg", 3, 2, "4: số lần đã làm", True),
        ("block_start", "alt", "[còn lượt]", 0, 3),
        ("msg", 2, 3, "5: SELECT cau_hoi RANDOM() LIMIT so_cau", False),
        ("msg", 2, 3, "6: INSERT luot_lam_bai ('dang_lam')", False),
        ("msg", 1, 0, "7: hiển thị đề, bắt đầu tính giờ", True),
        ("block_else", "[hết lượt]"),
        ("msg", 1, 0, "8: thông báo hết số lần làm", True),
        ("block_end",),
        ("msg", 0, 1, "9: Nộp bài hoặc hết giờ tự nộp", False),
        ("msg", 1, 2, "10: nop(luot_id, dap_an)", False),
        ("self", 2, "11: chấm điểm tự động"),
        ("msg", 2, 3, "12: INSERT chi_tiet; UPDATE luot", False),
        ("msg", 2, 3, "13: UPSERT tien_do_hoc_tap", False),
        ("msg", 2, 1, "14: kết quả chấm", True),
        ("msg", 1, 0, "15: hiển thị điểm và đáp án", True),
    ])

    # weekly_tuan4_12: AI gợi ý lộ trình
    _render_uml_seq("weekly_tuan4_12.png", ["Sinh viên", "goi_y_routes", "goi_y_service", "SQL Server", "Mô-đun AI"], [
        ("msg", 0, 1, "1: Mở 'Lộ trình học tập của tôi'", False),
        ("msg", 1, 2, "2: lay_goi_y(user_id, khoa_hoc_id)", False),
        ("msg", 2, 3, "3: tổng hợp đặc trưng (điểm, tiến độ)", False),
        ("msg", 3, 2, "4: bộ đặc trưng", True),
        ("msg", 2, 4, "5: recommend(dac_trung), timeout 5s", False),
        ("block_start", "alt", "[AI phản hồi kịp]", 0, 4),
        ("msg", 4, 2, "6: danh sách bài xếp hạng + lý do", True),
        ("msg", 2, 3, "7: INSERT goi_y_hoc_tap", False),
        ("block_else", "[quá thời gian / lỗi]"),
        ("self", 2, "8: dùng lộ trình\nmặc định đề cương"),
        ("block_end",),
        ("msg", 2, 1, "9: danh sách gợi ý", True),
        ("msg", 1, 0, "10: hiển thị gợi ý", True),
        ("msg", 0, 1, "11: Đánh giá 'hữu ích / không'", False),
        ("msg", 1, 2, "12: ghi_phan_hoi(goi_y_id, phan_hoi)", False),
        ("msg", 2, 3, "13: UPDATE goi_y SET phan_hoi", False),
    ])

    # weekly_tuan4_13: AI cảnh báo nguy cơ
    _render_uml_seq("weekly_tuan4_13.png", ["Scheduler", "canh_bao_service", "SQL Server", "Mô-đun AI", "Giảng viên"], [
        ("msg", 0, 1, "1: kích hoạt hằng ngày: chay_du_doan()", False),
        ("msg", 1, 2, "2: tổng hợp đặc trưng theo khóa", False),
        ("msg", 2, 1, "3: bộ đặc trưng", True),
        ("msg", 1, 3, "4: predict_risk(lo), gọi theo lô", False),
        ("block_start", "alt", "[AI phản hồi]", 0, 4),
        ("msg", 3, 1, "5: mức nguy cơ + yếu tố ảnh hưởng", True),
        ("block_start", "loop", "[mỗi SV mức cao]", 0, 4),
        ("msg", 1, 2, "6: INSERT canh_bao_nguy_co", False),
        ("msg", 1, 2, "7: INSERT thong_bao cho GV/TG", False),
        ("block_end",),
        ("block_else", "[AI lỗi]"),
        ("self", 1, "8: ghi nhật ký,\nthử lại chu kỳ sau"),
        ("block_end",),
        ("msg", 4, 1, "9: Mở DS cảnh báo (GET /canh-bao)", False),
        ("msg", 1, 2, "10: SELECT canh_bao_nguy_co phụ trách", False),
        ("msg", 1, 4, "11: hiển thị chi tiết & yếu tố", True),
        ("msg", 4, 1, "12: đánh dấu 'đang theo dõi/đã xử lý'", False),
        ("msg", 1, 2, "13: UPDATE canh_bao_nguy_co", False),
    ])


# =========================================================================
# 4. SƠ ĐỒ HOẠT ĐỘNG (ACTIVITY DIAGRAMS - weekly_tuan4_19..21)
# =========================================================================

def _act_box(ax, cx, cy, w, h, text, fs=13.0):
    sh = FancyBboxPatch((cx - w / 2 + 0.07, cy - h / 2 - 0.07), w, h,
                        boxstyle="round,pad=0.04,rounding_size=0.22",
                        facecolor="#CBD5E1", edgecolor="none", alpha=0.50, zorder=2)
    ax.add_patch(sh)
    p = FancyBboxPatch((cx - w / 2, cy - h / 2), w, h,
                       boxstyle="round,pad=0.04,rounding_size=0.22",
                       facecolor="#FFFFFF", edgecolor="#334155", lw=1.35, zorder=3)
    ax.add_patch(p)
    t = ax.text(cx, cy, text, ha="center", va="center", fontsize=fs, color="#0F172A", linespacing=1.2, zorder=4)
    return (p, t)


def _act_diamond(ax, cx, cy, w, h, text, fs=13.0):
    pts_sh = [(cx + 0.07, cy + h / 2 - 0.07), (cx + w / 2 + 0.07, cy - 0.07),
              (cx + 0.07, cy - h / 2 - 0.07), (cx - w / 2 + 0.07, cy - 0.07)]
    ax.add_patch(Polygon(pts_sh, closed=True, facecolor="#CBD5E1", edgecolor="none", alpha=0.50, zorder=2))
    pts = [(cx, cy + h / 2), (cx + w / 2, cy), (cx, cy - h / 2), (cx - w / 2, cy)]
    poly = Polygon(pts, closed=True, facecolor="#FFFFFF", edgecolor="#334155", lw=1.35, zorder=3)
    ax.add_patch(poly)
    t = ax.text(cx, cy, text, ha="center", va="center", fontsize=fs, color="#0F172A", fontweight="bold", zorder=4)
    return (poly, t)


def _act_end(ax, cx, cy, r=0.30):
    ax.add_patch(Circle((cx, cy), r, facecolor="white", edgecolor="#0F172A", lw=1.8, zorder=3))
    ax.add_patch(Circle((cx, cy), r * 0.56, facecolor="#0F172A", edgecolor="#0F172A", zorder=4))


def _act_arrow(ax, pts, label="", lx=None, ly=None, ha="center", va="center", fs=13.0):
    if len(pts) > 2:
        ax.plot([p[0] for p in pts[:-1]], [p[1] for p in pts[:-1]], color="#0F172A", lw=1.6, zorder=2)
    ax.annotate("", xy=pts[-1], xytext=pts[-2],
                arrowprops=dict(arrowstyle="-|>,head_width=0.25,head_length=0.40", color="#0F172A", lw=1.6, shrinkA=0, shrinkB=0), zorder=2)
    if label and lx is not None:
        ax.text(lx, ly, label, ha=ha, va=va, fontsize=fs, style="italic", color="#0F172A", zorder=6)


def draw_activity_diagrams():
    # ---- weekly_tuan4_19: Mở khóa học và duyệt quản trị ----
    fig, ax = plt.subplots(figsize=(12.2, 13.6), dpi=220)
    ax.set_xlim(0, 18.0); ax.set_ylim(0, 19.6); ax.axis("off")
    checks = []
    # Swimlanes
    cols = [(0.1, 5.9, "Người dùng"), (6.0, 5.9, "Hệ thống"), (11.9, 6.0, "Quản trị viên")]
    for sx, sw, cname in cols:
        ax.add_patch(Rectangle((sx, 0.2), sw, 19.2, facecolor="none", edgecolor="#0F172A", lw=1.6, zorder=1))
        ax.add_patch(Rectangle((sx, 18.45), sw, 0.95, facecolor="#FFFFFF", edgecolor="#334155", lw=1.5, zorder=2))
        ax.text(sx + sw / 2, 18.92, cname, ha="center", va="center", fontsize=13.5, fontweight="bold", color="#0F172A", zorder=3)

    ax.add_patch(Circle((3.05, 17.8), 0.28, facecolor="#0F172A", zorder=3))
    checks.append(_act_box(ax, 3.05, 16.4, 5.1, 1.05, "Chọn 'Đăng ký mở khóa học'"))
    checks.append(_act_box(ax, 3.05, 14.3, 5.1, 1.05, "Nhập thông tin & gửi yêu cầu"))
    checks.append(_act_diamond(ax, 8.95, 14.3, 2.7, 1.4, "Hợp lệ?"))
    checks.append(_act_box(ax, 3.05, 11.8, 5.1, 1.1, "Hiển thị lỗi,\nyêu cầu nhập lại"))
    checks.append(_act_box(ax, 8.95, 11.8, 5.1, 1.1, "Lưu 'Chờ duyệt',\nthông báo Quản trị viên"))
    checks.append(_act_box(ax, 14.9, 9.7, 5.1, 1.05, "Xem xét yêu cầu mở khóa"))
    checks.append(_act_diamond(ax, 14.9, 7.5, 2.9, 1.45, "Chấp\nthuận?"))
    checks.append(_act_box(ax, 14.9, 5.0, 5.1, 1.05, "Nhập lý do từ chối"))
    checks.append(_act_box(ax, 8.95, 7.5, 5.1, 1.2, "Cập nhật 'Đã duyệt' & gán\nvai trò GV (transaction)"))
    checks.append(_act_box(ax, 8.95, 5.0, 5.1, 1.05, "Cập nhật 'Từ chối' kèm lý do"))
    checks.append(_act_box(ax, 8.95, 2.7, 5.1, 1.05, "Thông báo kết quả cho ND"))
    checks.append(_act_box(ax, 3.05, 2.7, 5.1, 1.05, "Nhận kết quả"))
    _act_end(ax, 3.05, 1.15)

    _act_arrow(ax, [(3.05, 17.52), (3.05, 16.95)])
    _act_arrow(ax, [(3.05, 15.85), (3.05, 14.85)])
    _act_arrow(ax, [(5.6, 14.3), (7.6, 14.3)])
    _act_arrow(ax, [(8.95, 13.6), (8.95, 12.35)], "Có", lx=9.25, ly=13.0, ha="left")
    _act_arrow(ax, [(7.6, 14.3), (6.1, 14.3), (6.1, 11.8), (5.6, 11.8)], "Không", lx=6.35, ly=13.5, ha="left")
    _act_arrow(ax, [(3.05, 12.35), (3.05, 13.75)])
    _act_arrow(ax, [(11.5, 11.8), (14.9, 11.8), (14.9, 10.25)])
    _act_arrow(ax, [(14.9, 9.15), (14.9, 8.22)])
    _act_arrow(ax, [(13.45, 7.5), (11.5, 7.5)], "Có", lx=12.45, ly=7.85, va="bottom")
    _act_arrow(ax, [(14.9, 6.78), (14.9, 5.55)], "Không", lx=15.2, ly=6.15, ha="left")
    _act_arrow(ax, [(12.35, 5.0), (11.5, 5.0)])
    _act_arrow(ax, [(8.95, 6.9), (8.95, 6.2), (11.75, 6.2), (11.75, 2.7), (11.5, 2.7)])
    _act_arrow(ax, [(8.95, 4.45), (8.95, 3.25)])
    _act_arrow(ax, [(6.4, 2.7), (5.6, 2.7)])
    _act_arrow(ax, [(3.05, 2.15), (3.05, 1.48)])

    _finalize_tight(fig, "weekly_tuan4_19.png", checks)

    # ---- weekly_tuan4_20: Tuyển & ứng tuyển trợ giảng ----
    fig, ax = plt.subplots(figsize=(12.2, 13.6), dpi=220)
    ax.set_xlim(0, 18.0); ax.set_ylim(0, 19.6); ax.axis("off")
    checks = []
    cols20 = [(0.1, 5.9, "Giảng viên"), (6.0, 5.9, "Hệ thống"), (11.9, 6.0, "Người dùng")]
    for sx, sw, cname in cols20:
        ax.add_patch(Rectangle((sx, 0.2), sw, 19.2, facecolor="none", edgecolor="#0F172A", lw=1.6, zorder=1))
        ax.add_patch(Rectangle((sx, 18.45), sw, 0.95, facecolor="#FFFFFF", edgecolor="#334155", lw=1.5, zorder=2))
        ax.text(sx + sw / 2, 18.92, cname, ha="center", va="center", fontsize=13.5, fontweight="bold", color="#0F172A", zorder=3)

    ax.add_patch(Circle((3.05, 17.8), 0.28, facecolor="#0F172A", zorder=3))
    checks.append(_act_box(ax, 3.05, 16.3, 5.1, 1.2, "Đăng tin tuyển trợ giảng\n(số lượng, nhiệm vụ, hạn)"))
    checks.append(_act_box(ax, 8.95, 16.3, 5.2, 1.2, "Đăng tin trạng thái\n'Đang tuyển'"))
    checks.append(_act_box(ax, 14.9, 14.2, 5.1, 1.15, "Xem tin, nhấn 'Ứng tuyển'\n& gửi biểu mẫu"))
    checks.append(_act_diamond(ax, 8.95, 12.1, 2.7, 1.45, "Đủ điều\nkiện?"))
    checks.append(_act_box(ax, 14.9, 12.1, 5.1, 1.05, "Nhận thông báo lý do từ chối"))
    _act_end(ax, 14.9, 10.4)
    checks.append(_act_box(ax, 8.95, 9.5, 5.1, 1.1, "Lưu đơn 'Chờ duyệt',\nthông báo Giảng viên"))
    checks.append(_act_box(ax, 3.05, 9.5, 5.1, 1.0, "Xem hồ sơ ứng viên"))
    checks.append(_act_diamond(ax, 3.05, 7.2, 2.8, 1.4, "Chấp\nthuận?"))
    checks.append(_act_box(ax, 8.95, 7.2, 5.1, 1.25, "Gán vai trò Trợ giảng,\ngiảm chỉ tiêu (transaction)"))
    checks.append(_act_box(ax, 3.05, 4.7, 5.1, 1.0, "Nhập lý do từ chối"))
    checks.append(_act_box(ax, 8.95, 4.7, 5.2, 1.15, "Cập nhật đơn 'Từ chối'\nkèm lý do"))
    checks.append(_act_box(ax, 8.95, 2.6, 5.1, 1.05, "Thông báo kết quả ứng viên"))
    checks.append(_act_box(ax, 14.9, 2.6, 5.1, 1.05, "Nhận kết quả (TG/Từ chối)"))
    _act_end(ax, 14.9, 1.05)

    _act_arrow(ax, [(3.05, 17.52), (3.05, 16.92)])
    _act_arrow(ax, [(5.6, 16.3), (6.4, 16.3)])
    _act_arrow(ax, [(11.5, 16.3), (14.9, 16.3), (14.9, 14.8)])
    _act_arrow(ax, [(12.35, 14.2), (8.95, 14.2), (8.95, 12.82)])
    _act_arrow(ax, [(10.3, 12.1), (12.35, 12.1)], "Không", lx=11.3, ly=12.45, va="bottom")
    _act_arrow(ax, [(14.9, 11.55), (14.9, 10.72)])
    _act_arrow(ax, [(8.95, 11.38), (8.95, 10.05)], "Có", lx=9.25, ly=10.75, ha="left")
    _act_arrow(ax, [(6.4, 9.5), (5.6, 9.5)])
    _act_arrow(ax, [(3.05, 9.0), (3.05, 7.9)])
    _act_arrow(ax, [(4.45, 7.2), (6.4, 7.2)], "Có", lx=5.4, ly=7.55, va="bottom")
    _act_arrow(ax, [(3.05, 6.5), (3.05, 5.2)], "Không", lx=3.35, ly=5.85, ha="left")
    _act_arrow(ax, [(5.6, 4.7), (6.4, 4.7)])
    _act_arrow(ax, [(8.95, 6.55), (8.95, 5.8), (11.75, 5.8), (11.75, 2.6), (11.5, 2.6)])
    _act_arrow(ax, [(8.95, 4.15), (8.95, 3.15)])
    _act_arrow(ax, [(11.5, 2.6), (12.35, 2.6)])
    _act_arrow(ax, [(14.9, 2.05), (14.9, 1.38)])

    _finalize_tight(fig, "weekly_tuan4_20.png", checks)

    # ---- weekly_tuan4_21: Làm bài trắc nghiệm và chấm điểm ----
    fig, ax = plt.subplots(figsize=(11.4, 13.4), dpi=220)
    ax.set_xlim(0, 16.4); ax.set_ylim(0, 19.2); ax.axis("off")
    checks = []
    cols21 = [(0.1, 8.0, "Sinh viên"), (8.1, 8.2, "Hệ thống")]
    for sx, sw, cname in cols21:
        ax.add_patch(Rectangle((sx, 0.2), sw, 18.8, facecolor="none", edgecolor="#0F172A", lw=1.6, zorder=1))
        ax.add_patch(Rectangle((sx, 18.05), sw, 0.95, facecolor="#E2E8F0", edgecolor="#0F172A", lw=1.6, zorder=2))
        ax.text(sx + sw / 2, 18.52, cname, ha="center", va="center", fontsize=13.5, fontweight="bold", color="#0F172A", zorder=3)

    ax.add_patch(Circle((4.1, 17.4), 0.28, facecolor="#0F172A", zorder=3))
    checks.append(_act_box(ax, 4.1, 16.0, 6.4, 1.05, "Chọn bài trắc nghiệm, nhấn 'Bắt đầu'"))
    checks.append(_act_box(ax, 12.2, 14.3, 6.4, 1.05, "Kiểm tra số lần làm và hạn nộp"))
    checks.append(_act_diamond(ax, 12.2, 12.2, 3.0, 1.45, "Còn lượt\nlàm?"))
    checks.append(_act_box(ax, 4.1, 12.2, 6.2, 1.05, "Nhận thông báo hết lượt làm"))
    _act_end(ax, 4.1, 10.75)
    checks.append(_act_box(ax, 12.2, 10.0, 6.6, 1.05, "Tạo đề từ ngân hàng câu hỏi, tính giờ"))
    checks.append(_act_box(ax, 4.1, 8.2, 6.0, 1.0, "Làm bài, chọn đáp án"))
    checks.append(_act_diamond(ax, 12.2, 6.5, 3.2, 1.5, "Đã nộp /\nhết giờ?"))
    checks.append(_act_box(ax, 12.2, 4.2, 6.4, 1.05, "Chấm điểm tự động và lưu kết quả"))
    checks.append(_act_box(ax, 12.2, 2.2, 6.4, 1.05, "Cập nhật tiến độ học tập"))
    checks.append(_act_box(ax, 4.1, 2.2, 6.2, 1.05, "Xem điểm, câu đúng/sai và đáp án"))
    _act_end(ax, 4.1, 0.8)

    _act_arrow(ax, [(4.1, 17.12), (4.1, 16.55)])
    _act_arrow(ax, [(7.3, 16.0), (12.2, 16.0), (12.2, 14.85)])
    _act_arrow(ax, [(12.2, 13.75), (12.2, 12.92)])
    _act_arrow(ax, [(10.7, 12.2), (7.2, 12.2)], "Không", lx=8.95, ly=12.55, va="bottom")
    _act_arrow(ax, [(4.1, 11.65), (4.1, 11.08)])
    _act_arrow(ax, [(12.2, 11.48), (12.2, 10.55)], "Có", lx=12.5, ly=11.0, ha="left")
    _act_arrow(ax, [(8.9, 10.0), (4.1, 10.0), (4.1, 8.7)])
    _act_arrow(ax, [(7.1, 8.2), (12.2, 8.2), (12.2, 7.25)])
    _act_arrow(ax, [(10.6, 6.5), (9.5, 6.5), (9.5, 8.2), (7.1, 8.2)], "Chưa", lx=9.25, ly=7.35, ha="right")
    _act_arrow(ax, [(12.2, 5.75), (12.2, 4.75)], "Rồi", lx=12.5, ly=5.25, ha="left")
    _act_arrow(ax, [(12.2, 3.65), (12.2, 2.75)])
    _act_arrow(ax, [(9.0, 2.2), (7.2, 2.2)])
    _act_arrow(ax, [(4.1, 1.65), (4.1, 1.12)])

    _finalize_tight(fig, "weekly_tuan4_21.png", checks)


def generate_week4_all():
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    draw_class_diagrams()
    draw_erd_diagrams()
    draw_sequence_diagrams()
    draw_activity_diagrams()
    print("WEEK4_UML_DONE: 20 figures regenerated with fs>=13 & tight bbox.")


if __name__ == "__main__":
    generate_week4_all()
