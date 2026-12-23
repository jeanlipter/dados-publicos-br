# Sonda a API aberta do TCE-CE (SIM): campos de empenho e pagamento, para achar a fonte de emenda
import requests, json
B = "https://api-dados-abertos.tce.ce.gov.br/sim"
out = ["# TCE-CE SIM — campos\n"]
def get(path, **p):
    p.setdefault("$format", "json"); p.setdefault("$count", 3)
    try:
        r = requests.get(f"{B}/{path}", params=p, timeout=120)
        return r.status_code, r.text[:6000]
    except Exception as e:
        return "ERRO", str(e)[:300]
s, t = get("municipios", **{"$count": 400})
out.append(f"## municipios {s}\n```\n{t[:800]}\n```")
cod = None
try:
    d = json.loads(t); d = d.get("data", d) if isinstance(d, dict) else d
    if isinstance(d, dict): d = next(v for v in d.values() if isinstance(v, list))
    cod = next(m["codigo_municipio"] for m in d if "SOBRAL" in str(m.get("nome_municipio","")).upper())
except Exception as e:
    out.append(f"parse: {e}")
out.append(f"cod Sobral: {cod}")
for path in ["notas_empenhos", "notas_pagamentos", "pagamentos_liquidacoes", "movimentacoes_fontes_recursos", "contratos", "contratados"]:
    for extra in [{"exercicio_orcamento": "202500"}, {"exercicio_orcamento": "2025"}, {"data_inicio": "2025-01-01", "data_fim": "2025-01-31"}]:
        s, t = get(path, codigo_municipio=cod or "001", **extra)
        out.append(f"## {path} {extra} → {s}\n```\n{t[:2500]}\n```")
        if s == 200 and len(t) > 50: break
open("relatorios/sondar_ce_sim.md", "w").write("\n".join(out))
