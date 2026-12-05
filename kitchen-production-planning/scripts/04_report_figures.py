"""Report figures in grayscale (no colors). Usage: python -I 04_report_figures.py"""
import pathlib, numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats
ROOT = pathlib.Path(__file__).resolve().parent.parent; OUT = ROOT/"figures"/"report"
DATA = ROOT / "data"; BASE, AUD = DATA / "base", DATA / "audit"
T_DEM, T_PROD, T_SOB, T_BUF, T_COZ = (DATA / "tables" / n for n in ("demand", "production", "leftover", "buffet", "kitchen"))
for _d in (BASE, AUD, T_DEM, T_PROD, T_SOB, T_BUF, T_COZ): _d.mkdir(parents=True, exist_ok=True)
plt.rcParams.update({"font.family":"serif","font.size":9,"axes.grid":True,"grid.color":"0.85","axes.edgecolor":"0","figure.dpi":200})
DIAS=["seg","ter","qua","qui","sex","sáb"]; FER=pd.to_datetime(["2026-09-07","2026-10-12","2026-11-02","2026-11-20"])
r=pd.read_csv(BASE / "daily_meals.csv",parse_dates=["data"]); r["d"]=r.data.dt.day_of_week
u=r[~r.data.isin(FER)&(r.d<6)]
# Fig demand by weekday
fig,axs=plt.subplots(1,2,figsize=(6.3,2.6),sharey=True)
for ax,c,t in zip(axs,["almoco","jantar"],["(a) Lunch","(b) Dinner"]):
    data=[u[(u.d==i)&(u[c]>0)][c] for i in range(6)]
    ax.boxplot(data,tick_labels=DIAS,patch_artist=True,boxprops=dict(facecolor="0.85",edgecolor="0"),medianprops=dict(color="0"),whiskerprops=dict(color="0"),capprops=dict(color="0"),flierprops=dict(markeredgecolor="0",markersize=3))
    ax.set_title(t); ax.set_xlabel("day of the week")
axs[0].set_ylabel("meals per day")
plt.tight_layout(); plt.savefig(OUT/"fig1_demand_by_weekday.png"); plt.close()
# Fig production x meals
d=pd.read_csv(T_PROD / "planning_production_vs_demand.csv"); d=d[~d.feriado]
fig,axs=plt.subplots(1,2,figsize=(6.3,2.7),sharey=True)
for ax,c,t,m in zip(axs,["almoco","jantar"],["(a) Lunch","(b) Dinner"],["o","s"]):
    g=d[d.refeicao==c]; s=stats.linregress(g.n,g.kg)
    ax.scatter(g.n,g.kg,marker=m,facecolors="none",edgecolors="0",s=14)
    xs=np.linspace(g.n.min(),g.n.max(),20); ax.plot(xs,s.intercept+s.slope*xs,"k-",lw=1)
    ax.set_title(f"{t}: kg = {s.intercept:.0f} + {s.slope:.2f}·n (R² = {s.rvalue**2:.2f})",fontsize=8); ax.set_xlabel("meals served (n)")
axs[0].set_ylabel("total production (kg)")
plt.tight_layout(); plt.savefig(OUT/"fig2_production_vs_meals.png"); plt.close()
print("ok")
