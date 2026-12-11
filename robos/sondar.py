"""Testa cada fonte oficial e registra se responde (status, tamanho, tipo)."""
import requests, json, os
os.makedirs("relatorios", exist_ok=True)
FONTES = {
  "emendas_portal_unico": "https://portaldatransparencia.gov.br/download-de-dados/emendas-parlamentares/UNICO",
  "arrecadacao_receita_estado": "https://www.gov.br/receitafederal/dados/arrecadacao-estado.csv",
  "despesas_execucao_202610": "https://portaldatransparencia.gov.br/download-de-dados/despesas-execucao/202610",
  "transferencias_202610": "https://portaldatransparencia.gov.br/download-de-dados/transferencias/202610",
  "transferegov_dados_abertos": "https://repositorio.dados.gov.br/seges/detru/",
  "ibge_municipios": "https://servicodados.ibge.gov.br/api/v1/localidades/municipios",
}
out = {}
for nome, url in FONTES.items():
    try:
        r = requests.get(url, stream=True, timeout=60, allow_redirects=True, headers={"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"})
        out[nome] = {"url": url, "final": r.url, "status": r.status_code, "tipo": r.headers.get("content-type"), "tamanho": r.headers.get("content-length")}
        r.close()
    except Exception as e:
        out[nome] = {"url": url, "erro": str(e)[:300]}
    print(nome, out[nome])
json.dump(out, open("relatorios/fontes.json", "w"), ensure_ascii=False, indent=1)
