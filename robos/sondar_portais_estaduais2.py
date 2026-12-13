import re, json, requests
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131 Safari/537.36"}
out = ["# Portais estaduais — segunda sonda\n"]
def show(nome, u, n=3000):
    try:
        r = requests.get(u, headers=UA, timeout=90)
        out.append(f"\n## {nome} — {u} → {r.status_code} {r.headers.get('content-type')} {len(r.text):,}")
        links = sorted(set(re.findall(r'(?:href|src|url)\s*[=:]\s*["\']([^"\']+)["\']', r.text)))
        bons = [l for l in links if re.search(r"emenda|\.csv|\.json|\.xlsx|\.zip|api|download|base", l, re.I)]
        out.extend(f"- {l}" for l in bons[:50])
        if "json" in (r.headers.get("content-type") or "") or r.text.lstrip()[:1] in "[{":
            out.append("```\n" + r.text[:n] + "\n```")
        return r
    except Exception as e:
        out.append(f"\n## {nome}: {type(e).__name__}: {e}")
show("GO painel", "https://transparencia.go.gov.br/wp-content/uploads/sites/2/painel/emendasParlamentares.php")
show("GO api", "https://transparencia.go.gov.br/api-de-dados-abertos/")
for b in ["https://dados.cl.df.gov.br", "http://dadosabertos.cl.df.gov.br"]:
    try:
        js = requests.get(b + "/api/3/action/package_search", params={"q": "emenda", "rows": 20}, headers=UA, timeout=60).json()["result"]
        out.append(f"\n## DF CLDF {b}: {js['count']} conjuntos")
        for p in js["results"]:
            out.append(f"- {p['title']} · " + "; ".join(f"{r.get('format')} {r.get('url')}" for r in p.get('resources', [])[:6]))
        break
    except Exception as e:
        out.append(f"\n## DF CLDF {b}: {type(e).__name__}: {e}")
show("MT downloads", "https://www.transparencia.mt.gov.br/downloads-de-bases")
show("CE emendas", "https://transparencia.ce.gov.br/portal-da-transparencia/despesas/emendas-parlamentares")
show("CE dados abertos", "https://transparencia.ce.gov.br/portal-da-transparencia/dados-abertos/conjuntos-de-dados?locale=pt-BR")
open("relatorios/portais_estaduais2.md", "w").write("\n".join(out) + "\n")
print("\n".join(out)[:9000])
