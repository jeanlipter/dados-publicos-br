# Sonda (só estrutura): contratos públicos do Sacop, na API de dados abertos documentada do TCE-MA. Nenhum dado de pessoa é gravado.
import requests, json
H = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia publica)", "Accept": "application/json"}
B = "https://tce-api.apps.tcema.tc.br"
out = []
x = requests.get(B + "/v3/api-docs", headers=H, timeout=60)
out.append("api-docs st=%d tipo=%s len=%d" % (x.status_code, x.headers.get("content-type"), len(x.content)))
try: spec = x.json()
except Exception: spec = {"paths": {}}; out.append(" ".join(x.text.split())[:300])
for p in ("/sacop/contrato", "/sacop/fornecedor", "/sacop/ente"):
    for par in spec["paths"].get(p, {}).get("get", {}).get("parameters", []):
        out.append("%s param %s %s" % (p, par["name"], json.dumps(par.get("schema"))[:200]))
        ref = (par.get("schema") or {}).get("$ref", "").split("/")[-1]
        if ref: out.append("    campos: " + ", ".join(spec["components"]["schemas"][ref].get("properties", {})))
def formato(x, n=0):
    if isinstance(x, dict): return {k: (formato(v, n + 1) if isinstance(v, (dict, list)) else type(v).__name__) for k, v in x.items()}
    if isinstance(x, list): return ["%d itens" % len(x)] + ([formato(x[0], n + 1)] if x and n < 3 else [])
    return type(x).__name__
for p, q in (("/sacop/contrato", {}), ("/sacop/contrato", {"page": 0, "size": 5}), ("/sacop/contrato", {"page": 0, "size": 5, "ano": 2025}), ("/sacop/fornecedor", {"page": 0, "size": 5})):
    try:
        r = requests.get(B + p, params=q, headers=H, timeout=90)
        corpo = r.json() if "json" in r.headers.get("content-type", "") else None
        out.append("%s %s st=%d len=%d" % (p, q, r.status_code, len(r.content)))
        if r.ok: out.append(json.dumps(formato(corpo))[:2500])
        else: out.append(str(corpo)[:300])
        if r.ok and isinstance(corpo, dict):
            out.append(str({k: corpo.get(k) for k in ("totalElements", "totalPages", "total") if k in corpo}))
    except Exception as e:
        out.append("%s erro %s" % (p, type(e).__name__))
open("relatorios/sondar_sacop.md", "w").write("\n".join(out)); print("\n".join(out))
