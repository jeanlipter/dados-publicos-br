# Sonda 3 da API do TCE-RN, a partir do Brasil: variações de formato e de ano nos empenhos de uma prefeitura
import requests
B = "https://apidadosabertos.tce.rn.gov.br/api"
out = ["# TCE-RN — sonda 3 (Brasil)\n"]
for fmt in ["json", "JSON", "Json", "xml", "csv"]:
    for ano, uni in [(2024, 337), (2023, 337), (2024, 1)]:
        u = f"{B}/EmpenhosLiquidacoesPagamentosApi/Empenhos/{fmt}/{ano}/{uni}"
        try:
            r = requests.get(u, timeout=300); t = r.text
            out.append(f"## {fmt} {ano} {uni} → {r.status_code} {len(t):,}\n```\n{t[:1500]}\n```")
        except Exception as e:
            out.append(f"## {fmt} {ano} {uni} → ERRO {str(e)[:200]}")
u = f"{B}/BalancoOrcamentarioApi/Despesa/json/2024/1/337"
r = requests.get(u, timeout=300); out.append(f"## balanço despesa → {r.status_code}\n```\n{r.text[:800]}\n```")
open("relatorios/sondar_rn3.md", "w").write("\n".join(out))
