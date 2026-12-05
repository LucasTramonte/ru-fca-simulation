"""Production planning analysis: demand forecasting, production planning (kg x meals),
lot sizes by product family and statistical distributions for FlexSim.
Usage: python -I 03_planning_analysis.py"""
import json, pathlib, re
import numpy as np, pandas as pd
from scipy import stats
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, seaborn as sns

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "figures" / "support"
DATA = ROOT / "data"; BASE, AUD = DATA / "base", DATA / "audit"
T_DEM, T_PROD, T_SOB, T_BUF, T_COZ = (DATA / "tables" / n for n in ("demand", "production", "leftover", "buffet", "kitchen"))
for _d in (BASE, AUD, T_DEM, T_PROD, T_SOB, T_BUF, T_COZ): _d.mkdir(parents=True, exist_ok=True)
sns.set_theme(style="whitegrid")
DIAS = ["seg", "ter", "qua", "qui", "sex", "sáb", "dom"]
FERIADOS = pd.to_datetime(["2026-09-07", "2026-10-12", "2026-11-02", "2026-11-15", "2026-11-20"])  # 20/11 = Black Awareness Day

# ---------- data ----------
ref = pd.read_csv(BASE / "daily_meals.csv", parse_dates=["data"])
dem = ref.melt(id_vars="data", value_vars=["almoco", "jantar"], var_name="refeicao", value_name="n")
dem["dia_sem"] = dem.data.dt.day_of_week
dem["feriado"] = dem.data.isin(FERIADOS)
prod = pd.concat([pd.read_csv(BASE / "lunch.csv"), pd.read_csv(BASE / "dinner.csv")])
prod["data"] = pd.to_datetime(prod["data"])

# ---------- classification into product families ----------
CARNE = r"frango|bife|bisteca|carne|bovina|su[ií]n|peixe|til[aá]pia|sassami|lingui|liquica|picadinho de carne|empanado|sobrecoxa|isca|goulash$|coxa|barrinha|patinho|pernil|copa lombo|bacon|fricass[eé] de frango|strogonoff de (carne|frango)|hamb[uú]rguer su|cubos suinos|file de"
VEG = r"pts|soja|tofu|vegano|vegan|gr[aã]o de bico|lentilha|moqueca de (ervilha|til)|quibe de|ervilha|legumes|cuscuz|berinjela|abobrinha|goulash de legumes|feij[aã]o (branco|fradinho|tropeiro)|almondega|tofu|mix"
def familia(p):
    s = str(p).lower()
    if s.startswith("arroz integral"): return "arroz integral"
    if s.startswith("arroz branco"): return "arroz branco"
    if s == "feijão" or s.startswith("feij") and not re.search("branco|fradinho|tropeiro", s): return "feijão"
    if s.startswith("salada") or s.startswith("mix de ralados"): return "salada"
    if s.startswith("arroz"): return "arroz branco"   # variations (green, primavera) follow the rice route
    if re.search(r"vegano|vegana|pts|soja|tofu", s): return "mistura vegetariana"
    if re.match(r"(chuchu|repolho|couve|abobrinha|cenoura|br[oó]colis)", s): return "guarnição"   # vegetables with bacon are not meat
    if re.search(CARNE, s): return "mistura carne"
    if re.search(r"chuchu|ravi[oó]li|fradinho", s): return "guarnição"
    if re.search(r"pur[eê]|batata|creme|couve|polenta|abobrinha|abóbora|cenoura|repolho|mandioca|br[oó]colis|escarola|almeir|virado|farofa|macarr|nhoque|quibebe|cuscuz|ervilha|lentilha|gr[aã]o de bico|berinjela|legumes|feij", s): return "guarnição"
    return "mistura carne" if re.search(r"alm[oô]ndega", s) else "guarnição"
