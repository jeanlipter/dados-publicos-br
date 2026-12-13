import requests, json
UA={"User-Agent":"Mozilla/5.0 (pesquisa transparencia)"}
out=["# APIs dos TCEs — rotas\n"]
for nome,u in [("RJ","https://dados.tcerj.tc.br/api/v1/openapi.json"),("RJ2","https://dados.tcerj.tc.br/openapi.json"),
               ("RN","https://apidadosabertos.tce.rn.gov.br/swagger/v1/swagger.json"),("RN2","https://apidadosabertos.tce.rn.gov.br/swagger/docs/v1"),
               ("MA","https://tce-api.apps.tcema.tc.br/v3/api-docs"),("MA2","https://tce-api.apps.tcema.tc.br/v2/api-docs")]:
    try:
        r=requests.get(u,headers=UA,timeout=60); js=r.json()
        out.append(f"\n## {nome} {u} ({r.status_code})")
        for p,ms in js.get("paths",{}).items():
            for m,d in ms.items():
                prm=[x.get("name") for x in d.get("parameters",[]) if isinstance(x,dict)]
                out.append(f"- {m.upper()} {p} — {d.get('summary') or d.get('description') or ''} · params {prm}")
    except Exception as e:
        out.append(f"\n## {nome} {u}: ERRO {type(e).__name__} {str(e)[:120]}")
open("relatorios/apis_tce.md","w").write("\n".join(out)+"\n"); print("\n".join(out)[:4000])
