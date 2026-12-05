import pathlib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Ellipse, Patch

OUT = pathlib.Path(__file__).resolve().parent.parent / "img"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9})
COLORS = {"src": "#9db7e8", "q": "#cfcfcf", "proc": "#a9d8a0", "sink": "#e8a0a0", "op": "#f2d49b"}


def box(ax, x, y, w, h, t, k, fs=8, b=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08", fc=COLORS[k], ec="#333", lw=1))
    ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=fs, fontweight="bold" if b else "normal")


def arr(ax, x1, y1, x2, y2, ls="-", c="#444"):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="-|>", color=c, lw=1, ls=ls))


def table(rows, cols, w, title, nome, fs=8.6, esc=1.9, fig=(13, 5)):
    f, ax = plt.subplots(figsize=fig)
    ax.axis("off")
    tb = ax.table(cellText=rows, colLabels=cols, loc="center", cellLoc="left", colWidths=w)
    tb.auto_set_font_size(False)
    tb.set_fontsize(fs)
    tb.scale(1, esc)
    for (r, c), cell in tb.get_celld().items():
        cell.set_edgecolor("#888")
        if r == 0:
            cell.set_facecolor("#333")
            cell.get_text().set_color("white")
            cell.get_text().set_fontweight("bold")
        elif r % 2 == 0:
            cell.set_facecolor("#f1f1f1")
    ax.set_title(title, fontsize=10, fontweight="bold")
    plt.tight_layout()
    plt.savefig(OUT / nome, dpi=160)
    plt.close()


# 1) layout
f, ax = plt.subplots(figsize=(13, 6.2))
ax.set_xlim(0, 13)
ax.set_ylim(0, 6.4)
ax.axis("off")
ax.set_title("Figure 1 – Model v2: three products (rice, beans, chicken). Each item that circulates is a LOT", fontsize=11, fontweight="bold")
linhas = [
    ("S_Arroz\n2 lots", "Q_Arroz", [("Panelao_A", "40 min"), ("Panelao_B", "40 min")], "Q_saida_Arroz", 4.9),
    ("S_Feijao\n1 lot", "Q_Feijao", [("Panelao_C", "90 min"), ("Panelao_D", "90 min")], "Q_saida_Feijao", 2.9),
    ("S_Frango\n2 lots", "Q_Frango", [("Forno_1", "80 min"), ("Forno_2", "80 min")], "Q_saida_Frango", 0.9),
]
for s, q, ps, qs, y in linhas:
    box(ax, 0.2, y + 0.2, 1.4, 0.9, s, "src")
    arr(ax, 1.6, y + 0.65, 2.1, y + 0.65)
    box(ax, 2.1, y + 0.25, 1.3, 0.8, q, "q")
    for i, (pn, c) in enumerate(ps):
        py = y + 0.75 if i == 0 else y - 0.15
        arr(ax, 3.4, y + 0.65, 4.0, py + 0.2)
        box(ax, 4.0, py, 1.9, 0.4, f"{pn}: cycle {c}", "proc", 7.6)
        arr(ax, 5.9, py + 0.2, 6.5, y + 0.65)
    box(ax, 6.5, y + 0.25, 1.5, 0.8, qs, "q")
    arr(ax, 8.0, y + 0.65, 10.9, 3.4, ls="--", c="#b06000")
ax.add_patch(Ellipse((9.4, 3.3), 2.0, 1.2, fc=COLORS["op"], ec="#333", zorder=5))
ax.text(9.4, 3.3, "Operator\n(1 to 3 objects)\nCapacity = 1", ha="center", va="center", fontsize=8, fontweight="bold", zorder=6)
box(ax, 10.9, 2.9, 1.9, 1.0, "Sink_Pronto\n(measures the makespan)", "sink", 8.5, True)
ax.text(0.2, 0.25, "Dashed arrows: the Operator carries the lot from Q_saida to the Sink (Use Transport on Q_saida). Input queue with 2 outputs: Send To Port = First Available.", fontsize=8, color="#333")
plt.tight_layout()
plt.savefig(OUT / "10_layout_v2.png", dpi=160)
plt.close()

# 2) parametros
rows = [
    ["Source (each)", "Arrival Schedule: Time = 0, Quantity = no. of lots, Item Type 1/2/3", "base: rice 2 · beans 1 · chicken 2"],
    ["Processor (all)", "Maximum Content = 1", "one lot at a time"],
    ["Panelao_A, B (rice)", "Process Time tri(34, 40, 46) · Setup Time tri(5, 10, 15)", "given: 40 min"],
    ["Panelao_C, D (beans)", "Process Time tri(77, 90, 104) · Setup Time tri(5, 10, 15)", "given: 1h30"],
    ["Forno_1, 2 (chicken)", "Process Time tri(68, 80, 92) · Setup Time tri(3, 5, 8)", "given: 40 + 40 min"],
    ["Input and output queues", "Maximum Content = default (large)", "the queue does not limit flow"],
    ["Operator", "Capacity = 1 · Travel Speed high · Load Time tri(1.5, 2.5, 4) · Unload Time tri(1.5, 2.5, 4)", "assumption: ~5 min per lot"],
    ["No. of Operators", "2 in T0 (1 to 3 in T2)", "each object is one operator"],
    ["Run Time", "240 min · 30 replications · time unit = minutes", "—"],
]
table(rows, ["Object", "What to enter in FlexSim", "Value / note"], [0.2, 0.5, 0.3], "Figure 2 – Base model parameters (T0)", "11_parameters_v2.png")

