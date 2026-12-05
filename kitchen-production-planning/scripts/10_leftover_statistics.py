"""Leftover by dish CATEGORY (meat type, side dish type, families), with rate, 95% CI and tests.
Why not by dish: 5 fixed dishes (rice, beans) appear ~58x each; the other 187 dishes have a median of 1x.
Ranking by kg measures frequency x volume, not "what is left over the most".
CI: bootstrap by service (date + meal) to respect the dependence between dishes of the same service.
Usage (from the project root, after 03 and 08): python -I scripts/10_leftover_statistics.py"""
import re, pathlib, itertools
import numpy as np, pandas as pd
from scipy import stats
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUTR = ROOT / "figures" / "report"
DATA = ROOT / "data"; BASE, AUD = DATA / "base", DATA / "audit"
T_DEM, T_PROD, T_SOB, T_BUF, T_COZ = (DATA / "tables" / n for n in ("demand", "production", "leftover", "buffet", "kitchen"))
for _d in (BASE, AUD, T_DEM, T_PROD, T_SOB, T_BUF, T_COZ): _d.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(42); NB = 2000
p = pd.read_csv(BASE / "production_with_families.csv", parse_dates=["data"])
ref = pd.read_csv(BASE / "daily_meals.csv", parse_dates=["data"]).melt(id_vars="data", value_vars=["almoco", "jantar"], var_name="refeicao", value_name="usuarios")
v = p[p.valido].merge(ref, on=["data", "refeicao"], how="left"); v["pct"] = v.sobra_limpa_kg / v.qtd_produzida_kg * 100
v["servico"] = v.data.dt.strftime("%Y-%m-%d") + v.refeicao

# ---------- categories ----------
def tipo_carne(r):
    if r.familia != "mistura carne": return None
    s = r.preparacao.lower()
    if re.search(r"til[aá]pia|peixe|merluza|salm", s): return "peixe"
    if re.search(r"frango|sassami|sobrecoxa|coxa|peito", s): return "frango"
    if re.search(r"su[ií]n|bisteca|lombo|pernil|lingui|copa", s): return "suína"
    if re.search(r"carne|bife|bovin|patinho|picadinho|alm[oô]ndega|goulash|hamb|ac[eé]m|alcatra|costela", s): return "bovina"
    return "outra"
def tipo_guarn(r):
    if r.familia != "guarnição": return None
    s = r.preparacao.lower()
    if re.search(r"macarr|nhoque|ravi[oó]li|lasanha|espaguete", s): return "massa"
    if re.search(r"pur[eê]|creme|polenta|quibebe|mingau", s): return "cremosa (purê, creme, polenta)"
    if re.search(r"batata|bravas|palha|frit", s): return "batata e fritura"
    if re.search(r"cuscuz|feij|fradinho|tropeiro|lentilha|gr[aã]o|farofa|virado", s): return "grãos, cuscuz, virado"
    return "legumes e verduras"
v["carne"] = v.apply(tipo_carne, axis=1); v["guarn"] = v.apply(tipo_guarn, axis=1)
print("meat dishes without a defined type ('outra'):", v[v.carne == "outra"].preparacao.unique().tolist())

# ---------- weighted rate with CI (bootstrap by service) ----------
def taxa_ic(d):
    g = d.groupby("servico")[["qtd_produzida_kg", "sobra_limpa_kg"]].sum(); n = len(g)
    P, S = g.qtd_produzida_kg.values, g.sobra_limpa_kg.values
    est = S.sum() / P.sum() * 100; idx = rng.integers(0, n, (NB, n)); bs = S[idx].sum(1) / P[idx].sum(1) * 100
    return est, np.percentile(bs, 2.5), np.percentile(bs, 97.5)
