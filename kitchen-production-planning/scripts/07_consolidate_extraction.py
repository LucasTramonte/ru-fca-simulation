"""Consolidates the extraction of the production PDFs (lunch and dinner, Sep-Oct 2026).
Inputs: v1_initial_transcription (dish names), independent_reextraction (values, new reading at native resolution)
        and resolved_*.csv (decision on the 43 rows where the two readings differed).
Output: data/base/lunch.csv and dinner.csv with columns
        data, refeicao, preparacao, qtd_produzida_kg, sobra_limpa_kg, confianca, nota
Usage: python -I 07_consolidate_extraction.py"""
import pathlib
import pandas as pd
ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"; BASE, AUD = DATA / "base", DATA / "audit"
T_DEM, T_PROD, T_SOB, T_BUF, T_COZ = (DATA / "tables" / n for n in ("demand", "production", "leftover", "buffet", "kitchen"))
for _d in (BASE, AUD, T_DEM, T_PROD, T_SOB, T_BUF, T_COZ): _d.mkdir(parents=True, exist_ok=True)
V1 = AUD / "v1_initial_transcription"; RE = AUD / "independent_reextraction"
nova = {"almoco": pd.concat([pd.read_csv(RE / "lunch_set.csv"), pd.read_csv(RE / "lunch_out.csv")], ignore_index=True),
        "jantar": pd.concat([pd.read_csv(RE / "dinner_set.csv"), pd.read_csv(RE / "dinner_out.csv")], ignore_index=True)}
nova["jantar"] = nova["jantar"][nova["jantar"].preparacao.str.upper() != "SEM EXPEDIENTE"].reset_index(drop=True)
res = pd.concat([pd.read_csv(RE / "resolved_lunch.csv"), pd.read_csv(RE / "resolved_dinner.csv")], ignore_index=True)
res = {(r.ref, r.data, int(r.pos)): r for r in res.itertuples()}
FILES = {"almoco": "lunch.csv", "jantar": "dinner.csv"}   # meal value -> English file name
for ref in ("almoco", "jantar"):
    antigo = pd.read_csv(V1 / FILES[ref]); n = nova[ref]; out = []
    for d in sorted(set(antigo.data)):
        a = antigo[antigo.data == d].reset_index(drop=True); b = n[n.data == d].reset_index(drop=True)
        assert len(a) == len(b), (ref, d, len(a), len(b))
        incompleto = len(a) < 6
        for i in range(len(a)):
            prod, sobra, conf = b.qtd_produzida_kg[i], b.sobra_limpa_kg[i], "alta"
            nota = [] if pd.isna(b.nota[i]) else [str(b.nota[i])]
            r = res.get((ref, d, i + 1))
            if r is not None:
                prod, sobra, conf = r.prod_final, r.sobra_final, r.confianca
                if isinstance(r.obs, str): nota.append("arbitragem: " + r.obs)
            if pd.notna(prod) and pd.notna(sobra) and sobra > prod: nota.append("sobra>produzido na fonte")
            if incompleto: nota.append("dia incompleto na fonte")
            out.append(dict(data=d, refeicao=ref, preparacao=a.preparacao[i], qtd_produzida_kg=prod, sobra_limpa_kg=sobra,
                            confianca=conf, nota="; ".join(nota)))
    df = pd.DataFrame(out); df.to_csv(BASE / FILES[ref], index=False)
    print(ref, len(df), "rows,", df.data.nunique(), "days | confidence:", df.confianca.value_counts().to_dict(),
          "| leftover>produced:", int(df.nota.str.contains("sobra>produzido").sum()), "| incomplete days:", sorted(df[df.nota.str.contains("incompleto")].data.unique()))
