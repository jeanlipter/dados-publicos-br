import requests, re, json
UA = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"}
out = ["# Sonda: cidade do Rio, MS, DF, ES (contratos)\n"]
def ck(base, q):
    try:
        r = requests.get(f"{base}/api/3/action/package_search", params={"q": q, "rows": 10}, headers=UA, timeout=90); js = r.json()["result"]
        out.append(f"\n## {base} · “{q}” → {js['count']}")
        for p in js["results"]:
            out.append(f"- **{p['name']}** — {p.get('title')}")
            for rs in p.get("resources", [])[:5]: out.append(f"  - {rs.get('name')} · {rs.get('format')} · {rs.get('url')}")
    except Exception as e: out.append(f"\n## {base} {q} ERRO {type(e).__name__} {str(e)[:120]}")
for b, qs in [("https://www.data.rio", ["despesa", "empenho"]), ("https://dadosabertos.rio.rj.gov.br", ["despesa"]),
              ("https://dados.es.gov.br", ["contratos municipios", "tcees contratos"]), ("https://dados.df.gov.br", ["emendas parlamentares"]),
              ("https://dados.ms.gov.br", ["emendas parlamentares", "transferencias municipios"])]:
    for q in qs: ck(b, q)
for u in ["https://contasrio.rio.rj.gov.br/ContasRio/", "https://transparencia.ms.gov.br/", "https://www.transparencia.df.gov.br/#/downloads"]:
    try:
        r = requests.get(u, headers=UA, timeout=90); links = sorted(set(re.findall(r'href="([^"]+)"', r.text)))
        out.append(f"\n## {u} → {r.status_code}\n" + "\n".join("- " + l for l in links if re.search(r"dado|abert|csv|zip|despes|empenh|download|emenda|api", l, re.I))[:2000])
    except Exception as e: out.append(f"\n## {u} ERRO {type(e).__name__}")
open("relatorios/sonda_rio_ms_df_es.md", "w").write("\n".join(out))
