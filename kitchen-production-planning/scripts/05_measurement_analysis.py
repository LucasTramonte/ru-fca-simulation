"""Analysis of the MEASURED data at the restaurant (measurements sheet): times per station and arrivals every 30 min.
Writes tables to data/tables/buffet and figures 4 and 5 (grayscale) to figures/report.
Usage: python -I 05_measurement_analysis.py"""
import csv, math, pathlib, statistics as st
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT.parent / "shared" / "ru-data" / "station_measurements.csv"
OUT = ROOT / "figures" / "report"
DATA = ROOT / "data"; BASE, AUD = DATA / "base", DATA / "audit"
T_DEM, T_PROD, T_SOB, T_BUF, T_COZ = (DATA / "tables" / n for n in ("demand", "production", "leftover", "buffet", "kitchen"))
for _d in (BASE, AUD, T_DEM, T_PROD, T_SOB, T_BUF, T_COZ): _d.mkdir(parents=True, exist_ok=True)
plt.rcParams.update({"font.family": "serif", "font.size": 9, "axes.grid": True, "grid.color": "0.85", "axes.edgecolor": "0", "figure.dpi": 200})
num = lambda s: float(s.replace(".", "").replace(",", ".")) if "," in s else float(s)

rows = list(csv.reader(open(SRC, encoding="utf-8")))
tempos = {r[0]: [num(x) for x in r[1:7]] for r in rows if r and r[0].startswith("Estação ") and r[1][:1].isdigit()}
hdr = next(i for i, r in enumerate(rows) if r and r[0] == "Horário de chegada")
ch = pd.DataFrame([[r[0]] + [num(x) for x in r[1:5]] for r in rows[hdr + 1:] if r and r[0].endswith("h00") or r and r[0].endswith("h30")],
                  columns=["faixa", "media", "qua_0212", "qui_2611", "sex_2711"])
# Station 2 times from the previous document (station_time_notes.docx) -> discrepancy to be confirmed
E2_DOCX = [5.12, 16.67, 12.58, 9.80, 7.36, 4.94]

# ---------- 1. time statistics ----------
T = []
for nome, v in [("Estação 1 (planilha Medições)", tempos["Estação 1"]), ("Estação 2 (planilha Medições)", tempos["Estação 2"]),
                ("Estação 2 (Dados.docx, versão anterior)", E2_DOCX)]:
    T.append(dict(serie=nome, n=len(v), media_s=st.mean(v), desvio_s=st.stdev(v), cv=st.stdev(v) / st.mean(v), min_s=min(v), max_s=max(v)))
T = pd.DataFrame(T).round(2); T.to_csv(T_BUF / "station_time_measurements.csv", index=False); print(T)

# ---------- 2. capacity (A3 model) ----------
# E1: 6 resources x 2 simultaneous customers = 12 customers in parallel, each spending the measured station time (Little's law: cap = 12 / time)
# E2: 2 resources in series (protein, side dish), 1 customer at a time in each; measured time = sum of the 2 steps -> bottleneck step = time / 2
def cap_e1(t): return 12 / t * 3600
def cap_e2(t, linhas=1): return linhas * 3600 / (t / 2)
CAP = pd.DataFrame([
    dict(cenario="Estação 1 (atual)", tempo_s=51.69, cap_h=cap_e1(51.69)),
    dict(cenario="Estação 2 (atual, 16,37 s)", tempo_s=16.37, cap_h=cap_e2(16.37)),
    dict(cenario="Estação 2 duplicada (16,37 s)", tempo_s=16.37, cap_h=cap_e2(16.37, 2)),
    dict(cenario="Estação 2 (atual, 9,41 s - Dados.docx)", tempo_s=9.41, cap_h=cap_e2(9.41)),
    dict(cenario="Estação 2 duplicada (9,41 s)", tempo_s=9.41, cap_h=cap_e2(9.41, 2))]).round(1)
CAP.to_csv(T_BUF / "station_capacity_measurements.csv", index=False); print(CAP)

# ---------- 3. arrivals, rate/h and utilization per time slot ----------
for c in ["media", "qua_0212", "qui_2611", "sex_2711"]:
    ch[c + "_h"] = ch[c] * 2  # 30-min slot -> users/h
cap1, cap2, cap2d = cap_e1(51.69), cap_e2(16.37), cap_e2(16.37, 2)
for c in ["media", "qui_2611"]:
    ch[f"rho_E1_{c}"] = ch[c + "_h"] / cap1; ch[f"rho_E2_{c}"] = ch[c + "_h"] / cap2; ch[f"rho_E2dup_{c}"] = ch[c + "_h"] / cap2d
ch.round(2).to_csv(T_BUF / "arrivals_utilization_measurements.csv", index=False)
print("daily totals:", ch[["media", "qua_0212", "qui_2611", "sex_2711"]].sum().round(0).to_dict())
print(ch[["faixa", "media_h", "qui_2611_h", "rho_E1_qui_2611", "rho_E2_qui_2611", "rho_E2dup_qui_2611"]].round(2))