prod["familia"] = prod.preparacao.map(familia)
prod["produto"] = prod.familia.map({"arroz branco": "Base", "arroz integral": "Base", "feijão": "Base", "salada": "Salada/Guarnição",
                                    "guarnição": "Salada/Guarnição", "mistura carne": "Mistura", "mistura vegetariana": "Mistura"})

# ---------- quality: complete days ----------
cnt = prod.groupby(["data", "refeicao"]).agg(n_pratos=("preparacao", "count"),
                                              tem_arroz=("familia", lambda s: s.str.startswith("arroz").any()),
                                              tem_feijao=("familia", lambda s: (s == "feijão").any()),
                                              faltantes=("qtd_produzida_kg", lambda s: s.isna().sum())).reset_index()
cnt["completo"] = (cnt.n_pratos >= 6) & cnt.tem_arroz & cnt.tem_feijao & (cnt.faltantes == 0)
cnt.to_csv(AUD / "production_day_quality.csv", index=False)
prod = prod.merge(cnt[["data", "refeicao", "completo"]], on=["data", "refeicao"])
prod["sobra_maior_que_prod"] = prod.sobra_limpa_kg > prod.qtd_produzida_kg
# valid row for leftover %: complete day, both values present and leftover <= produced
prod["valido"] = prod.completo & prod.qtd_produzida_kg.notna() & prod.sobra_limpa_kg.notna() & ~prod.sobra_maior_que_prod
prod.to_csv(BASE / "production_with_families.csv", index=False)
print("complete days:", cnt.groupby("refeicao").completo.agg(["sum", "count"]).to_dict())
print("rows with leftover>produced:", int(prod.sobra_maior_que_prod.sum()), "de", len(prod))

# ---------- 1. demand forecast ----------
def previsoes(g):
    g = g.sort_values("data").set_index("data").n
    out = pd.DataFrame({"real": g})
    out["naive_sem_ant"] = [g.get(d - pd.Timedelta(days=7), np.nan) for d in g.index]
    # mean of the same weekday in previous weeks (up to 3), open days only
    out["media_3_sem"] = [np.nanmean([g.get(d - pd.Timedelta(days=7 * k), np.nan) for k in (1, 2, 3)])
                          if any(d - pd.Timedelta(days=7 * k) in g.index for k in (1, 2, 3)) else np.nan for d in g.index]
    # exponential smoothing by weekday
    es, a = {}, 0.4
    vals = []
    for d, v in g.items():
        w = d.day_of_week; vals.append(es.get(w, np.nan)); es[w] = v if w not in es else a * v + (1 - a) * es[w]
    out["suav_exp_dia_sem"] = vals
    return out

rows, pf = [], []
for r, g in dem[dem.n > 0].groupby("refeicao"):
    pr = previsoes(g); pr["refeicao"] = r
    pr["dia_sem"] = pr.index.day_of_week; pr["feriado"] = pr.index.isin(FERIADOS)
    pf.append(pr.reset_index())
    base = pr[(pr.dia_sem < 5) & ~pr.feriado & (pr.index >= "2026-09-22")]
    for m in ["naive_sem_ant", "media_3_sem", "suav_exp_dia_sem"]:
        d = base[["real", m]].dropna(); e = d[m] - d.real
        rows.append(dict(refeicao=r, metodo=m, n=len(d), MAPE_pct=(e.abs() / d.real).mean() * 100,
                         vies=e.mean(), MAE=e.abs().mean(), RMSE=np.sqrt((e ** 2).mean())))
fc = pd.DataFrame(rows).round(1); fc.to_csv(T_DEM / "planning_forecast_accuracy.csv", index=False)
pd.concat(pf).to_csv(T_DEM / "planning_daily_forecasts.csv", index=False)
print(fc)

# demand by weekday (working days, no holidays)
du = dem[(dem.dia_sem < 6) & ~dem.feriado & (dem.n > 0)]
perfil = du.groupby(["refeicao", "dia_sem"]).n.agg(["count", "mean", "std", "min", "max"]).round(1)
perfil["cv_%"] = (perfil["std"] / perfil["mean"] * 100).round(1)
perfil.index = pd.MultiIndex.from_tuples([(a, DIAS[b]) for a, b in perfil.index]); perfil.to_csv(T_DEM / "planning_demand_profile_by_weekday.csv")
print(perfil)

