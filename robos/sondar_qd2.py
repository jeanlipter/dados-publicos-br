# Sonda: a API pública do Querido Diário voltou? (diários oficiais municipais com extratos de contrato e CNPJ)
import requests
for u in ("https://api.queridodiario.ok.org.br/gazettes?querystring=CNPJ&size=1", "https://queridodiario.ok.org.br/api/gazettes?querystring=CNPJ&size=1",
          "https://api.queridodiario.ok.org.br/cities?city_name=Brejo"):
    try:
        r = requests.get(u, timeout=40); print(u, r.status_code, r.text[:200].replace("\n", " "))
    except Exception as e:
        print(u, "erro", type(e).__name__, str(e)[:150])
