# -*- coding: utf-8 -*-
"""Render dark-theme (VS Code Dark+ style) code screenshots from real repo files."""
from pathlib import Path
import re
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch

ROOT = Path(__file__).resolve().parent.parent
FIG_DIR = ROOT / "docs" / "datn_figures"

plt.rcParams["font.family"] = ["Consolas", "DejaVu Sans Mono", "Courier New"]

KEYWORDS = {
    "def", "return", "if", "elif", "else", "for", "in", "while", "not", "and", "or",
    "try", "except", "continue", "break", "True", "False", "None", "import", "from",
}


def _tokenize_line(line: str):
    """Simple Python syntax highlighter (print-friendly dark ink on white)."""
    stripped = line.lstrip()
    if stripped.startswith("#"):
        return [(line, "#475569")]

    segments = []
    pos = 0
    pattern = re.compile(r'("[^"]*"|\'[^\']*\'|\b\d+(?:\.\d+)?\b|\b[A-Za-z_][A-Za-z0-9_]*\b|#.*$)')
    for m in pattern.finditer(line):
        if m.start() > pos:
            segments.append((line[pos:m.start()], "#0F172A"))
        tok = m.group(0)
        if tok.startswith("#"):
            segments.append((tok, "#475569"))
        elif tok.startswith('"') or tok.startswith("'"):
            segments.append((tok, "#9A3412"))
        elif tok[0].isdigit():
            segments.append((tok, "#0F766E"))
        elif tok in KEYWORDS:
            segments.append((tok, "#1D4ED8"))
        else:
            segments.append((tok, "#0F172A"))
        pos = m.end()
    if pos < len(line):
        segments.append((line[pos:], "#0F172A"))
    return segments if segments else [(line, "#0F172A")]


def render_code_image(src_rel: str, start_line: int, end_line: int, out_name: str, title_note: str):
    src_path = ROOT / src_rel
    all_lines = src_path.read_text(encoding="utf-8").splitlines()
    snippet = all_lines[start_line - 1 : end_line]

    max_len = max(len(l) for l in snippet)
    n_lines = len(snippet)

    fig_w = max(11.5, min(14.5, max_len * 0.115 + 1.8))
    fig_h = max(4.2, n_lines * 0.34 + 1.15)

    fig, ax = plt.subplots(figsize=(fig_w, fig_h), dpi=220)
    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#FFFFFF")
    ax.set_xlim(0, 100)
    ax.set_ylim(0, n_lines + 2.4)
    ax.axis("off")

    # Outer clean border + light title bar
    outer = FancyBboxPatch(
        (0.2, 0.2), 99.6, n_lines + 2.0,
        boxstyle="round,pad=0.05,rounding_size=0.35",
        facecolor="#FFFFFF", edgecolor="#CBD5E1", lw=1.2, zorder=1,
    )
    ax.add_patch(outer)
    hdr = FancyBboxPatch(
        (0.4, n_lines + 0.8), 99.2, 1.35,
        boxstyle="round,pad=0.05,rounding_size=0.30",
        facecolor="#F1F5F9", edgecolor="#CBD5E1", lw=1.0, zorder=2,
    )
    ax.add_patch(hdr)
    for idx, col in enumerate(["#EF4444", "#F59E0B", "#10B981"]):
        ax.scatter([2.2 + idx * 1.9], [n_lines + 1.48], s=75, color=col, zorder=3)

    ax.text(
        8.2, n_lines + 1.48,
        f"{src_rel}  (Dòng {start_line}–{end_line}) — {title_note}",
        ha="left", va="center", fontsize=12.0, fontweight="bold", color="#0F172A", zorder=3,
    )

    # Render line numbers first, then measure exact advance per token
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    inv = ax.transData.inverted()

    for i, raw in enumerate(snippet):
        y = n_lines - i - 0.1
        ln_num = start_line + i
        ax.text(4.2, y, f"{ln_num:4d}", ha="right", va="center", fontsize=11.5, color="#64748B", zorder=3)
        x_cur = 5.6
        for seg, col in _tokenize_line(raw):
            if not seg:
                continue
            t_obj = ax.text(x_cur, y, seg, ha="left", va="center", fontsize=11.8, color=col, zorder=3)
            bb = t_obj.get_window_extent(renderer=renderer)
            p0 = inv.transform((bb.x0, bb.y0))
            p1 = inv.transform((bb.x1, bb.y1))
            w_data = max(0.0, p1[0] - p0[0])
            # Preserve trailing spaces if any
            trailing = len(seg) - len(seg.rstrip(" "))
            leading = len(seg) - len(seg.lstrip(" "))
            if seg.strip() == "":
                w_data = len(seg) * 0.72
            else:
                w_data += (trailing + leading * 0.15) * 0.68
            x_cur += w_data

    plt.tight_layout(pad=0.25)
    out_path = FIG_DIR / out_name
    fig.savefig(out_path, dpi=220, facecolor="#FFFFFF", bbox_inches="tight", pad_inches=0.14)
    plt.close(fig)
    print(f"[OK] Generated {out_path}")


def main():
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    render_code_image(
        "services/learning_ecosystem.py", 1435, 1455,
        "code_algo_priority.png", "Tính điểm ưu tiên Priority_Score",
    )
    render_code_image(
        "services/learning_ecosystem.py", 1476, 1494,
        "code_algo_topo.png", "Sắp xếp Topo (Kahn) xây dựng lộ trình",
    )
    render_code_image(
        "services/ai_personalization.py", 458, 477,
        "code_algo_risk.png", "Tính điểm rủi ro Risk Score (f1, f2, f3)",
    )
    render_code_image(
        "services/ai_personalization.py", 695, 725,
        "code_algo_hybrid.png", "Điều phối AI Hybrid & Fallback nội bộ",
    )


if __name__ == "__main__":
    main()
