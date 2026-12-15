"""Cidade de São Paulo: empenhos (empenhado, liquidado, pago) da Prefeitura — dados.prefeitura.sp.gov.br, conjunto “empenhos”."""
import requests, io, re, os
import pandas as pd
UA = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"}
os.makedirs("site_dados/sp_capital", exist_ok=True)
out = ["# Cidade de São Paulo — empenhos da Prefeitura (dados abertos)\n"]
pk = requests.get("https://dados.prefeitura.sp.gov.br/api/3/action/package_show", params={"id": "empenhos"}, headers=UA, timeout=120).json()["result"]
res = [r for r in pk["resources"] if str(r.get("format", "")).upper() == "CSV" and not re.search(r"dicion", r["name"], re.I)]
out.append("Arquivos: " + "; ".join(r["name"] for r in res))
tudo = []
for r in res:
    try:
        c = requests.get(r["url"], headers=UA, timeout=900).content
        for enc in ("utf-8-sig", "latin-1"):
            try: d = pd.read_csv(io.BytesIO(c), sep=None, engine="python", dtype=str, encoding=enc); break
            except Exception: d = None
        out.append(f"\n## {r['name']}: {len(d):,} linhas · colunas: {list(d.columns)}")
        d["_arquivo"] = r["name"]; tudo.append(d)
    except Exception as e: out.append(f"\n## {r['name']} ERRO {e}"[:300])
d = pd.concat(tudo, ignore_index=True)
cf = next((c for c in d.columns if re.search(r"fonte", c, re.I) and re.search(r"desc|nome|ds_|txt", c, re.I)), next((c for c in d.columns if re.search(r"fonte", c, re.I)), None))
cc = next((c for c in d.columns if re.search(r"cpf|cnpj|credor.*(cod|num|doc)|cd_credor|cnpj_cpf", c, re.I)), None)
cn = next((c for c in d.columns if re.search(r"(nome|nm|razao|txt).*(credor|fornec)|credor$", c, re.I)), None)
out.append(f"\nColuna de fonte: {cf} · documento do credor: {cc} · nome do credor: {cn}")
if cf: out.append("\nFontes mais comuns:\n" + d[cf].value_counts().head(40).to_string())
if cf:
    em = d[d[cf].astype(str).str.contains(r"emenda|transfer[eê]ncia especial|706", case=False, regex=True)]
    out.append(f"\nLinhas com fonte de emenda/transferência especial: {len(em):,}")
    out.append(em.head(15).to_markdown(index=False)[:6000])
    if cc:
        doc = d[cc].astype(str).str.replace(r"\D", "", regex=True)
        d.loc[doc.str.len() <= 11, cc] = "CPF oculto"
        if cn: d.loc[doc.str.len() <= 11, cn] = "Pessoa física"
d.to_csv("site_dados/sp_capital/empenhos.csv.gz", sep=";", index=False)
open("relatorios/sp_capital.md", "w").write("\n".join(out) + "\n")
