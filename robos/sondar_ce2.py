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
    js = r.json(); lst = js["elements"]
    out.append(f"n municipios: {len(lst)}"); cod = [x for x in lst if x["nome_municipio"] == "FORTALEZA"][0]["codigo_municipio"] if any(x["nome_municipio"] == "FORTALEZA" for x in lst) else lst[5]["codigo_municipio"]
except Exception as e:
    out.append(f"erro lendo municipios {e}"); cod = "057"
for p in ["/notas_empenhos", "/notas_pagamentos"]:
    for kw in [dict(exercicio_orcamento="2024", data_referencia_doc="202403"), dict(exercicio_orcamento="202400", data_referencia_doc="202403"), dict(exercicio_orcamento="2024", data_referencia_doc="20240301"), dict(exercicio_orcamento="2024", data_referencia_doc="2024")]:
        r = g(p, codigo_municipio=cod, **kw, **{"$count": 5}); out.append(f"\n{p} {kw} → {r.status_code} {len(r.content):,}\n```\n{r.text[:1800]}\n```")
open("relatorios/ce_amostra.md", "w").write("\n".join(out) + "\n")
