"""MG: lista os pacotes de download do SICOM (TCE-MG) por ano, para todos os 853 municipios."""
import os, sys, json, requests
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cadeia_ssl import pacote_para
UA = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)", "Origin": "https://dadosabertos.tce.mg.gov.br",
      "Referer": "https://dadosabertos.tce.mg.gov.br/"}
API = "https://arabiasaudita.tce.mg.gov.br:8443/TCEMG-proxy-web/publico/apimoci/dados-abertos/dadosAbertos"
def get(u, **kw):
    try:
        return requests.get(u, headers=UA, timeout=60, **kw)
    except requests.exceptions.SSLError:
        return requests.get(u, headers=UA, timeout=60, verify=pacote_para("arabiasaudita.tce.mg.gov.br", 8443), **kw)
out = ["# TCE-MG — pacotes SICOM por ano\n"]
for ano in (2023, 2024, 2025, 2026):
    r = get(f"{API}/buscarCategoriaDownload", params={"exercicio": ano, "origem": "SICOM"})
    out.append(f"\n## {ano} -> HTTP {r.status_code}\n```\n{r.text[:2500]}\n```")
open("relatorios/tce_mg_pacotes.md", "w").write("\n".join(out) + "\n")
print("\n".join(out)[:8000])
