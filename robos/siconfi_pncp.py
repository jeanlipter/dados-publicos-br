"""Brasil inteiro: gasto da emenda PIX por cidade e ano (Siconfi) × empresas com contrato na mesma prefeitura (PNCP).
Não afirma que o dinheiro da emenda pagou aquele contrato: mostra as empresas contratadas pela prefeitura para o mesmo tipo de gasto, no mesmo período."""
import pandas as pd, glob, re, unicodedata
def norm(s): return re.sub(r"\s+", " ", unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().upper().replace("-", " ").replace("'", " ")).strip()
def dig(s): return re.sub(r"\D", "", str(s))
S = pd.read_csv("site_dados/siconfi_pix_mun.csv.gz", sep=";", dtype={"ibge": str, "natureza": str})
S["mun_n"] = S.mun.map(norm)
S["obra"] = S.natureza.fillna("").str.startswith("4490")
g = S.groupby(["uf", "ibge", "mun", "mun_n", "ano"]).agg(pago=("pago", "sum"), empenhado=("empenhado", "sum")).reset_index()
go = S[S.obra].groupby(["ibge", "ano"]).pago.sum().rename("pago_obras")
g = g.join(go, on=["ibge", "ano"]).fillna({"pago_obras": 0})
pn = []
for f in sorted(glob.glob("dl/dados-pncp/*.csv.gz")):
    try: d = pd.read_csv(f, sep=";", dtype=str, usecols=lambda c: c in ["controle", "assinatura", "esfera", "municipio", "uf", "fornecedor_id", "fornecedor_nome", "objeto", "valor_global", "categoria"])
    except Exception: continue
    pn.append(d[d.esfera == "M"])
pn = pd.concat(pn).drop_duplicates("controle")
pn["cnpj"] = pn.fornecedor_id.map(dig); pn = pn[pn.cnpj.str.len() == 14]  # só empresas
pn["mun_n"] = pn.municipio.map(norm); pn["v"] = pd.to_numeric(pn.valor_global, errors="coerce").fillna(0)
pn["ano"] = pd.to_numeric(pn.assinatura.str[:4], errors="coerce")
OB = re.compile(r"OBRA|PAVIMENT|CONSTRU|REFORMA|AMPLIA|ENGENHARIA|DRENAGEM|RECAPE|ASFALT|PONTE", re.I)
pn["obra"] = pn.objeto.fillna("").str.contains(OB) | pn.categoria.fillna("").str.contains(r"obra|engenharia", case=False)
nomecol = "fornecedor_nome" if "fornecedor_nome" in pn else None
ob = pn[pn.obra]
# empresas com contrato de obra na prefeitura no mesmo ano ou no anterior
ob2 = pd.concat([ob, ob.assign(ano=ob.ano + 1)])
emp = ob2.groupby(["uf", "mun_n", "ano", "cnpj"] + ([nomecol] if nomecol else [])).agg(valor=("v", "sum"), n=("controle", "nunique")).reset_index()
m = g[g.pago_obras > 0].merge(emp, on=["uf", "mun_n", "ano"], how="left")
m.to_csv("site_dados/siconfi_pncp_obras.csv.gz", sep=";", index=False, compression="gzip")
CH = set(zip(emp.uf, emp.mun_n, emp.ano))
cob = g[g.pago_obras > 0].copy(); cob["tem"] = [(a, b, c) in CH for a, b, c in zip(cob.uf, cob.mun_n, cob.ano)]
out = ["# Emenda PIX (Siconfi) × empresas contratadas para obras (PNCP), Brasil inteiro\n",
       "Atenção: liga a prefeitura e o ano, não o real exato. Onde o Tribunal de Contas ou o portal da prefeitura dá o pagamento, o site usa o pagamento.\n",
       f"Cidades-ano com emenda PIX paga em obras: {len(cob):,} · com pelo menos um contrato de obra no PNCP no mesmo período: {cob.tem.sum():,} ({cob.tem.mean():.0%})",
       f"Dinheiro da emenda PIX pago em obras: R$ {cob.pago_obras.sum()/1e9:,.2f} bi · em cidades com contrato de obra no PNCP: R$ {cob[cob.tem].pago_obras.sum()/1e9:,.2f} bi\n",
       "| UF | Pago em obras (R$ mi) | Cidades-ano | Com contrato de obra no PNCP |", "|---|---|---|---|"]
for uf, x in cob.groupby("uf"):
    out.append(f"| {uf} | {x.pago_obras.sum()/1e6:,.1f} | {len(x)} | {x.tem.mean():.0%} |")
out.append("\n## Cidades com muito dinheiro de emenda em obras e nenhum contrato de obra no PNCP (vira pergunta)\n")
sem = cob[~cob.tem].sort_values("pago_obras", ascending=False).head(25)
out += [f"- {r.mun} ({r.uf}), {r.ano}: R$ {r.pago_obras:,.0f} pagos em obras com emenda PIX" for r in sem.itertuples()]
open("relatorios/siconfi_pncp.md", "w").write("\n".join(out) + "\n")
