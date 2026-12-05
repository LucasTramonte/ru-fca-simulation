"""Defines products and machines from the production data (dish names + kg).
1) profile of each family (kg, variety, lot, leftover);
2) equipment of each dish by name keyword (verifiable assumption, rules below);
3) clustering of families by equipment profile -> suggests the 3 products;
4) load per machine (kg per service) -> suggests the machines.
Usage (from the project root): python -I scripts/09_products_machines.py"""
import re, pathlib
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.cluster.hierarchy import linkage, fcluster

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "figures" / "support"
DATA = ROOT / "data"; BASE, AUD = DATA / "base", DATA / "audit"
T_DEM, T_PROD, T_SOB, T_BUF, T_COZ = (DATA / "tables" / n for n in ("demand", "production", "leftover", "buffet", "kitchen"))
for _d in (BASE, AUD, T_DEM, T_PROD, T_SOB, T_BUF, T_COZ): _d.mkdir(parents=True, exist_ok=True)
p = pd.read_csv(BASE / "production_with_families.csv")
p = p[p.completo & p.qtd_produzida_kg.notna()].copy()       # complete days, with production reported
p["s"] = p.preparacao.str.lower()

# ---------- equipment by keyword (rice, beans and salad follow the family) ----------
def equipamento(r):
    f, s = r.familia, r.s
    if f.startswith("arroz"): return "Caldeirão a vapor"
    if f == "feijão": return "Panela de pressão"
    if f == "salada": return "Bancada fria"
    if re.search(r"empanad|frit|milanesa|palha|bravas", s): return "Fritadeira"
    if re.search(r"assad|gratin|lasanha|pizzaiolo|forno", s): return "Forno"
    if f in ("mistura carne", "mistura vegetariana"):
        return "Fogão e chapa"                                   # sauces, stews, grilled and sauteed dishes
    if re.search(r"refogad|saut|salsa|alho|virado|abobrinha italiana|ervas|legumes na|couve", s): return "Fogão e chapa"
    return "Caldeirão a vapor"                                   # puree, cream, polenta, pasta, gnocchi, couscous, quibebe
p["equip"] = p.apply(equipamento, axis=1)
EQ = ["Caldeirão a vapor", "Panela de pressão", "Fogão e chapa", "Forno", "Fritadeira", "Bancada fria"]

# ---------- 1) profile by family ----------
nserv = p.groupby(["data", "refeicao"]).ngroups
v = p[p.valido].assign(pct=lambda x: x.sobra_limpa_kg / x.qtd_produzida_kg * 100)
fam = p.groupby("familia").agg(kg=("qtd_produzida_kg", "sum"), linhas=("data", "size"), pratos_distintos=("s", "nunique"),
                               lote_medio_kg=("qtd_produzida_kg", "mean"), lote_cv=("qtd_produzida_kg", lambda x: x.std() / x.mean()))
fam["pct_massa"] = fam.kg / fam.kg.sum() * 100
fam["itens_por_servico"] = fam.linhas / nserv
sob = v.groupby("familia").apply(lambda d: d.sobra_limpa_kg.sum() / d.qtd_produzida_kg.sum() * 100, include_groups=False)
fam["sobra_pct"] = sob
fam = fam.sort_values("kg", ascending=False).round(2); fam.to_csv(T_COZ / "products_family_profile.csv"); print(fam.to_string())

# ---------- 2) family x equipment (kg) ----------
fe = p.pivot_table(index="familia", columns="equip", values="qtd_produzida_kg", aggfunc="sum", fill_value=0).reindex(columns=EQ, fill_value=0)
fe_pct = fe.div(fe.sum(axis=1), axis=0) * 100
fe.round(0).to_csv(T_COZ / "products_family_x_equipment_kg.csv"); print("\n% of each family's kg in each equipment\n", fe_pct.round(0).to_string())

# ---------- 3) clustering of families by equipment profile ----------
Z = linkage(fe_pct.values, "average")
grp = pd.Series(fcluster(Z, 3, "maxclust"), index=fe_pct.index, name="grupo")
print("\nHierarchical clustering (3 groups) by equipment profile:\n", grp.sort_values().to_string())

# ---------- 4) load per machine: kg per service ----------
m = p.pivot_table(index=["data", "refeicao"], columns="equip", values="qtd_produzida_kg", aggfunc="sum", fill_value=0).reindex(columns=EQ, fill_value=0)
carga = m.groupby(level="refeicao").mean().T.round(1); carga["pct_massa_total"] = (m.sum() / m.values.sum() * 100).round(1).reindex(carga.index)
carga["dias_com_uso_pct"] = ((m > 0).mean() * 100).round(0).reindex(carga.index)
carga.to_csv(T_COZ / "products_load_per_machine.csv"); print("\nkg per service in each machine (mean) and % of mass\n", carga.to_string())

