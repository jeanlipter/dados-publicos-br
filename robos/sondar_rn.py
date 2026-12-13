import requests, json
UA={"User-Agent":"Mozilla/5.0 (pesquisa transparencia)"}
B="https://apidadosabertos.tce.rn.gov.br/api/"
out=["# RN — amostra\n"]
r=requests.get(B+"InformacoesBasicasApi/JurisdicionadosTCE/Json",headers=UA,timeout=300)
out.append(f"jurisdicionados: {r.status_code} {len(r.content):,}\n```\n{r.text[:1500]}\n```")
try:
    js=r.json(); lst=js if isinstance(js,list) else next(v for v in js.values() if isinstance(v,list))
    out.append(f"total {len(lst)} · campos {list(lst[0].keys())}")
    ids=[x for x in lst if 'MUNIC' in json.dumps(x,ensure_ascii=False).upper()][:3]
    for x in ids[:2]:
        uid=x.get("IdUnidadeJurisdicionada") or x.get("Id") or x.get("id") or list(x.values())[0]
        e=requests.get(B+f"EmpenhosLiquidacoesPagamentosApi/Empenhos/Json/2024/{uid}",headers=UA,timeout=600)
        out.append(f"\nempenhos {uid} {x}: {e.status_code} {len(e.content):,}\n```\n{e.text[:1500]}\n```")
except Exception as ex: out.append(f"ERRO {ex}")
open("relatorios/rn_amostra.md","w").write("\n".join(out)+"\n")
