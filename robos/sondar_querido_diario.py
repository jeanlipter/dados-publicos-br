# Sonda: cobertura do Querido Diário nos estados com mais pagamentos sem empresa identificada, e se a busca acha CNPJ.
import requests, collections, pandas as pd, json
A = "https://api.queridodiario.ok.org.br"
H = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"}
out = []
c = requests.get(f"{A}/cities", params={"city_name": ""}, headers=H, timeout=120).json()
cid = c.get("cities", c)
out.append("campos: " + ",".join(sorted(cid[0].keys())))
cont = collections.Counter(x.get("state_code") for x in cid)
out.append("cidades por UF: " + json.dumps({u: cont.get(u, 0) for u in ["AP", "MA", "RR", "TO", "PI", "BA", "PA", "AL", "AM", "CE"]}))
# teste: um CNPJ confirmado pelo relatório de gestão, numa cidade coberta
R = pd.read_csv("site_dados/pix_relatorios_pagamentos.csv.gz", sep=";", dtype=str, usecols=["uf", "ente", "cnpj"]).drop_duplicates()
nomes = {(x.get("state_code"), x.get("territory_name", "").upper()): x.get("territory_id") for x in cid}
achou = tent = 0
for _, r in R.sample(400, random_state=1).iterrows():
    mun = str(r.ente).upper().replace("MUNICIPIO DE ", "").replace("MUNICÍPIO DE ", "")
    t = nomes.get((r.uf, mun))
    if not t: continue
    c14 = r.cnpj.zfill(14); fmt = f"{c14[:2]}.{c14[2:5]}.{c14[5:8]}/{c14[8:12]}-{c14[12:]}"
    for q in [f'"{fmt}"', c14]:
        try:
            j = requests.get(f"{A}/gazettes", params={"territory_ids": t, "querystring": q, "size": 1}, headers=H, timeout=60).json()
            tent += 1
            if j.get("total_gazettes", 0) > 0: achou += 1; break
        except Exception: pass
    if tent >= 60: break
out.append(f"teste de busca por CNPJ confirmado: {achou} achados em {tent} buscas")
open("relatorios/sondar_querido_diario.md", "w").write("\n".join(out)); print("\n".join(out))
