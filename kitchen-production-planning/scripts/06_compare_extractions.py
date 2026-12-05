"""Compares the old transcription (data/base/lunch.csv, dinner.csv) with the new one (independent re-extraction).
Usage: python -I 06_compare_extractions.py <folder_with_new_csvs>
Output: data/audit/extraction_comparison.csv (row by row) and a summary on the terminal."""
import sys, pathlib, difflib
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"; BASE, AUD = DATA / "base", DATA / "audit"
T_DEM, T_PROD, T_SOB, T_BUF, T_COZ = (DATA / "tables" / n for n in ("demand", "production", "leftover", "buffet", "kitchen"))
for _d in (BASE, AUD, T_DEM, T_PROD, T_SOB, T_BUF, T_COZ): _d.mkdir(parents=True, exist_ok=True)
NEW = pathlib.Path(sys.argv[1])

def norm(s): return " ".join(str(s).lower().split())
old = {"almoco": pd.read_csv(BASE / "lunch.csv"), "jantar": pd.read_csv(BASE / "dinner.csv")}
new = {"almoco": pd.concat([pd.read_csv(NEW / "lunch_set.csv"), pd.read_csv(NEW / "lunch_out.csv")]),
       "jantar": pd.concat([pd.read_csv(NEW / "dinner_set.csv"), pd.read_csv(NEW / "dinner_out.csv")])}
new["jantar"] = new["jantar"][new["jantar"].preparacao.str.upper() != "SEM EXPEDIENTE"]
rows = []
for ref in old:
    o, n = old[ref].copy(), new[ref].copy()
    for d in sorted(set(o.data) | set(n.data)):
        a, b = o[o.data == d].reset_index(drop=True), n[n.data == d].reset_index(drop=True)
        sm = difflib.SequenceMatcher(a=[norm(x) for x in a.preparacao], b=[norm(x) for x in b.preparacao], autojunk=False)
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            if tag == "equal":
                for i, j in zip(range(i1, i2), range(j1, j2)):
                    pa, sa, pb, sb = a.qtd_produzida_kg[i], a.sobra_limpa_kg[i], b.qtd_produzida_kg[j], b.sobra_limpa_kg[j]
                    same = (pd.isna(pa) and pd.isna(pb) or pa == pb) and (pd.isna(sa) and pd.isna(sb) or sa == sb)
                    rows.append(dict(refeicao=ref, data=d, prato=a.preparacao[i], prod_antigo=pa, sobra_antiga=sa, prod_novo=pb, sobra_nova=sb,
                                     status="igual" if same else "valor_diferente", nota=b.nota[j] if "nota" in b else ""))
            else:
                for i in range(i1, i2): rows.append(dict(refeicao=ref, data=d, prato=a.preparacao[i], prod_antigo=a.qtd_produzida_kg[i], sobra_antiga=a.sobra_limpa_kg[i], status="so_no_antigo"))
                for j in range(j1, j2): rows.append(dict(refeicao=ref, data=d, prato=b.preparacao[j], prod_novo=b.qtd_produzida_kg[j], sobra_nova=b.sobra_limpa_kg[j], status="so_no_novo", nota=b.nota[j] if "nota" in b else ""))
r = pd.DataFrame(rows); r.to_csv(AUD / "extraction_comparison.csv", index=False)
print(r.groupby(["refeicao", "status"]).size().unstack(fill_value=0))
print("\nDays with discrepancies:"); dv = r[r.status != "igual"].groupby(["refeicao", "data"]).size(); print(dv.to_string())
