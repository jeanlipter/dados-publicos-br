"""Testa as APIs do TCE-SE (empenhos por exercício e unidade gestora) e do TCE-AM (empenhos/pagamentos por unidade gestora)."""
import requests, json
UA = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"}
out = ["# SE e AM — amostras das APIs\n"]
def g(nome, u, **p):
    try:
        r = requests.get(u, params=p, headers=UA, timeout=180)
        out.append(f"\n## {nome} {r.url} → {r.status_code} {len(r.content):,}\n```\n{r.text[:1500]}\n```")
        return r
    except Exception as e:
        out.append(f"\n## {nome} {u} {p}: ERRO {e}")
B = "https://www.tce.se.gov.br/visualizadorRelatorios"
g("SE fornecedores", B + "/api/Contratos/Fornecedores")
g("SE empenhos sem UG", B + "/api/Despesas/Empenhos", exercicio=2025)
g("SE empenhos UG 1", B + "/api/Despesas/Empenhos", exercicio=2025, ug=1)
A = "https://econtasapi.tce.am.gov.br"
g("AM ordem cronológica", A + "/transparencia/dados-abertos/ordem_cronologica_pagamento")
g("AM empenhos UG 1", A + "/transparencia/dados-abertos/empenhos/1/2025/1")
g("AM pagamentos UG 1", A + "/transparencia/dados-abertos/pagamentos/1/2025/1")
open("relatorios/se_am_amostra.md", "w").write("\n".join(out) + "\n")
