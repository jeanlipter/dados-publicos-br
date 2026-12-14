"""ES: empenhos dos 78 municípios capixabas (TCE-ES, dados.es.gov.br, conjunto tcees-empenho)."""
import os, io, re, zipfile, requests
import pandas as pd
UA = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"}
ANOS = (os.environ.get("ANOS") or "2026 2025 2024 2023").split()
os.makedirs("site_dados/es", exist_ok=True); os.makedirs("relatorios", exist_ok=True)
out = ["# ES — empenhos das prefeituras (TCE-ES)\n", "Fonte: https://dados.es.gov.br/dataset/tcees-empenho\n"]
p = requests.get("https://dados.es.gov.br/api/3/action/package_show", params={"id": "tcees-empenho"}, headers=UA, timeout=120).json()["result"]
def e_pf(doc):
    d = re.sub(r"\D", "", str(doc))
    return len(d) == 11 or "*" in str(doc)
for ano in ANOS:
    recs = [r for r in p["resources"] if re.search(rf"-{ano}(\.zip)?$", r.get("name", "")) or re.search(rf"-\d-{ano}", r.get("name", ""))]
    if not recs:
        out.append(f"\n## {ano}: nenhum arquivo"); continue
    partes, n, tot, cols_vistos = [], 0, {}, None
    for r in recs:
        b = requests.get(r["url"], headers=UA, timeout=1800).content
        if b[:2] == b"PK":
            z = zipfile.ZipFile(io.BytesIO(b)); b = z.read(z.namelist()[0])
        for ch in pd.read_csv(io.BytesIO(b), sep=";", encoding="latin-1", dtype=str, chunksize=300_000):
            if cols_vistos is None:
                cols_vistos = list(ch.columns)
                c_doc = next((c for c in ch.columns if re.search(r"cpf|cnpj|documento", c, re.I) and re.search(r"credor|favorec|benefic|fornec", c, re.I)), None) or next((c for c in ch.columns if re.search(r"cpf|cnpj", c, re.I)), None)
                c_nome = next((c for c in ch.columns if re.search(r"nome", c, re.I) and re.search(r"credor|favorec|benefic|fornec", c, re.I)), None)
                c_vals = [c for c in ch.columns if re.search(r"^valor", c, re.I)]
                out.append(f"\n## {ano}\nColunas usadas: credor={c_doc} / {c_nome} · valores={c_vals}")
            n += len(ch)
            for c in c_vals:
                ch[c] = pd.to_numeric(ch[c].str.replace(",", ".", regex=False), errors="coerce").fillna(0)
                tot[c] = tot.get(c, 0.0) + ch[c].sum()
            keys = [c for c in ["UnidadeGestora", "EsferaAdministrativa", c_doc, c_nome, "DescricaoFuncao"] if c and c in ch.columns]
            pf = ch[c_doc].map(e_pf) if c_doc else pd.Series(False, index=ch.index)
            if c_doc: ch.loc[pf, c_doc] = "CPF oculto"
            if c_nome: ch.loc[pf, c_nome] = "Pessoa física"
            ch[keys] = ch[keys].fillna("(não informado)")
            partes.append(ch.groupby(keys)[c_vals].sum())
    g = pd.concat(partes).groupby(level=list(range(len(keys)))).sum().reset_index()
    g.to_csv(f"site_dados/es/empenhos_{ano}.csv.gz", index=False, sep=";", compression="gzip")
    out.append(f"Arquivos: {len(recs)} · linhas: {n:,} · unidades: {g['UnidadeGestora'].nunique() if 'UnidadeGestora' in g else '?'} · cidades: {g['EsferaAdministrativa'].nunique() if 'EsferaAdministrativa' in g else '?'}")
    for c in c_vals:
        out.append(f"{c}: total R$ {tot[c]:,.2f} · resumo R$ {g[c].sum():,.2f} · diferença R$ {abs(g[c].sum()-tot[c]):,.2f}")
    open("relatorios/es_prefeituras.md", "w").write("\n".join(out) + "\n")
out.append(f"\nTodas as colunas do arquivo: {cols_vistos}")
open("relatorios/es_prefeituras.md", "w").write("\n".join(out) + "\n")
print("\n".join(out))
