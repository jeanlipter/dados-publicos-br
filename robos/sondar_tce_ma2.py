"""MA: le os grupos da documentacao publica da API do TCE-MA (Sinc Fiscal e Sacop) e marca quais rotas pedem login.
Testa so rotas publicas (sem Authorization), com 1 pagina pequena."""
import json, requests
from urllib.parse import quote
H = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia publica)"}
B = "https://tce-api.apps.tcema.tc.br"
out = ["# TCE-MA — grupos da API\n"]
for g in ["Sacop", "Sinc Fiscal 2025"]:
    r = requests.get(f"{B}/v3/api-docs/{quote(g)}", headers=H, timeout=60)
    out.append(f"\n## {g} → HTTP {r.status_code}")
    if not r.ok: continue
    j = r.json()
    for p, ops in list(j.get("paths", {}).items())[:80]:
        for m, op in ops.items():
            ps = [x.get("name") for x in op.get("parameters", [])]
            login = "Authorization" in ps
            out.append(f"- {'🔒' if login else '🌐'} {m.upper()} {p} {ps}")
    sch = j.get("components", {}).get("schemas", {})
    for nome in [k for k in sch if k.lower() in ("request", "pageable", "contratofiltro")][:3]:
        out.append(f"\nEsquema {nome}: {json.dumps(sch[nome].get('properties', {}), ensure_ascii=False)[:800]}")
for rota in ["/sacop/ente?nome=CAXIAS", "/sacop/contrato?page=0&size=2", "/sacop/fornecedor?page=0&size=2"]:
    try:
        r = requests.get(B + rota, headers=H, timeout=60)
        out.append(f"\nTeste {rota} → HTTP {r.status_code}: {r.text[:600]}")
    except Exception as e:
        out.append(f"\nTeste {rota} → erro {e}")
open("relatorios/tce_ma_api2.md", "w").write("\n".join(out) + "\n")
print("\n".join(out)[:9000])
