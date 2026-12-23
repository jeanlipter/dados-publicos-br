# Sonda 2 da API aberta do TCE-CE (SIM): formato de exercicio e data_referencia_doc, com município real (Abaiara=002)
import requests
B = "https://api-dados-abertos.tce.ce.gov.br/sim"
out = ["# TCE-CE SIM — sonda 2\n"]
def get(path, **p):
    p.setdefault("$format", "json"); p.setdefault("$count", 2)
    try:
        r = requests.get(f"{B}/{path}", params=p, timeout=180)
        return r.status_code, r.text[:3500]
    except Exception as e:
        return "ERRO", str(e)[:300]
for path in ["notas_empenhos", "notas_pagamentos", "pagamentos_liquidacoes"]:
    for ex in ["202500", "2025", "202501"]:
        for ref in [None, "202501", "2025-01", "01/2025", "2025-01-01"]:
            p = {"codigo_municipio": "002", "exercicio_orcamento": ex}
            if ref: p["data_referencia_doc"] = ref
            s, t = get(path, **p)
            out.append(f"## {path} {p} → {s}\n```\n{t[:1500 if len(t)>60 else 200]}\n```")
            if s == 200 and '"elements":[]' not in t: break
        else:
            continue
        break
for path in ["contratos", "licitantes_fornecedores_bens_servicos"]:
    for a, b in [("20250101", "20250131"), ("2025-01-01", "2025-01-31"), ("01/01/2025", "31/01/2025")]:
        s, t = get(path, codigo_municipio="002", data_inicio=a, data_fim=b)
        out.append(f"## {path} {a} → {s}\n```\n{t[:1500]}\n```")
        if s == 200: break
open("relatorios/sondar_ce_sim2.md", "w").write("\n".join(out))
