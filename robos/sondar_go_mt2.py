import requests, re, html
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120", "Accept": "application/json,text/html"}
out = ["# Garimpeiro 2 — CKAN de GO e MT + SISLOG (GO)\n"]
for b in ["https://dadosabertos.go.gov.br", "https://dadosabertos.mt.gov.br"]:
    for q in ["emenda", "emendas parlamentares", "transferencia municipios"]:
        try:
            r = requests.get(f"{b}/api/3/action/package_search", params={"q": q, "rows": 10}, headers=UA, timeout=90)
            try:
                js = r.json()["result"]; out.append(f"\n## {b} · “{q}” → {js['count']}")
                for p in js["results"]:
                    out.append(f"- **{p['name']}** — {p.get('title')}")
                    for rs in p.get("resources", [])[:5]: out.append(f"  - {rs.get('id')} · {rs.get('name')} · {rs.get('format')} · {rs.get('url')}")
            except Exception: out.append(f"\n## {b} · {q} → {r.status_code} não-JSON: {r.text[:300]}")
        except Exception as e: out.append(f"\n## {b} · {q} ERRO {type(e).__name__}")
r = requests.get("https://sislog.go.gov.br/EmendasParlamentares/RelatorioIndicacaoAlteracao", headers=UA, timeout=120); t = r.text
urls = sorted(set(re.findall(r'url\s*:\s*["\']([^"\']+)["\']', t) + re.findall(r'["\'](/EmendasParlamentares/[A-Za-z/]+)["\']', t)))
out.append(f"\n## SISLOG GO → {r.status_code}\nEndereços internos: {urls[:30]}")
for u in urls[:8]:
    try:
        x = requests.get("https://sislog.go.gov.br" + u if u.startswith("/") else u, headers=UA, timeout=90)
        out.append(f"\n### {u} → {x.status_code} {len(x.content):,}\n```\n{x.text[:800]}\n```")
    except Exception as e: out.append(f"{u} ERRO {e}")
open("relatorios/sonda_go_mt2.md", "w").write("\n".join(out))