# ---------- 4. estimated queue: approximate M/G/c (Allen-Cunneen), c = number of Station 2 lines ----------
def erlang_c(c, a):
    s = sum(a ** k / math.factorial(k) for k in range(c)); t = a ** c / math.factorial(c) * c / (c - a)
    return t / (s + t)
def wq_mgc(lam, mu, c, cs2):
    a = lam / mu
    if a >= c: return np.inf
    return erlang_c(c, a) / (c * mu - lam) * (1 + cs2) / 2   # hours
cs2 = (st.stdev(tempos["Estação 2"]) / st.mean(tempos["Estação 2"])) ** 2
mu = 3600 / (16.37 / 2)  # users/h per line (bottleneck step)
Q = []
for nome, lam in [("média, faixa 12h00", ch.loc[ch.faixa == "12h00", "media_h"].iloc[0]), ("quinta 26/11, faixa 11h00", 380.0),
                  ("quinta 26/11, faixa 12h00", 452.0), ("média diária no almoço (582/3 h)", 582 / 3)]:
    for c in (1, 2, 3):
        w = wq_mgc(lam, mu, c, cs2)
        Q.append(dict(situacao=nome, lambda_h=lam, linhas=c, rho=lam / (c * mu), Wq_s=w * 3600 if np.isfinite(w) else np.inf,
                      Lq=lam * w if np.isfinite(w) else np.inf))
Q = pd.DataFrame(Q).round(2); Q.to_csv(T_BUF / "estimated_queue_station2.csv", index=False); print(Q)

# ---------- figures (grayscale) ----------
x = np.arange(len(ch)); w = 0.2
fig, ax = plt.subplots(figsize=(6.3, 3.0))
for i, (c, lab, hatch, fc) in enumerate([("qua_0212", "Wednesday 02/12", "//", "0.95"), ("qui_2611", "Thursday 26/11", "", "0.35"), ("sex_2711", "Friday 27/11", "..", "0.8"), ("media", "Mean", "xx", "1.0")]):
    ax.bar(x + (i - 1.5) * w, ch[c], w, label=lab, facecolor=fc, edgecolor="0", hatch=hatch, linewidth=0.6)
ax.axhline(cap2 / 2, color="0", ls="--", lw=1); ax.text(-0.45, cap2 / 2 + 8, "Current Station 2: 220 per 30 min", ha="left", fontsize=7)
ax.axhline(cap2d / 2, color="0", ls=":", lw=1); ax.text(-0.45, cap2d / 2 + 8, "Duplicated Station 2: 440 per 30 min", ha="left", fontsize=7)
ax.set_ylim(0, 500); ax.set_xticks(x); ax.set_xticklabels(ch.faixa); ax.set_xlabel("arrival slot (start of each 30 min)"); ax.set_ylabel("users per 30 min")
ax.legend(ncol=4, fontsize=7, loc="upper center", bbox_to_anchor=(0.5, 1.16), frameon=False); plt.tight_layout(); plt.savefig(OUT / "fig4_arrivals_capacity.png"); plt.close()

fig, axs = plt.subplots(1, 2, figsize=(6.3, 2.6), gridspec_kw={"width_ratios": [1, 1.1]})
ax = axs[0]
for i, (nome, v, mk) in enumerate([("Station 1", tempos["Estação 1"], "o"), ("Station 2\n(Sheet)", tempos["Estação 2"], "s"), ("Station 2\n(Notes)", E2_DOCX, "^")]):
    ax.scatter([i] * len(v), v, marker=mk, facecolors="none", edgecolors="0", s=22)
    ax.hlines(st.mean(v), i - 0.25, i + 0.25, color="0", lw=1.5); ax.text(i + 0.3, st.mean(v), f"{st.mean(v):.2f}", fontsize=7, va="center")
ax.set_xticks(range(3)); ax.set_xticklabels(["Station 1", "Station 2\n(Sheet)", "Station 2\n(Notes)"], fontsize=7); ax.set_ylabel("service time (s)"); ax.set_xlim(-0.5, 2.9)
ax.set_title("(a) Samples and means", fontsize=8)
ax = axs[1]; nomes = ["S1 current", "S2 current\n(16.37 s)", "S2 dupl.\n(16.37 s)", "S2 current\n(9.41 s)"]; vals = [cap1, cap2, cap2d, cap_e2(9.41)]
ax.bar(range(4), vals, facecolor=["0.8", "0.35", "0.55", "1.0"], edgecolor="0", hatch=["", "", "", "//"]); [ax.text(i, v + 15, f"{v:.0f}", ha="center", fontsize=7) for i, v in enumerate(vals)]
ax.axhline(452, color="0", ls="--", lw=1); ax.text(-0.45, 930, "dashed line: Thursday peak, 12h00 (452/h)", ha="left", fontsize=7)
ax.set_xticks(range(4)); ax.set_xticklabels(nomes, fontsize=6.5); ax.set_ylabel("capacity (users/h)"); ax.set_ylim(0, 1000); ax.set_title("(b) Capacity per station", fontsize=8)
plt.tight_layout(); plt.savefig(OUT / "fig5_times_capacity.png"); plt.close()

print("figures ok")
