"""Charts for the ratio tables. One fixed colour per company, light surface only."""
from __future__ import annotations

import math

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.ticker import FuncFormatter, MaxNLocator  # noqa: E402

SURFACE = "#fcfcfb"
INK = "#0b0b0b"
INK_2 = "#52514e"
MUTED = "#898781"
GRID = "#e1e0d9"
AXIS = "#c3c2b7"

# First three categorical slots: validated for all pairs (blue, orange, aqua).
SLOTS = ["#2a78d6", "#eb6834", "#1baf7a"]
KNOWN = {"MWG": SLOTS[0], "FRT": SLOTS[1], "PNJ": SLOTS[2]}


def company_colors(companies) -> dict[str, str]:
    """Colour follows the company, not its position. Known tickers keep their colour."""
    names = sorted(set(companies))
    if len(names) > len(SLOTS):
        raise ValueError(f"Tối đa {len(SLOTS)} công ty trên một biểu đồ (bảng màu chỉ kiểm chứng 3 màu cho mọi cặp)")
    colors = {c: KNOWN[c] for c in names if c in KNOWN}
    free = [s for s in SLOTS if s not in colors.values()]
    for c in names:
        if c not in colors:
            colors[c] = free.pop(0)
    return colors


SCALE = {"pct": 100.0, "x": 1.0, "days": 1.0}


def _fmt(kind: str, decimals: int):
    if kind == "pct":
        return lambda v, _: f"{v * 100:.{decimals}f}%"
    if kind == "x":
        return lambda v, _: f"{v:.{decimals}f}x"
    return lambda v, _: f"{v:.{decimals}f}"


def _format_yaxis(ax, kind: str) -> None:
    """Round tick values, with just enough decimals that no two tick labels read the same."""
    ax.yaxis.set_major_locator(MaxNLocator(nbins=5, steps=[1, 2, 5, 10]))
    ticks = ax.get_yticks()
    step = float(np.min(np.diff(ticks))) * SCALE[kind] if len(ticks) > 1 else 1.0
    decimals = 0 if step >= 1 - 1e-9 else min(3, math.ceil(-math.log10(step) - 1e-9))
    ax.yaxis.set_major_formatter(FuncFormatter(_fmt(kind, decimals)))


def _style(ax) -> None:
    ax.set_facecolor(SURFACE)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(AXIS)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(colors=MUTED, labelsize=8, length=0)


def _draw(ax, df, metric, kind, colors) -> dict:
    """Plot one line per company. Returns {company: (last_x, last_y)}; empty if nothing to draw."""
    ends = {}
    for company, color in colors.items():
        sub = df[df["company"] == company].dropna(subset=[metric])
        if sub.empty:
            continue
        ax.plot(
            sub["year"], sub[metric], color=color, linewidth=2, marker="o", markersize=6,
            markeredgecolor=SURFACE, markeredgewidth=1.5, label=company,
        )
        ends[company] = (sub["year"].iloc[-1], sub[metric].iloc[-1])
    if ends:
        ax.set_xticks(sorted(df.dropna(subset=[metric])["year"].unique()))
        ax.margins(x=0.14)
        _style(ax)
        _format_yaxis(ax, kind)
    return ends


def _label_ends(ax, ends: dict, gap_pt: float = 11.0) -> None:
    """Direct labels at the line ends, nudged apart so close lines never print over each other.

    Call after the layout is final (after tight_layout) so axis height is known.
    """
    lo, hi = ax.get_ylim()
    height_pt = ax.get_window_extent().height * 72.0 / ax.figure.dpi
    items = sorted(((y - lo) / (hi - lo) * height_pt, name, x, y) for name, (x, y) in ends.items())
    last = None
    for pos, name, x, y in items:
        adj = pos if last is None or pos >= last + gap_pt else last + gap_pt
        last = adj
        ax.annotate(name, (x, y), xytext=(8, adj - pos), textcoords="offset points",
                    va="center", fontsize=8, color=INK_2)


def line_chart(df, metric: str, title: str, path, kind: str = "pct") -> bool:
    """One metric, one line per company. Returns False (and writes nothing) if there is no data."""
    colors = company_colors(df["company"])
    fig, ax = plt.subplots(figsize=(7, 4.2), dpi=160, facecolor=SURFACE)
    ends = _draw(ax, df, metric, kind, colors)
    if not ends:
        plt.close(fig)
        return False
    ax.set_title(title, loc="left", fontsize=12, color=INK, fontweight="bold")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.1), ncol=len(colors), frameon=False,
              labelcolor=INK_2, fontsize=9)
    fig.tight_layout()
    _label_ends(ax, ends)
    fig.savefig(path, facecolor=SURFACE)
    plt.close(fig)
    return True


PANELS = [
    ("roe_direct", "ROE", "pct"),
    ("net_margin_parent", "Biên lợi nhuận ròng (công ty mẹ)", "pct"),
    ("asset_turnover", "Vòng quay tổng tài sản", "x"),
    ("equity_multiplier", "Đòn bẩy tài chính (tài sản / vốn chủ sở hữu)", "x"),
]


def dupont_panel(dup, path) -> bool:
    """2x2 small multiples: ROE and its three DuPont factors, same colours throughout."""
    colors = company_colors(dup["company"])
    fig, axes = plt.subplots(2, 2, figsize=(9, 6.2), dpi=160, facecolor=SURFACE)
    drawn = []
    for ax, (metric, title, kind) in zip(axes.flat, PANELS):
        ends = _draw(ax, dup, metric, kind, colors)
        ax.set_title(title, loc="left", fontsize=10, color=INK, fontweight="bold")
        if ends:
            drawn.append((ax, ends))
    if not drawn:
        plt.close(fig)
        return False
    handles = [plt.Line2D([0], [0], color=c, linewidth=2, marker="o", markersize=6, markeredgecolor=SURFACE)
               for c in colors.values()]
    fig.legend(handles, list(colors), loc="lower center", ncol=len(colors), frameon=False,
               labelcolor=INK_2, fontsize=9)
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    for ax, ends in drawn:
        _label_ends(ax, ends)
    fig.savefig(path, facecolor=SURFACE)
    plt.close(fig)
    return True