# trend over the period (weekly mean, Mon-Fri)
sem = du[du.dia_sem < 5].assign(semana=lambda d: d.data.dt.to_period("W-SUN").dt.start_time).groupby(["semana", "refeicao"]).n.mean().unstack()
sem.round(0).to_csv(T_DEM / "planning_weekly_demand.csv")

# ---------- 2. production x demand (complete days only) ----------
d = prod[prod.completo].groupby(["data", "refeicao"]).agg(kg=("qtd_produzida_kg", "sum"), sobra=("sobra_limpa_kg", "sum")).reset_index() \
    .merge(dem[["data", "refeicao", "n", "dia_sem", "feriado"]], on=["data", "refeicao"])
d["g_por_ref"] = d.kg * 1000 / d.n; d["consumo_kg"] = d.kg - d.sobra; d["g_consumido_por_ref"] = d.consumo_kg * 1000 / d.n
d.to_csv(T_PROD / "planning_production_vs_demand.csv", index=False)
reg = []
for r, g in d.groupby("refeicao"):
    g2 = g[~g.feriado]
    s = stats.linregress(g2.n, g2.kg)
    reg.append(dict(refeicao=r, n_dias=len(g2), kg_fixo_intercepto=s.intercept, kg_por_refeicao_inclinacao=s.slope, R2=s.rvalue ** 2,
                    g_prod_mediana=g2.g_por_ref.median(), g_prod_p10=g2.g_por_ref.quantile(.1), g_prod_p90=g2.g_por_ref.quantile(.9),
                    g_consumido_mediana=g2.g_consumido_por_ref.median(), cv_consumido_pct=g2.g_consumido_por_ref.std() / g2.g_consumido_por_ref.mean() * 100,
                    cv_produzido_pct=g2.g_por_ref.std() / g2.g_por_ref.mean() * 100))
reg = pd.DataFrame(reg).round(2); reg.to_csv(T_PROD / "planning_production_regression.csv", index=False); print(reg.T)

# ---------- 3. lots by family (FlexSim input) ----------
lot = prod[prod.completo & prod.qtd_produzida_kg.notna()].groupby(["refeicao", "familia"]).qtd_produzida_kg.agg(
    ["count", "mean", "std", "median", "min", "max"]).round(2); lot.to_csv(T_PROD / "planning_lots_by_family.csv"); print(lot)
fam_dia = prod[prod.completo].groupby(["data", "refeicao", "familia"]).qtd_produzida_kg.sum().reset_index().merge(dem[["data", "refeicao", "n"]], on=["data", "refeicao"])
fam_dia["g_por_ref"] = fam_dia.qtd_produzida_kg * 1000 / fam_dia.n
gpr = fam_dia.groupby(["refeicao", "familia"]).g_por_ref.agg(["mean", "std", "median"]).round(1); gpr.to_csv(T_PROD / "planning_g_per_meal_family.csv")

# ---------- 4. distributions (best fit by AIC) ----------
def melhor(x, nome):
    x = np.asarray(x, float); x = x[x > 0]; res = []
    for dn in ["norm", "lognorm", "gamma", "weibull_min"]:
        dist = getattr(stats, dn)
        try:
            p = dist.fit(x, floc=0) if dn != "norm" else dist.fit(x)
            ll = dist.logpdf(x, *p).sum(); k = len(p) - (1 if dn != "norm" else 0)
            ks = stats.kstest(x, dn, args=p).pvalue
            res.append(dict(variavel=nome, dist=dn, params=[round(float(v), 4) for v in p], AIC=2 * k - 2 * ll, KS_p=ks, n=len(x)))
        except Exception: pass
    r = pd.DataFrame(res).sort_values("AIC"); r["melhor"] = [True] + [False] * (len(r) - 1); return r