# ---------- support figure (grayscale) ----------
plt.rcParams.update({"font.family": "serif", "font.size": 8})
fig, ax = plt.subplots(figsize=(6.3, 2.8)); left = np.zeros(len(fe_pct)); order = fe_pct.index
for eq, h, c in zip(EQ, ["", "//", "..", "xx", "\\\\", "--"], ["0.15", "0.45", "0.75", "1.0", "0.6", "0.9"]):
    ax.barh([{"arroz branco": "white rice", "arroz integral": "brown rice", "feijão": "beans", "mistura carne": "meat dish", "guarnição": "side dish", "salada": "salad", "mistura vegetariana": "vegetarian dish"}.get(o, o) for o in order], fe_pct.loc[order, eq], left=left, color=c, edgecolor="0", hatch=h, label={"Caldeirão a vapor": "Steam kettle", "Panela de pressão": "Pressure cooker", "Fogão e chapa": "Stove and griddle", "Forno": "Oven", "Fritadeira": "Fryer", "Bancada fria": "Cold bench"}.get(eq, eq), linewidth=0.5); left += fe_pct.loc[order, eq].values
ax.set_xlabel("% of the family's kg processed in each equipment"); ax.legend(ncol=3, fontsize=6.5, loc="upper center", bbox_to_anchor=(0.5, 1.28), frameon=False)
plt.tight_layout(); plt.savefig(OUT / "family_x_equipment.png", dpi=200); plt.close()

# ---------- 5) load per machine in each real service (real kg and dishes; capacity, cycle and setup = ASSUMPTIONS) ----------
# frying (2.7% of mass) is aggregated into the stove/griddle to keep 5 machines
p["maq"] = p.equip.replace({"Fritadeira": "Fogão e chapa"})
PREM = {  # kg per batch, modal cycle (min), setup between dishes (min)
    "Caldeirão a vapor": (60, 40, 8), "Panela de pressão": (50, 70, 12), "Fogão e chapa": (20, 30, 10),
    "Forno": (30, 50, 10), "Bancada fria": (15, 25, 5)}
JANELA_PROD = 240  # minutes available to produce before opening (ASSUMPTION to be confirmed)
rows = []
for (d, r), g in p.groupby(["data", "refeicao"]):
    for mq, (cap, cic, st) in PREM.items():
        x = g[g.maq == mq]
        if x.empty: rows.append(dict(data=d, refeicao=r, maquina=mq, kg=0, pratos=0, lotes=0, carga_min=0)); continue
        lotes = int(np.ceil(x.qtd_produzida_kg / cap).sum())
        rows.append(dict(data=d, refeicao=r, maquina=mq, kg=x.qtd_produzida_kg.sum(), pratos=len(x), lotes=lotes,
                         carga_min=lotes * cic + (len(x) - 1) * st))
L = pd.DataFrame(rows); L["util_pct"] = L.carga_min / JANELA_PROD * 100
resumo = L.groupby(["refeicao", "maquina"]).agg(kg_medio=("kg", "mean"), pratos_medio=("pratos", "mean"), lotes_medio=("lotes", "mean"),
                                                 carga_min_media=("carga_min", "mean"), util_media_pct=("util_pct", "mean"),
                                                 util_p90_pct=("util_pct", lambda s: s.quantile(.9)), util_max_pct=("util_pct", "max"),
                                                 servicos_acima_100_pct=("util_pct", lambda s: (s > 100).mean() * 100)).round(1)
resumo.to_csv(T_COZ / "products_machine_load_service.csv"); L.round(1).to_csv(T_COZ / "products_machine_load_per_service_rows.csv", index=False)
print("\nLOAD PER MACHINE (production window 240 min = assumption)\n", resumo.to_string())

# ---------- 6) implied minimum capacity (kg/h) each machine needs for the restaurant to have delivered the services ----------
# Independent of cycle and batch size: kg per service (data) / production window (assumption). Windows of 180, 240 and 300 min.
kgserv = p.groupby(["data", "refeicao", "maq"]).qtd_produzida_kg.sum().unstack("maq", fill_value=0).reindex(columns=list(PREM), fill_value=0)
rows = []
for r in ["almoco", "jantar", "ambos"]:
    k = kgserv if r == "ambos" else kgserv.xs(r, level="refeicao")
    for mq in PREM:
        s = k[mq]
        row = dict(refeicao=r, maquina=mq, servicos=len(s), kg_medio=s.mean(), kg_p95=s.quantile(.95), kg_max=s.max())
        for w in (180, 240, 300): row[f"kgh_min_p95_janela{w}"] = s.quantile(.95) / (w / 60)
        row["kgh_min_max_janela240"] = s.max() / 4
        rows.append(row)
C = pd.DataFrame(rows).round(1); C.to_csv(T_COZ / "products_min_capacity_kgh.csv", index=False)
print("\nIMPLIED MINIMUM CAPACITY (kg/h)\n", C[C.refeicao == "ambos"].to_string())
