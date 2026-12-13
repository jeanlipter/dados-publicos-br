import requests, json
UA={"User-Agent":"Mozilla/5.0"}
B="https://sistemas.tce.pe.gov.br/DadosAbertos/"
out=["# PE — teste de filtros da API\n"]
def t(ent, p):
    try:
        r=requests.get(B+ent+"!json",params=p,headers=UA,timeout=600)
        js=json.loads(r.content.decode("iso-8859-1"))["resposta"]; c=js.get("conteudo") or []
        ex={k:sorted({str(x.get(k)) for x in c})[:5] for k in ("MESREFERENCIA","CODIGO_MUNICIPIO","ID_UNIDADE_GESTORA","ANOREFERENCIA") if c and k in c[0]}
        out.append(f"- {ent} {p}: total {js.get('tamanhoResultado')} · exemplos {ex} · campos {list(c[0].keys())[:25] if c else ''}")
    except Exception as e: out.append(f"- {ent} {p}: ERRO {e}")
t("DespesasMunicipais",{"ANOREFERENCIA":2024,"MESREFERENCIA":3})
t("DespesasMunicipais",{"ANOREFERENCIA":2024,"CODIGO_MUNICIPIO":"P120"})
t("DespesasMunicipais",{"ANOREFERENCIA":2024,"ID_UNIDADE_GESTORA":521})
t("DespesasMunicipais",{"ANOREFERENCIA":2025,"MESREFERENCIA":3})
for ent in ["UnidadesJurisdicionadas","UnidadeGestora","UnidadesGestoras","Municipios"]:
    t(ent,{})
open("relatorios/pe_filtros.md","w").write("\n".join(out)+"\n"); print("\n".join(out))
