"""Demand and takt time (served meals only; does not use production data).
Service windows (assumption given by the team): lunch 11:00-14:00 (180 min), dinner 18:00-19:45 (105 min).
Usage: python -I 02_demand_takt.py   | Outputs: data/tables/demand/kpis_demand_*.csv, figures/support/daily_meals_series.png"""
import pathlib, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, seaborn as sns
JANELA = {"almoco": 180, "jantar": 105}   # minutes (assumption)
ROOT = pathlib.Path(__file__).resolve().parent.parent; OUT = ROOT/"figures"/"support"; OUT.mkdir(parents=True, exist_ok=True)
DATA = ROOT / "data"; BASE, AUD = DATA / "base", DATA / "audit"
T_DEM, T_PROD, T_SOB, T_BUF, T_COZ = (DATA / "tables" / n for n in ("demand", "production", "leftover", "buffet", "kitchen"))
for _d in (BASE, AUD, T_DEM, T_PROD, T_SOB, T_BUF, T_COZ): _d.mkdir(parents=True, exist_ok=True)
sns.set_theme(style="whitegrid"); DIAS = ["seg","ter","qua","qui","sex","sáb","dom"]
FER = pd.to_datetime(["2026-09-07","2026-10-12","2026-11-02","2026-11-20"])
ref = pd.read_csv(BASE / "daily_meals.csv", parse_dates=["data"]); ref["dia_sem"] = ref.data.dt.day_of_week
dem = ref.melt(id_vars=["data","dia_sem"], value_vars=["almoco","jantar"], var_name="refeicao", value_name="refeicoes")
dem = dem[(dem.refeicoes > 0) & ~dem.data.isin(FER)]; dem["util"] = dem.dia_sem < 5
rows = []
for r, g in dem[dem.util].groupby("refeicao"):
    s = JANELA[r]*60
    rows.append(dict(refeicao=r, dias=len(g), media=g.refeicoes.mean(), desvio=g.refeicoes.std(), cv_pct=g.refeicoes.std()/g.refeicoes.mean()*100,
                     maximo=g.refeicoes.max(), minimo=g.refeicoes.min(), janela_min=JANELA[r], lambda_media_h=g.refeicoes.mean()/(JANELA[r]/60),
                     lambda_pico_h=g.refeicoes.max()/(JANELA[r]/60), takt_media_s=s/g.refeicoes.mean(), takt_pico_s=s/g.refeicoes.max()))
kd = pd.DataFrame(rows).round(1); kd.to_csv(T_DEM / "kpis_demand_takt_weekdays.csv", index=False); print(kd.T)
pd_ = dem[dem.dia_sem < 6].groupby(["refeicao","dia_sem"]).refeicoes.agg(["count","mean","std","max"]).round(1)
pd_["cv_pct"] = (pd_["std"]/pd_["mean"]*100).round(1); pd_.index = pd.MultiIndex.from_tuples([(a, DIAS[b]) for a, b in pd_.index]); pd_.to_csv(T_DEM / "kpis_demand_by_weekday.csv")
def save(n): plt.tight_layout(); plt.savefig(OUT/n, dpi=140); plt.close()
fig, ax = plt.subplots(figsize=(12,4.5))
for c, en in [("almoco","lunch"),("jantar","dinner"),("cafe","breakfast")]: ax.plot(ref.data, ref[c], label=en, lw=1.3)
ax.set(title="Daily meals - FCA restaurant (Sep-Nov 2026)", ylabel="meals", xlabel="date"); ax.legend(); save("daily_meals_series.png")
