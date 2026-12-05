"""Redraw the FlexSim dashboards of scenarios C00-C05 with English labels.

The original FlexSim screenshots are Portuguese and are kept untouched in
dashboards/original_pt/. This script redraws the same widgets from the values
read off those screenshots (bars: +/- 0.1 percentage point; busy minutes
derived as percentage x elapsed time, see README.md).

Run from kitchen-production-planning/simulation-results/:  python -I make_dashboards_en.py
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpecFromSubplotSpec

OUT = Path(__file__).resolve().parent / "dashboards"

BLUE, GRAY, IDLE = "#1f77b4", "#808080", "#cdf3f5"
RED, GREEN = "#d62728", "#cfe8cf"

# makespan (min), clock, throughput, then busy minutes as (processing, setup)
SCEN = {
    "C00_base_initial_version": dict(
        code="C00 - Base", clock="Day 1, 14:44:12", M=524.2, thr=4257.90,
        busy={"Rice pot": (120, 90), "Beans pot": (180, 60), "Chicken oven": (240, 180),
              "Salad cutting": (40, 0), "Sorting": (111.6, 0), "Chicken pot": (160, 120),
              "Salad washing": (40, 0)},
        tray=[79.61, 58.92, 54.21, 86.40], stay=[98.90, 66.50, 39.32, 10.95],
        wip=[76.86, 53.62, 12.95, 51.95]),
    "C02_beans_before_rice_with_setup": dict(
        code="C02 - Beans before rice, with setup", clock="Day 1, 14:44:21", M=524.4, thr=4256.6,
        busy={"Rice pot": (71.3, 178.1), "Beans pot": (180, 60), "Chicken oven": (240, 180),
              "Salad cutting": (40, 0), "Sorting": (111.6, 0), "Chicken pot": (160, 120),
              "Salad washing": (40, 0)},
        tray=[67.8, 68.1, 44.9, 86.4], stay=[98.9, 66.5, 19.4, 7.3],
        wip=[52.4, 67.1, 8.6, 49.4]),
    "C03a_no_setup": dict(
        code="C03a - No setup", clock="Day 1, 13:58:48", M=478.8, thr=4661.6,
        busy={"Rice pot": (120, 0), "Beans pot": (180, 0), "Chicken oven": (240, 0),
              "Salad cutting": (40, 0), "Sorting": (111.6, 0), "Chicken pot": (160, 0),
              "Salad washing": (40, 0)},
        tray=[83.9, 60.5, 67.3, 85.1], stay=[56.5, 38.0, 137.2, 13.2],
        wip=[83.6, 57.9, 17.1, 51.3]),
    "C04_no_setup_beans_before_rice": dict(
        code="C04 - No setup, beans before rice", clock="Day 1, 13:09:17", M=429.3, thr=5199.4,
        busy={"Rice pot": (159.3, 0), "Beans pot": (180, 0), "Chicken oven": (240, 0),
              "Salad cutting": (40, 0), "Sorting": (111.6, 0), "Chicken pot": (160, 0),
              "Salad washing": (40, 0)},
        tray=[67.6, 67.4, 63.5, 83.4], stay=[56.5, 38.0, 90.7, 10.2],
        wip=[52.9, 64.5, 14.8, 46.8]),
    "C05_protein_process_minus50": dict(
        code="C05 - Protein process time -50%", clock="Day 1, 14:25:03", M=505.1, thr=4419.3,
        busy={"Rice pot": (120, 90), "Beans pot": (180, 60), "Chicken oven": (120, 180),
              "Salad cutting": (40, 0), "Sorting": (111.6, 0), "Chicken pot": (80, 120),
              "Salad washing": (40, 0)},
        tray=[78.8, 57.4, 65.0, 85.9], stay=[70.7, 47.5, 120.6, 13.6],
        wip=[78.1, 54.1, 16.8, 53.0]),
}


def panel(ax, title, pad=6):
    ax.set_title(title, fontsize=12, loc="left", pad=pad)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.tick_params(labelsize=8)


def stacked(ax, names, parts, colors, labels, xmax=100, show=None):
    y = list(range(len(names)))[::-1]
    left = [0] * len(names)
    for part, col, lab in zip(parts, colors, labels):
        ax.barh(y, part, left=left, color=col, label=lab, height=0.6)
        left = [a + b for a, b in zip(left, part)]
    ax.set_yticks(y)
    ax.set_yticklabels(names, fontsize=9)
    ax.set_xlim(0, xmax)
    ax.xaxis.set_major_formatter(lambda v, _: f"{v:.0f}%")
    if show:
        for yi, t in zip(y, show):
            ax.text(xmax * 1.01, yi, t, va="center", fontsize=9)
    ax.legend(fontsize=8, ncol=3, frameon=False, loc="lower left",
              bbox_to_anchor=(0, 1.0), borderaxespad=0.1)


def hbars(ax, names, vals):
    y = list(range(len(names)))[::-1]
    ax.barh(y, vals, color=BLUE, height=0.6)
    ax.set_yticks(y)
    ax.set_yticklabels(names, fontsize=9)
    for yi, v in zip(y, vals):
        ax.text(v + max(vals) * 0.01, yi, f"{v:.2f}", va="center", fontsize=9)
    ax.set_xlim(0, max(vals) * 1.15)


def draw(stem, d):
    fig = plt.figure(figsize=(9.6, 9.0), dpi=110, facecolor="#f2f2f2")
    gs = fig.add_gridspec(3, 2, hspace=0.62, wspace=0.55, left=0.19, right=0.93, top=0.93, bottom=0.05)
    M = d["M"]

    # top-left: clock + throughput
    sub = GridSpecFromSubplotSpec(2, 1, subplot_spec=gs[0, 0], height_ratios=[0.8, 1.2], hspace=0.9)
    axc = fig.add_subplot(sub[0])
    axc.axis("off")
    axc.text(0.0, 1.35, d["code"], fontsize=10, color="#444444", va="center", wrap=True)
    axc.text(0.0, 0.45, d["clock"], fontsize=15, fontweight="bold", va="center")
    axt = fig.add_subplot(sub[1])
    panel(axt, "Meal throughput")
    axt.barh([0], [d["thr"]], color=BLUE, height=0.5)
    axt.set_yticks([])
    axt.set_xlim(0, 6000)
    axt.text(d["thr"] + 100, 0, f"{d['thr']:.1f}", va="center", fontsize=9)

    def pct(names):
        proc = [d["busy"][n][0] / M * 100 for n in names]
        setup = [d["busy"][n][1] / M * 100 for n in names]
        idle = [100 - a - b for a, b in zip(proc, setup)]
        return [proc, setup, idle], [f"{a + b:.2f}%" for a, b in zip(proc, setup)]

    n1 = ["Rice pot", "Beans pot", "Chicken oven", "Salad cutting"]
    ax1 = fig.add_subplot(gs[0, 1])
    panel(ax1, "Processing time", 24)
    parts, lab = pct(n1)
    stacked(ax1, n1, parts, [BLUE, GRAY, IDLE], ["Processing", "Setup", "Idle"], show=lab)

    n2 = ["Sorting", "Chicken pot", "Salad washing"]
    ax2 = fig.add_subplot(gs[1, 0])
    panel(ax2, "Processing time (2)", 24)
    parts, lab = pct(n2)
    stacked(ax2, n2, parts, [BLUE, GRAY, IDLE], ["Processing", "Setup", "Idle"], show=lab)

    ax3 = fig.add_subplot(gs[1, 1])
    panel(ax3, "Tray time: holding food vs empty", 24)
    names = ["Rice tray", "Beans tray", "Protein tray", "Salad tray"]
    stacked(ax3, names, [d["tray"], [100 - v for v in d["tray"]]], [RED, GREEN],
            ["Releasing (holding food)", "Empty"], show=[f"{v:.2f}%" for v in d["tray"]])
    ax3.legend(fontsize=8, ncol=2, frameon=False, loc="lower left", bbox_to_anchor=(0, 1.0))

    ax4 = fig.add_subplot(gs[2, 0])
    panel(ax4, "Average time in each protein step (min)")
    hbars(ax4, ["Raw chicken", "Cooked chicken", "Chicken final stock", "Protein tray"], d["stay"])

    ax5 = fig.add_subplot(gs[2, 1])
    panel(ax5, "Average stock in trays (portions)")
    hbars(ax5, names, d["wip"])

    fig.text(0.19, 0.012,
             "Redrawn in English from the original FlexSim screenshot (dashboards/original_pt/). "
             "Busy % = busy minutes / elapsed time.", fontsize=7, color="#555555")
    fig.savefig(OUT / f"{stem}.png")
    plt.close(fig)


if __name__ == "__main__":
    for stem, d in SCEN.items():
        draw(stem, d)
        print("wrote", stem)
