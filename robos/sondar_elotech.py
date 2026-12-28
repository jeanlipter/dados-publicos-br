# Sonda (só estrutura): parâmetros e campos da API pública "Web Services" Elotech /empenhos/lista (documentada para uso externo).
import requests, urllib3, json
urllib3.disable_warnings()
H = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia publica)"}
b = "https://guaratuba.oxy.elotech.com.br/portaltransparencia-api"
S = requests.get(b + "/v3/api-docs", headers=H, timeout=60, verify=False).json()
out = ["servers: %s" % S.get("servers"), "paths: %s" % list(S["paths"])]
op = S["paths"]["/empenhos/lista"]
for m, d in op.items():
    out.append("%s params: %s" % (m, [(p.get("name"), p.get("in"), p.get("required"), (p.get("schema") or {}).get("type")) for p in d.get("parameters", [])]))
    out.append("resp: %s" % json.dumps(d.get("responses", {}))[:600])
for k, v in S.get("components", {}).get("schemas", {}).items():
    out.append("schema %s: %s" % (k, list((v.get("properties") or {}).keys())[:40]))
print("\n".join(out)); open("relatorios/sondar_elotech.md", "w").write("\n".join(out))
