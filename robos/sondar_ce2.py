import requests, yaml, json
UA = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"}
B = "https://api-dados-abertos.tce.ce.gov.br/sim/"
out = ["# CE — amostra da API do TCE-CE\n"]
spec = yaml.safe_load(requests.get(B + "openapi_prod.yaml", headers=UA, timeout=120).text)
out.append("servers: " + str(spec.get("servers")))
for p in ["/municipios", "/notas_empenhos", "/notas_pagamentos", "/liquidacoes"]:
    d = spec["paths"][p]["get"]
    out.append(f"\n## {p}\nparams: " + json.dumps([(x.get("name"), x.get("required"), (x.get("schema") or {}).get("type"), (x.get("description") or "")[:120]) for x in d.get("parameters", [])], ensure_ascii=False))
base = (spec.get("servers") or [{"url": B}])[0]["url"].rstrip("/")
def g(p, **kw):
    r = requests.get(base + p, params=kw, headers=UA, timeout=300); return r
r = g("/municipios"); out.append(f"\nmunicipios → {r.status_code} {r.text[:600]}")
try:
    js = r.json(); lst = js.get("data", js) if isinstance(js, dict) else js
    if isinstance(lst, dict): lst = lst.get("data") or list(lst.values())[0]
    out.append(f"n municipios: {len(lst)}"); cod = lst[0]["codigo_municipio"]
except Exception as e:
    out.append(f"erro lendo municipios {e}"); cod = "057"
for p in ["/notas_empenhos", "/notas_pagamentos"]:
    for kw in [dict(codigo_municipio=cod, exercicio_orcamento="202400"), dict(codigo_municipio=cod, exercicio_orcamento="2024"), dict(codigo_municipio=cod, exercicio_orcamento="202400", data_referencia_doc="202403")]:
        r = g(p, **kw, **{"$count": "true"}); out.append(f"\n{p} {kw} → {r.status_code} {len(r.content):,}\n```\n{r.text[:1500]}\n```")
open("relatorios/ce_amostra.md", "w").write("\n".join(out) + "\n")