# 3) gantt T0
f, ax = plt.subplots(figsize=(13, 4.6))
tr = [("Panelao_A", 10, 40, 50), ("Panelao_B", 10, 40, 50), ("Panelao_C", 10, 90, 100), ("Forno_1", 5, 80, 85), ("Forno_2", 5, 80, 85)]
nomes = [t[0] for t in tr] + ["Operator 1", "Operator 2"]
n = len(nomes)
for i, (nm, s, c, e) in enumerate(tr):
    y = n - 1 - i
    ax.barh(y, s, color="#f2a900")
    ax.barh(y, c, left=s, color="#5aa55a")
    ax.text(s / 2, y, "setup", ha="center", va="center", fontsize=7)
    ax.text(s + c / 2, y, f"cycle {c}", ha="center", va="center", color="white", fontsize=8)
    ax.barh(y, 5, left=e, color="#9a9a9a")
for nome, segs in (("Operator 1", [(50, "A"), (85, "F1"), (100, "C")]), ("Operator 2", [(50, "B"), (85, "F2")])):
    y = n - 1 - nomes.index(nome)
    for t0, l in segs:
        ax.barh(y, 5, left=t0, color="#5b8def")
        ax.text(t0 + 2.5, y, l, ha="center", va="center", color="white", fontsize=8)
ax.axvline(105, color="#b00000", ls="--")
ax.text(107, 6.4, "makespan ≈ 105 min\n(beans on Panelao_C)", color="#b00000", fontsize=9, fontweight="bold", va="top")
ax.set_yticks(range(n))
ax.set_yticklabels(nomes[::-1])
ax.set_xlim(0, 135)
ax.set_xlabel("minutes")
ax.legend(handles=[Patch(color="#f2a900", label="setup"), Patch(color="#5aa55a", label="cooking cycle"),
                   Patch(color="#9a9a9a", label="finished lot, being carried"), Patch(color="#5b8def", label="Operator transporting (5 min)")],
          loc="lower right", fontsize=8)
ax.set_title("Figure 3 – What to expect from T0 (calculation with central values, no sampling; not a FlexSim result)", fontsize=10, fontweight="bold")
plt.tight_layout()
plt.savefig(OUT / "12_gantt_t0.png", dpi=160)
plt.close()

# 4) lotes
rows = [["30 (3 trays)", "4", "3", "3 (25 kg in the oven)"], ["40 (4 trays)", "3", "2", "2 (oven base)"], ["60", "2", "2", "2"],
        ["80 (pot base)", "2", "1", "1 (80 kg oven)"], ["120", "1", "1", "1"]]
table(rows, ["kg per lot", "Rice lots (120 kg)", "Bean lots (70 kg)", "Chicken lots (75 kg)"], [0.25, 0.25, 0.25, 0.25],
       "Figure 4 – Lots by capacity (T3): Source Quantity = round up (order kg ÷ kg per lot)", "13_lots_capacity_v2.png", fs=9.5, esc=2.1, fig=(12, 3.6))
rows = [["400 meals", "77 kg → 1", "45 kg → 1", "48 kg → 2", "4"], ["623 (base)", "120 kg → 2", "70 kg → 1", "75 kg → 2", "5"],
        ["938 (peak)", "181 kg → 3", "105 kg → 2", "113 kg → 3", "8"]]
table(rows, ["Demand", "Rice (80 kg pot)", "Beans (80 kg pot)", "Chicken (40 kg oven)", "Total lots"], [0.2] * 5,
       "Figure 5 – Lots by demand (T6), with the T0 kg scaled by demand", "14_lots_demand_v2.png", fs=9.5, esc=2.1, fig=(12, 3))

# 5) cenarios
rows = [["T0 – Base", "nothing (Figure 2)", "makespan, wait in the Q_saida queues"],
        ["T1 – Setup", "Setup Time of all Processors × 0.5 and × 1.5", "makespan"],
        ["T2 – Operators", "number of Operator objects: 1, 2 and 3", "Q_saida Staytime, Operator utilization, makespan"],
        ["T3 – Capacity", "Source Quantity as in Figure 4", "makespan, wait"],
        ["T4 – No. of machines", "add Panelao_E or Forno_3 and connect; run with small capacity (T3)", "makespan, wait, operators"],
        ["T5 – More powerful", "Process Time × 0.7, one machine at a time (beans, rice, chicken)", "makespan and new bottleneck"],
        ["T6 – Demand", "Source Quantity as in Figure 5", "makespan, utilization"]]
table(rows, ["Scenario", "What to change in FlexSim", "What to read"], [0.2, 0.5, 0.3], "Figure 6 – Scenarios (30 replications each, one factor at a time)", "15_scenarios_v2.png", fs=9, esc=2.1, fig=(13, 4.6))
print("ok")
