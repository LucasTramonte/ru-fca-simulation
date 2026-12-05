import pathlib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Ellipse

OUT = pathlib.Path(__file__).resolve().parent.parent / "img"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9})
COR = {"q": "#cfcfcf", "proc": "#a9d8a0", "sink": "#e8a0a0", "op": "#f2d49b", "serv": "#f7c97a", "bloco": "#e6eefc"}


def box(ax, x, y, w, h, t, k, fs=8, b=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08", fc=COR[k], ec="#333", lw=1))
    ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=fs, fontweight="bold" if b else "normal")


def arr(ax, x1, y1, x2, y2, ls="-", c="#444"):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="-|>", color=c, lw=1, ls=ls))


f, ax = plt.subplots(figsize=(13, 5.6))
ax.set_xlim(0, 13)
ax.set_ylim(0, 5.6)
ax.axis("off")
ax.set_title("Figure B1 – Block B: each product has its own Servimento, with the product's own takt", fontsize=11, fontweight="bold")
ax.add_patch(FancyBboxPatch((0.1, 0.2), 3.0, 4.8, boxstyle="round,pad=0.02", fc=COR["bloco"], ec="#7a9be0", lw=1))
ax.text(1.6, 4.75, "Block A (already built)\nSources → Processors", ha="center", va="top", fontsize=8.5, color="#2a4d9b")
y0 = {"Arroz": 3.5, "Feijao": 2.0, "Frango": 0.5}
tk = {"Arroz": "90 min per lot", "Feijao": "180 min per lot", "Frango": "90 min per lot"}
for p, y in y0.items():
    box(ax, 0.3, y, 2.6, 0.8, f"{ {"Arroz":"Rice","Feijao":"Beans","Frango":"Chicken"}[p] } Processors", "proc", 8)
    arr(ax, 2.9, y + 0.4, 3.6, y + 0.4)
    box(ax, 3.6, y, 1.6, 0.8, f"Q_saida_{p}", "q")
    arr(ax, 5.2, y + 0.4, 6.7, y + 0.4, ls="--", c="#b06000")
    box(ax, 6.7, y, 1.6, 0.8, f"Q_Expedicao_{p}", "q")
    arr(ax, 8.3, y + 0.4, 9.0, y + 0.4)
    box(ax, 9.0, y - 0.05, 2.2, 0.9, f"Servimento_{p}\nProcess Time = {tk[p]}", "serv", 6.8, True)
    arr(ax, 11.2, y + 0.4, 11.8, 2.4)
ax.add_patch(Ellipse((5.95, 3.2), 1.7, 0.5, fc=COR["op"], ec="#333", zorder=5))
ax.text(5.95, 3.2, "Operator", ha="center", va="center", fontsize=8, fontweight="bold", zorder=6)
box(ax, 11.8, 1.9, 1.1, 1.0, "Sink_\nExpedicao", "sink", 8.5, True)
ax.text(0.2, 0.0, "Dashed: the Operator carries the lot (Use Transport on Q_saida). Q_Expedicao holds the finished food: what is left in it at the end is the LEFTOVER. Servimento only works from 240 to 420 min (Time Table).", fontsize=7.8)
plt.tight_layout()
plt.savefig(OUT / "16_block_b.png", dpi=160)
plt.close()
print("ok")
