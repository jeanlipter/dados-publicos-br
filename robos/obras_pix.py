"""Último elo: empresa que recebeu dinheiro de emenda PIX da prefeitura → contrato no PNCP (o que foi contratado: obra, serviço, compra)."""
import pandas as pd, glob, re, unicodedata
def norm(s): return re.sub(r"\s+", " ", unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().upper().replace("-", " ")).strip()
def dig(s): return re.sub(r"\D", "", str(s))
out = ["# Do pagamento à obra — empresas pagas com emenda PIX × contratos no PNCP\n"]
# PNCP municipal
pn = []
for f in sorted(glob.glob("dl/dados-pncp/*.csv.gz")):
    try: d = pd.read_csv(f, sep=";", dtype=str, usecols=lambda c: c in ["controle", "assinatura", "esfera", "orgao", "municipio", "uf", "fornecedor_id", "fornecedor", "tipo", "categoria", "objeto", "valor_global", "emenda"])
    except Exception: continue
    pn.append(d[d.esfera == "M"])
pn = pd.concat(pn).drop_duplicates("controle")
pn["cnpj"] = pn.fornecedor_id.map(dig); pn["mun"] = pn.municipio.map(norm); pn["v"] = pd.to_numeric(pn.valor_global, errors="coerce")
out.append(f"Contratos municipais no PNCP (2023–2026): {len(pn):,}")
ce = pn[pn.emenda.fillna("") != ""]
out.append(f"Contratos municipais que o próprio órgão marcou como emenda parlamentar: {len(ce):,} · R$ {ce.v.sum():,.2f}")
out.append("\nPor UF (marcados como emenda):\n" + ce.groupby("uf").v.agg(["count", "sum"]).sort_values("sum", ascending=False).head(27).to_markdown(floatfmt=",.2f"))
ce.to_csv("site_dados/pncp_contratos_marcados_emenda.csv.gz", sep=";", index=False)
# ES: pares cidade × empresa pagos com fonte 706
pag = []
for f in sorted(glob.glob("dl/dados-es/emendas_pix_pagamentos_*.csv.gz")):
    p = pd.read_csv(f, sep=";", dtype=str); p = p[p.CodigoFonteReduzida.astype(str).str.endswith("706")]
    for c in ["Paga", "RPNPPago", "RPPPago"]: p[c] = pd.to_numeric(p[c], errors="coerce").fillna(0)
    p["pago"] = p.Paga + p.RPNPPago + p.RPPPago; pag.append(p)
pag = pd.concat(pag); pag["cnpj"] = pag.CodigoCredorFornecedor.map(dig); pag["mun"] = pag.EsferaAdministrativa.map(norm)
pares = pag[pag.cnpj.str.len() == 14].groupby(["mun", "cnpj", "NomeCredorFornecedor"]).pago.sum().reset_index()
pes = pn[pn.uf == "ES"]
m = pares.merge(pes[["mun", "cnpj", "controle", "assinatura", "objeto", "v", "categoria"]], on=["mun", "cnpj"], how="left")
achou = m.dropna(subset=["controle"])
cob = pares.assign(tem=pares.set_index(["mun", "cnpj"]).index.isin(achou.set_index(["mun", "cnpj"]).index))
out.append(f"\n## ES\nPares cidade × empresa pagos com emenda PIX: {len(pares):,} · R$ {pares.pago.sum():,.2f}")
out.append(f"Com contrato achado no PNCP: {cob.tem.sum():,} pares · R$ {cob[cob.tem].pago.sum():,.2f} ({cob[cob.tem].pago.sum()/max(pares.pago.sum(),1):.0%} do dinheiro)")
m.to_csv("site_dados/es_pix_obras.csv.gz", sep=";", index=False)
top = cob.sort_values("pago", ascending=False).head(20)
linhas = []
for _, r in top.iterrows():
    cs = achou[(achou.mun == r.mun) & (achou.cnpj == r.cnpj)].sort_values("v", ascending=False).head(2)
    obj = " | ".join(f"{str(o)[:110]} (R$ {v:,.0f})" for o, v in zip(cs.objeto, cs.v)) or "— sem contrato no PNCP"
    linhas.append(f"| {r.mun} | {r.NomeCredorFornecedor[:40]} | R$ {r.pago:,.2f} | {obj} |")
out.append("\n| Cidade | Empresa | Pago com emenda PIX | Contrato no PNCP (objeto) |\n|---|---|---|---|\n" + "\n".join(linhas))
open("relatorios/obras_pix.md", "w").write("\n".join(out) + "\n"); print("\n".join(out)[:5000])