fits = [melhor(du[(du.refeicao == "almoco") & (du.dia_sem < 5)].n, "demanda almoço seg-sex"),
        melhor(du[(du.refeicao == "jantar") & (du.dia_sem < 5)].n, "demanda jantar seg-sex"),
        melhor([5.12, 16.67, 12.58, 9.80, 7.36, 4.94], "CT proteína+guarnição (s) n=6"),
        melhor([42.14, 48.05, 69.51, 50.57, 41.18, 58.66], "CT arroz+feijão+salada (s) n=6")]
for f in ["arroz branco", "feijão"]:
    fits.append(melhor(prod[(prod.familia == f) & prod.completo & (prod.refeicao == "almoco")].qtd_produzida_kg.dropna(), f"lote {f} almoço (kg)"))
fits = pd.concat(fits); fits["params"] = fits.params.astype(str); fits.round(3).to_csv(T_DEM / "planning_distribution_fits.csv", index=False)
print(fits[fits.melhor][["variavel", "dist", "params", "KS_p", "n"]])

# ---------- 5. product mix ----------
mix = prod[prod.valido].groupby(["refeicao", "familia"]).agg(kg=("qtd_produzida_kg", "sum"), sobra=("sobra_limpa_kg", "sum"), pratos=("preparacao", "count"))
mix["sobra_%"] = (mix.sobra / mix.kg * 100).round(1); mix.round(1).to_csv(T_PROD / "planning_family_mix.csv")
cat_veg = prod[prod.familia.str.startswith("mistura")].groupby(["refeicao", "familia"]).qtd_produzida_kg.sum().unstack()
print(cat_veg.assign(pct_veg=cat_veg["mistura vegetariana"] / cat_veg.sum(axis=1) * 100).round(1))

# ---------- charts ----------
def save(n): plt.tight_layout(); plt.savefig(OUT / n, dpi=140); plt.close()
FAM_EN = {"arroz branco": "white rice", "arroz integral": "brown rice", "feijão": "beans", "mistura carne": "meat dish", "guarnição": "side dish", "salada": "salad", "mistura vegetariana": "vegetarian dish",
          "bovina": "beef", "frango": "chicken", "peixe": "fish", "suína": "pork"}
MEAL_EN = {"almoco": "lunch", "jantar": "dinner", "cafe": "breakfast"}
METHOD_EN = {"naive_sem_ant": "naive (previous week)", "media_3_sem": "3-week mean", "suav_exp_dia_sem": "exp. smoothing by weekday"}
fig, ax = plt.subplots(figsize=(8, 4.5)); fc_en = fc.assign(refeicao=fc.refeicao.map(MEAL_EN), metodo=fc.metodo.map(METHOD_EN)); sns.barplot(data=fc_en, x="refeicao", y="MAPE_pct", hue="metodo", ax=ax)
ax.set(title="Forecast error (MAPE %) - Mon-Fri, excluding holidays", xlabel="service", ylabel="MAPE (%)"); ax.legend(title="method"); save("forecast_error_mape.png")

fig, ax = plt.subplots(figsize=(10, 5))
bx = prod[prod.completo & prod.qtd_produzida_kg.notna()].assign(familia=lambda d: d.familia.map(FAM_EN), refeicao=lambda d: d.refeicao.map(MEAL_EN))
sns.boxplot(data=bx, x="familia", y="qtd_produzida_kg", hue="refeicao", ax=ax)
ax.set(title="Lot size (kg) by family", ylabel="kg", xlabel="family"); ax.legend(title="service"); plt.xticks(rotation=20); save("lots_by_family.png")

json.dump({"dias_completos": cnt.groupby("refeicao").completo.agg(["sum", "count"]).to_dict(),
           "linhas_sobra_maior_prod": int(prod.sobra_maior_que_prod.sum())}, open(AUD / "planning_quality.json", "w"), indent=1)
