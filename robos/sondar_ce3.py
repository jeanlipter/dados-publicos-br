import requests, time
UA = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"}
B = "https://api-dados-abertos.tce.ce.gov.br/sim"
out = ["# CE — amostra 3 (timeouts curtos)\n"]
def salva(): open("relatorios/ce_amostra3.md", "w").write("\n".join(out) + "\n")
def g(p, **kw):
    t = time.time()
    try:
        r = requests.get(B + p, params=kw, headers=UA, timeout=120)
        out.append(f"\n{p} {kw} → {r.status_code} {len(r.content):,} em {time.time()-t:.0f}s\n```\n{r.text[:1500]}\n```")
    except Exception as e:
        out.append(f"\n{p} {kw} → ERRO {type(e).__name__} em {time.time()-t:.0f}s")
    salva()
cod = "057"  # Fortaleza? confere abaixo
g("/municipios", nome_municipio="FORTALEZA")
for kw in [dict(exercicio_orcamento=2024, data_referencia_doc=202403), dict(exercicio_orcamento=202400, data_referencia_doc=202403), dict(exercicio_orcamento=2024, data_referencia_doc=20240331)]:
    g("/notas_empenhos", codigo_municipio="002", **kw, **{"$count": 3})
g("/notas_pagamentos", codigo_municipio="002", exercicio_orcamento=2024, data_referencia_doc=202403, **{"$count": 3})
g("/pagamentos_liquidacoes", codigo_municipio="002", exercicio_orcamento=2024, data_referencia_doc=202403, **{"$count": 3})
