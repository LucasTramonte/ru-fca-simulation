"""Leftover x production with explicit quality rules (fixes the "100% peak" of v1).
VALID row for leftover %: complete day in the source + produced and leftover present + leftover <= produced.
Usage: python -I 08_leftover_production.py (run after 03_planning_analysis.py)"""
import pathlib, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, seaborn as sns
ROOT = pathlib.Path(__file__).resolve().parent.parent; OUT = ROOT/"figures"/"support"
DATA = ROOT / "data"; BASE, AUD = DATA / "base", DATA / "audit"
T_DEM, T_PROD, T_SOB, T_BUF, T_COZ = (DATA / "tables" / n for n in ("demand", "production", "leftover", "buffet", "kitchen"))
for _d in (BASE, AUD, T_DEM, T_PROD, T_SOB, T_BUF, T_COZ): _d.mkdir(parents=True, exist_ok=True)
sns.set_theme(style="whitegrid"); DIAS = ["seg","ter","qua","qui","sex","sáb","dom"]
p = pd.read_csv(BASE / "production_with_families.csv", parse_dates=["data"])
v = p[p.valido].copy(); v["pct"] = v.sobra_limpa_kg/v.qtd_produzida_kg*100
assert v.pct.max() <= 100 and v.pct.min() >= 0, "percentage outside 0-100"
# ---- quality funnel ----
q = []
for r, g in p.groupby("refeicao"):
    q.append(dict(refeicao=r, linhas=len(g), em_dias_incompletos=int((~g.completo).sum()),
                  sem_valor=int((g.completo & (g.qtd_produzida_kg.isna() | g.sobra_limpa_kg.isna())).sum()),
                  sobra_maior_que_produzido=int((g.completo & g.sobra_maior_que_prod).sum()), validas=int(g.valido.sum())))
q = pd.DataFrame(q); q["validas_pct"] = (q.validas/q.linhas*100).round(1); q.to_csv(AUD / "row_quality_funnel.csv", index=False); print(q)
# ---- KPIs ----
k = v.groupby("refeicao").agg(linhas_validas=("pct","size"), produzido_kg=("qtd_produzida_kg","sum"), sobra_kg=("sobra_limpa_kg","sum"),
                              pct_mediano_por_linha=("pct","median"), pct_p90_por_linha=("pct", lambda s: s.quantile(.9)), pct_max_por_linha=("pct","max"))
k["sobra_pct_ponderada"] = k.sobra_kg/k.produzido_kg*100; k.round(1).to_csv(T_SOB / "kpis_leftover_summary.csv"); print(k.round(1).T)
f = v.groupby(["refeicao","familia"]).agg(linhas=("pct","size"), produzido_kg=("qtd_produzida_kg","sum"), sobra_kg=("sobra_limpa_kg","sum"),
                                          pct_mediano=("pct","median"), pct_p90=("pct", lambda s: s.quantile(.9)))
f["sobra_pct_ponderada"] = f.sobra_kg/f.produzido_kg*100; f.round(1).to_csv(T_SOB / "kpis_leftover_by_family.csv"); print(f.round(1))
dia = v.groupby(["data","refeicao"]).agg(produzido_kg=("qtd_produzida_kg","sum"), sobra_kg=("sobra_limpa_kg","sum")).reset_index()
dia["sobra_pct"] = dia.sobra_kg/dia.produzido_kg*100; dia["dia_sem"] = dia.data.dt.day_of_week; dia.round(2).to_csv(T_SOB / "leftover_daily_valid_rows.csv", index=False)
print("max daily %:", round(dia.sobra_pct.max(),1), "| max % per row:", round(v.pct.max(),1))
def save(n): plt.tight_layout(); plt.savefig(OUT/n, dpi=140); plt.close()
fig, ax = plt.subplots(figsize=(12,4.5)); sns.lineplot(data=dia.assign(refeicao=dia.refeicao.map({"almoco": "lunch", "jantar": "dinner"})), x="data", y="sobra_pct", hue="refeicao", ax=ax, marker="o", ms=3); ax.set(ylim=(0,100), title="Leftover % per day (valid rows)", ylabel="% of produced", xlabel="date"); ax.legend(title="service"); save("leftover_by_day.png")
# (the per-dish ranking was removed: 5 fixed dishes appear ~58x and the others 1x; see 10_leftover_statistics.py, which compares categories with CIs)
a = p[p.completo & p.qtd_produzida_kg.notna() & p.sobra_limpa_kg.notna()]; fig, ax = plt.subplots(figsize=(6.5,6))
ax.scatter(a[a.valido].qtd_produzida_kg, a[a.valido].sobra_limpa_kg, s=12, label="valid"); ax.scatter(a[~a.valido].qtd_produzida_kg, a[~a.valido].sobra_limpa_kg, s=24, marker="x", color="r", label="leftover > produced (excluded)")
m = a.qtd_produzida_kg.max(); ax.plot([0,m],[0,m],"k--",lw=.8); ax.set(xscale="symlog", yscale="symlog", xlabel="produced (kg)", ylabel="leftover (kg)", title="Leftover x produced per row (log scale)"); ax.legend(); save("leftover_vs_produced.png")
