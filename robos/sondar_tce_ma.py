"""MA: le a documentacao publica (swagger) da API de dados abertos do TCE-MA."""
import json, requests
H = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia publica)"}
B = "https://tce-api.apps.tcema.tc.br"
out = ["# TCE-MA — API de dados abertos\n"]
for u in [f"{B}/v3/api-docs", f"{B}/v3/api-docs/swagger-config", f"{B}/v2/api-docs"]:
    try:
        r = requests.get(u, headers=H, timeout=60)
        out.append(f"\n## {u} → HTTP {r.status_code} ({len(r.text)} chars)")
        if r.ok and r.text.strip().startswith("{"):
            j = r.json()
            if "paths" in j:
                for p, ops in j["paths"].items():
                    for m, op in ops.items():
                        params = [x.get("name") for x in op.get("parameters", [])]
                        out.append(f"- {m.upper()} {p} — {op.get('summary') or op.get('operationId','')} {params}")
            else:
                out.append(json.dumps(j)[:1500])
    except Exception as e:
        out.append(f"{u}: {e}")
open("relatorios/tce_ma_api.md", "w").write("\n".join(out) + "\n")
print("\n".join(out)[:9000])
