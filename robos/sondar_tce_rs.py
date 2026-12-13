import requests
UA = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"}
out = ["# TCE-RS — despesa por empenhos\n"]
js = requests.get("https://dados.tce.rs.gov.br/api/3/action/package_search", params={"q": '"Despesa orçamentária por empenhos"', "rows": 50}, headers=UA, timeout=60).json()["result"]
out.append(f"conjuntos: {js['count']}")
for p in js["results"][:50]:
    rs = p.get("resources", [])
    out.append(f"- {p['title']} · {p['name']} · {len(rs)} arquivos · " + "; ".join(f"{r.get('format')} {r.get('size')} {r['url']}" for r in rs[:3]))
open("relatorios/tce_rs_sonda.md", "w").write("\n".join(out) + "\n")
print("\n".join(out)[:7000])
