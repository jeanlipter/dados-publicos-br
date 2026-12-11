"""Confere se a chave da API do Portal da Transparência funciona. Nunca imprime a chave."""
import os, json, requests
os.makedirs("relatorios", exist_ok=True)
chave = os.environ.get("PORTAL_API_KEY", "").strip()
res = {"chave_configurada": bool(chave), "tamanho_da_chave": len(chave)}
if chave:
    r = requests.get("https://api.portaldatransparencia.gov.br/api-de-dados/emendas",
                     params={"ano": 2025, "pagina": 1},
                     headers={"chave-api-dados": chave, "Accept": "application/json"}, timeout=60)
    res["status"] = r.status_code
    try:
        d = r.json()
        res["registros_na_pagina_1"] = len(d) if isinstance(d, list) else None
        res["exemplo_campos"] = sorted(d[0].keys()) if isinstance(d, list) and d else str(d)[:300]
    except Exception:
        res["resposta"] = r.text[:300]
json.dump(res, open("relatorios/api.json", "w"), ensure_ascii=False, indent=1)
print(res)