def tabela(col, nome):
    rows = []
    for c, d in v[v[col].notna()].groupby(col):
        e, lo, hi = taxa_ic(d)
        rows.append(dict(grupo=nome, categoria=c, linhas=len(d), servicos=d.servico.nunique(), pratos_distintos=d.preparacao.nunique(),
                         produzido_kg=d.qtd_produzida_kg.sum(), sobra_kg=d.sobra_limpa_kg.sum(), sobra_pct=e, ic95_inf=lo, ic95_sup=hi, mediana_linha_pct=d.pct.median()))
    return pd.DataFrame(rows)
v["familia_cat"] = v.familia.replace({"arroz branco": "arroz branco", "feijão": "feijão"})
T = pd.concat([tabela("familia", "família"), tabela("carne", "tipo de carne"), tabela("guarn", "tipo de guarnição")]).round(2)
T.to_csv(T_SOB / "leftover_categories_ci.csv", index=False); print("\n", T.to_string())

# ---------- tests ----------
def kw(col, nome):
    d = v[v[col].notna()]; gs = [x.pct.values for _, x in d.groupby(col) if len(x) >= 5]
    h, pv = stats.kruskal(*gs); print(f"\nKruskal-Wallis, leftover % per row across {nome}: H={h:.2f}, p={pv:.3f} ({len(gs)} groups with n>=5)")
    cats = [c for c, x in d.groupby(col) if len(x) >= 5]; pares = []
    for a, b in itertools.combinations(cats, 2):
        u = stats.mannwhitneyu(d[d[col] == a].pct, d[d[col] == b].pct); pares.append((a, b, u.pvalue))
    pares.sort(key=lambda x: x[2]); m = len(pares)
    for i, (a, b, pv) in enumerate(pares): pares[i] = (a, b, pv, min(1, pv * (m - i)))   # Holm (approx. step-down)
    for a, b, pv, ph in pares[:4]: print(f"   {a} x {b}: raw p={pv:.3f}, Holm p={ph:.3f}")
    return dict(teste=nome, H=h, p=pv)
res = [kw("carne", "tipos de carne"), kw("guarn", "tipos de guarnição")]
d = v[v.familia.isin(["arroz branco", "arroz integral", "feijão", "salada", "mistura carne", "mistura vegetariana", "guarnição"])]
res.append(kw("familia", "famílias"))

# ---------- regression with controls (shift, dish volume, daily demand), CI by service bootstrap ----------
def ols(d, cat, ref_cat):
    X = pd.get_dummies(d[cat]).drop(columns=ref_cat).astype(float)
    X["jantar"] = (d.refeicao == "jantar").astype(float); X["log_kg"] = np.log(d.qtd_produzida_kg); X["usuarios_mil"] = d.usuarios / 1000
    X.insert(0, "const", 1.0); y = d.pct.values; cols = X.columns; X = X.values
    b = np.linalg.lstsq(X, y, rcond=None)[0]; sv = d.servico.values; us = np.unique(sv); grp = {s: np.where(sv == s)[0] for s in us}; bs = []
    for _ in range(1000):
        ix = np.concatenate([grp[s] for s in rng.choice(us, len(us))]); bs.append(np.linalg.lstsq(X[ix], y[ix], rcond=None)[0])
    bs = np.array(bs); return pd.DataFrame(dict(coef_pp=b, ic95_inf=np.percentile(bs, 2.5, 0), ic95_sup=np.percentile(bs, 97.5, 0)), index=cols).round(2)
OLS_NAMES = {"carne": "meat", "guarn": "side"}   # column -> English file-name suffix
for col, refc, nome in [("carne", "bovina", "meat"), ("guarn", "legumes e verduras", "side dish")]:
    dd = v[v[col].notna() & v.usuarios.notna()]; R = ols(dd, col, refc)
    R.to_csv(T_SOB / f"leftover_regression_{OLS_NAMES[col]}.csv"); print(f"\nRegression of leftover % per row, {nome} dish (reference: {refc}); coefficients in percentage points\n", R.to_string())

