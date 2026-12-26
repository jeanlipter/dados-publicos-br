"""Do pagamento à obra em todos os estados ligados: pares cidade×empresa pagos com emenda PIX × contratos municipais no PNCP."""
import pandas as pd, glob, re, unicodedata, os
def norm(s): return re.sub(r"\s+", " ", unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().upper().replace("-", " ").replace("'", " ")).strip()
def dig(s): return re.sub(r"\D", "", str(s))
pn = []
for f in sorted(glob.glob("dl/dados-pncp/*.csv.gz")):
    try: d = pd.read_csv(f, sep=";", dtype=str, usecols=lambda c: c in ["controle", "assinatura", "esfera", "municipio", "uf", "fornecedor_id", "objeto", "valor_global", "categoria"])
    except Exception: continue
    pn.append(d[d.esfera == "M"])
pn = pd.concat(pn).drop_duplicates("controle")
pn["cnpj"] = pn.fornecedor_id.map(dig); pn["mun"] = pn.municipio.map(norm); pn["v"] = pd.to_numeric(pn.valor_global, errors="coerce")
out = ["# Do pagamento à obra — emenda PIX → empresa → contrato no PNCP, por estado\n",
       "Um par cidade×empresa conta como “com contrato” quando a mesma prefeitura tem contrato no PNCP com o mesmo CNPJ (2023–2026).\n",
       "| UF | Pares cidade×empresa | Pago a empresas com emenda PIX | Com contrato no PNCP | % do dinheiro |", "|---|---|---|---|---|"]
det = []
for f in sorted(f for f in glob.glob("site_dados/*_pix_pares.csv.gz") if re.fullmatch(r"[a-z]{2}_pix_pares\.csv\.gz", os.path.basename(f))):
    uf = os.path.basename(f)[:2].upper()
    pr = pd.read_csv(f, sep=";", dtype={"cnpj": str}); pr["cnpj"] = pr.cnpj.map(dig).str.zfill(14)
    pu = pn[pn.uf == uf]
    chave = set(zip(pu.mun, pu.cnpj))
    pr["tem"] = [(a, b) in chave for a, b in zip(pr.mun, pr.cnpj)]
    out.append(f"| {uf} | {len(pr):,} | R$ {pr.pago.sum():,.2f} | R$ {pr[pr.tem].pago.sum():,.2f} | {pr[pr.tem].pago.sum()/max(pr.pago.sum(),1):.0%} |")
    m = pr[pr.tem].merge(pu[["mun", "cnpj", "controle", "assinatura", "objeto", "v", "categoria"]], on=["mun", "cnpj"])
    m.insert(0, "uf", uf); det.append(m)
    top = pr.sort_values("pago", ascending=False).head(8)
    linhas = []
    for _, r in top.iterrows():
        cs = m[(m.mun == r.mun) & (m.cnpj == r.cnpj)].sort_values("v", ascending=False).head(1)
        obj = f"{str(cs.objeto.iloc[0])[:120]} (R$ {cs.v.iloc[0]:,.0f})" if len(cs) else "— sem contrato no PNCP"
        linhas.append(f"| {r.mun} | {str(r.empresa)[:40]} | R$ {r.pago:,.2f} | {obj} |")
    det_txt = f"\n### {uf} — maiores pagamentos\n\n| Cidade | Empresa | Pago com emenda | Contrato no PNCP |\n|---|---|---|---|\n" + "\n".join(linhas)
    out.append("<!--det-->" + det_txt)
tab = [l for l in out if not l.startswith("<!--det-->")]
dets = [l.replace("<!--det-->", "") for l in out if l.startswith("<!--det-->")]
pd.concat(det).to_csv("site_dados/pix_obras_estados.csv.gz", sep=";", index=False)
open("relatorios/obras_estados.md", "w").write("\n".join(tab + dets) + "\n"); print("\n".join(tab))
