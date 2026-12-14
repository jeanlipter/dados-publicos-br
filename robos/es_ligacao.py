"""ES: liga emenda PIX federal recebida pela prefeitura (Portal da Transparência) ao que ela pagou com a fonte 706 (TCE-ES)."""
import pandas as pd, glob, unicodedata, re, os
def norm(s): return re.sub(r"\s+", " ", unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().upper()).strip()
out = ["# ES — emenda PIX: o que chegou x o que a prefeitura pagou e para quem\n",
       "Recebido: Portal da Transparência (emendas individuais, transferências especiais, favorecido prefeitura).",
       "Pago: TCE-ES, empenhos com fonte 706 (Transferência Especial da União), pago no ano + restos a pagar pagos.\n"]
rec = []
for ano in (2023, 2024, 2025, 2026):
    f = f"site_dados/cidades_{ano}.csv.gz"
    if not os.path.exists(f): continue
    d = pd.read_csv(f, sep=None, engine="python")
    es = d[d.cidade.astype(str).str.startswith("ES|") & d.tipo_emenda.astype(str).str.contains("Especiais") & (d.categoria == "Prefeitura e órgãos da cidade")]
    g = es.groupby("cidade").valor.sum().rename("recebido").reset_index(); g["ano"] = ano; rec.append(g)
rec = pd.concat(rec); rec["mun"] = rec.cidade.str.split("|").str[1].map(norm)
pag = []
for f in sorted(glob.glob("site_dados/es/emendas_pix_pagamentos_*.csv.gz")):
    ano = int(re.search(r"(\d{4})", f).group(1)); p = pd.read_csv(f, sep=";", dtype=str)
    for c in ["Empenhada", "Liquidada", "Paga", "RPNPPago", "RPPPago"]: p[c] = pd.to_numeric(p[c], errors="coerce").fillna(0)
    p["ano"] = ano; p["mun"] = p.EsferaAdministrativa.map(norm); pag.append(p)
pag = pd.concat(pag); pag["pago_total"] = pag.Paga + pag.RPNPPago + pag.RPPPago
p706 = pag[pag.CodigoFonteReduzida.astype(str).str.endswith("706")]
porcid = p706.groupby(["ano", "mun"]).pago_total.sum().rename("pago").reset_index()
m = rec[["ano", "mun", "recebido"]].merge(porcid, on=["ano", "mun"], how="outer").fillna({"recebido": 0, "pago": 0})
m.to_csv("site_dados/es_pix_recebido_x_pago.csv.gz", index=False, sep=";", compression="gzip")
out.append("## Por ano\n\n" + m.groupby("ano").agg(cidades_receberam=("recebido", lambda s: (s > 0).sum()), cidades_pagaram=("pago", lambda s: (s > 0).sum()), recebido=("recebido", "sum"), pago=("pago", "sum")).to_markdown(floatfmt=",.2f"))
sem = sorted(set(porcid.mun) - set(rec.mun)); out.append(f"\nCidades que pagaram com fonte 706 mas não aparecem recebendo (nome diferente ou recurso de anos anteriores): {sem}")
tot = m.groupby("mun")[["recebido", "pago"]].sum(); tot["ainda_nao_pago"] = tot.recebido - tot.pago
out.append("\n## Cidades com mais dinheiro de emenda PIX ainda não pago (2023 a 2026)\n\n" + tot.sort_values("ainda_nao_pago", ascending=False).head(15).to_markdown(floatfmt=",.2f"))
emp = p706[p706.CodigoCredorFornecedor != "CPF oculto"].groupby(["CodigoCredorFornecedor", "NomeCredorFornecedor"]).agg(pago=("pago_total", "sum"), cidades=("mun", "nunique")).sort_values("pago", ascending=False)
emp.reset_index().to_csv("site_dados/es_pix_empresas.csv.gz", index=False, sep=";", compression="gzip")
out.append("\n## Quem mais recebeu dinheiro de emenda PIX das prefeituras do ES\n\n" + emp.head(15).to_markdown(floatfmt=",.2f"))
out.append("\n## Para que foi (função)\n\n" + p706.groupby("DescricaoFuncao").pago_total.sum().sort_values(ascending=False).head(10).to_frame().to_markdown(floatfmt=",.2f"))
open("relatorios/es_ligacao.md", "w").write("\n".join(out) + "\n"); print("\n".join(out))