# ---------- meat x side dish combinations in the same service ----------
sv = v.groupby("servico")
rows = []
for s, g in sv:
    c, gu = g[g.carne.notna() & (g.carne != "outra")], g[g.guarn.notna()]
    if len(c) == 1 and len(gu) >= 1:
        for t in gu.guarn.unique():
            x = gu[gu.guarn == t]; rows.append(dict(servico=s, carne=c.carne.iloc[0], guarn=t, pct_carne=c.pct.iloc[0], pct_guarn=x.sobra_limpa_kg.sum() / x.qtd_produzida_kg.sum() * 100))
C = pd.DataFrame(rows)
tab_n = C.pivot_table(index="carne", columns="guarn", values="pct_guarn", aggfunc="size", fill_value=0)
tab_g = C.pivot_table(index="carne", columns="guarn", values="pct_guarn", aggfunc="mean").round(1)
print("\nCombinations: number of services per cell\n", tab_n.to_string(), "\n\nMean leftover % of the side dish by meat type of the day\n", tab_g.to_string())
tab_n.to_csv(T_SOB / "leftover_combinations_n.csv"); tab_g.to_csv(T_SOB / "leftover_combinations_pct_side.csv")
for alvo, col in [("pct_guarn", "carne"), ("pct_carne", "guarn")]:
    gs = [x[alvo].values for _, x in C.groupby(col) if len(x) >= 5]
    if len(gs) > 1: h, pv = stats.kruskal(*gs); print(f"Kruskal-Wallis: {alvo} by {col} of the other dish: H={h:.2f}, p={pv:.3f}")
print("cells with n >= 5:", int((tab_n >= 5).sum().sum()), "of", tab_n.size)

# ---------- figure: rate with CI + kg (grayscale) ----------
plt.rcParams.update({"font.family": "serif", "font.size": 8})
sub = T[T.grupo.isin(["tipo de carne", "família"]) & ~T.categoria.isin(["outra"])].copy()
sub = sub.sort_values("sobra_pct")
fig, axs = plt.subplots(1, 2, figsize=(6.3, 3.0), gridspec_kw={"width_ratios": [1.25, 1]}, sharey=True)
y = np.arange(len(sub)); FAM_EN = {"arroz branco": "white rice", "arroz integral": "brown rice", "feijão": "beans", "mistura carne": "meat dish", "guarnição": "side dish", "salada": "salad", "mistura vegetariana": "vegetarian dish", "bovina": "beef", "frango": "chicken", "peixe": "fish", "suína": "pork"}
lab = [f"{FAM_EN.get(c, c)} (n={n})" for c, n in zip(sub.categoria, sub.linhas)]
axs[0].barh(y, sub.sobra_pct, color=["0.35" if g == "família" else "0.75" for g in sub.grupo], edgecolor="0", linewidth=.5)
axs[0].errorbar(sub.sobra_pct, y, xerr=[sub.sobra_pct - sub.ic95_inf, sub.ic95_sup - sub.sobra_pct], fmt="none", ecolor="0", capsize=2, lw=.8)
axs[0].set_yticks(y); axs[0].set_yticklabels(lab); axs[0].set_xlabel("leftover (% of produced), 95% CI"); axs[0].set_title("(a) Leftover rate", fontsize=8)
axs[1].barh(y, sub.sobra_kg, color=["0.35" if g == "família" else "0.75" for g in sub.grupo], edgecolor="0", linewidth=.5); axs[1].set_xlabel("total leftover (kg)"); axs[1].set_title("(b) Leftover volume", fontsize=8)
from matplotlib.patches import Patch
axs[1].legend(handles=[Patch(fc="0.35", ec="0", label="family"), Patch(fc="0.75", ec="0", label="meat type (part of \"meat dish\")")], fontsize=6, loc="lower right", frameon=False)
plt.tight_layout(); plt.savefig(OUTR / "fig3_leftover_categories.png", dpi=200); plt.close()
