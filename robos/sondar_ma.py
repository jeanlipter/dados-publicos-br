import requests, json, re
UA = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"}
out = ["# MA — API do TCE-MA\n"]
for u in ["https://tce-api.apps.tcema.tc.br/v3/api-docs", "https://tce-api.apps.tcema.tc.br/v2/api-docs", "https://tce-api.apps.tcema.tc.br/swagger-ui/swagger-initializer.js", "https://tce-api.apps.tcema.tc.br/v3/api-docs/swagger-config"]:
    try:
        r = requests.get(u, headers=UA, timeout=120); out.append(f"\n## {u} → {r.status_code} {len(r.content):,}")
        try:
            js = r.json()
            if "paths" in js:
                for p, ms in js["paths"].items():
                    for m, d in ms.items():
                        out.append(f"- {m.upper()} {p} · {[x.get('name') for x in d.get('parameters', [])]}")
            else: out.append("```\n" + json.dumps(js)[:1500] + "\n```")
        except Exception: out.append("```\n" + r.text[:1200] + "\n```")
    except Exception as e: out.append(f"\n## {u} ERRO {e}")
open("relatorios/ma_sonda.md", "w").write("\n".join(out) + "\n")
