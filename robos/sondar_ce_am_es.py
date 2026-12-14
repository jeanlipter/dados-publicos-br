import requests, re, json
UA = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"}
out = ["# CE, AM, ES — detalhes\n"]
def g(u, **kw):
    r = requests.get(u, headers=UA, timeout=120, **kw); return r
# CE: achar o arquivo da especificação no swagger
try:
    base = "https://api-dados-abertos.tce.ce.gov.br/sim/"
    h = g(base).text
    js = re.findall(r'src=["\']([^"\']+\.js)["\']', h)
    out.append(f"## CE scripts: {js}")
    for s in js:
        t = g(base + s.lstrip("./")).text
        m = re.findall(r'url:\s*["\']([^"\']+)["\']', t)
        if m: out.append(f"spec em {s}: {m}")
        for u in m:
            spec = g(u if u.startswith("http") else base + u.lstrip("./")).json()
            for p, ms in spec.get("paths", {}).items():
                for mm, d in ms.items():
                    out.append(f"- {mm.upper()} {p} · {[x.get('name') for x in d.get('parameters', []) if isinstance(x, dict)]}")
except Exception as e: out.append(f"CE ERRO {e}")
# AM: amostra de despesa por município
try:
    r = g("https://econtasapi.tce.am.gov.br/consulta/despesa", params={"num_ano": 2025, "num_periodo": 1, "cod_municipio": 1})
    out.append(f"\n## AM consulta/despesa → {r.status_code} {len(r.content):,}\n```\n{r.text[:1500]}\n```")
except Exception as e: out.append(f"AM ERRO {e}")
# ES: busca no CKAN por despesas municipais do TCE-ES
try:
    r = g("https://dados.es.gov.br/api/3/action/package_search", params={"q": "tcees despesas municipios", "rows": 20}).json()
    for p in r["result"]["results"]:
        out.append(f"- ES {p['name']} · {p['title']} · recursos {len(p.get('resources', []))}")
except Exception as e: out.append(f"ES ERRO {e}")
open("relatorios/ce_am_es.md", "w").write("\n".join(out) + "\n")
