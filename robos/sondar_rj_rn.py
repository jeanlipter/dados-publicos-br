import requests, json
UA={"User-Agent":"Mozilla/5.0 (pesquisa transparencia)"}
out=["# RJ e RN — amostras\n"]
def g(u, p=None):
    try:
        r=requests.get(u,params=p,headers=UA,timeout=300)
        out.append(f"\n## {r.url} → {r.status_code} {len(r.content):,} bytes\n```\n{r.text[:1500]}\n```")
        return r
    except Exception as e: out.append(f"\n## {u} {p}: ERRO {e}")
g("https://dados.tcerj.tc.br/api/v1/empenho_municipio",{"ano":2024,"inicio":0,"limite":3,"jsonfull":"true"})
g("https://dados.tcerj.tc.br/api/v1/empenho_municipio",{"ano":2024,"municipio":"MACAE","inicio":0,"limite":2})
g("https://dados.tcerj.tc.br/api/v1/contratos_municipio",{"ano":2024,"inicio":0,"limite":2})
g("https://apidadosabertos.tce.rn.gov.br/api/UnidadesJurisdicionadasApi/UnidadesJurisdicionadas/json")
g("https://apidadosabertos.tce.rn.gov.br/swagger/docs/v1")
open("relatorios/rj_rn_amostra.md","w").write("\n".join(out)+"\n")
