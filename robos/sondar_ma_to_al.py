# Sonda paginas publicas de portais (MA, TO) e robots.txt do diario dos municipios (AL). So estrutura, sem nomes.
import requests, re
H={"User-Agent":"Mozilla/5.0 (dados publicos; cadeaemenda)"}
out=[]
def ver(u):
    try: x=requests.get(u,headers=H,timeout=60)
    except Exception as e: out.append(f"\n## {u}\nERRO {type(e).__name__}"); return ""
    out.append(f"\n## {u}\nst={x.status_code} tipo={x.headers.get('content-type')} len={len(x.content)} final={x.url}")
    return x.text
for u in ["https://portorico.ma.gov.br/robots.txt","https://www.diariomunicipal.com.br/robots.txt","https://miracemadotocantins.megasofttransparencia.com.br/robots.txt"]:
    out.append(ver(u)[:700])
t=ver("https://portorico.ma.gov.br/transparencia/dados-abertos")
i=t.find("Contratos")
out.append("links=%s"%sorted(set(l for l in re.findall(r'(?:href|action)="([^"]+)"',t) if re.search("contrat|csv|json|xls|export",l,re.I)))[:25])
for u in ["https://miracemadotocantins.megasofttransparencia.com.br/contratos-convenios-e-licitacoes/contrato","https://tocantinia.megasofttransparencia.com.br/contratos-convenios-e-licitacoes/obra"]:
    t=ver(u)
    out.append("linhas_tr=%d cnpjs=%d datagrid=%s"%(len(re.findall("<tr",t)), len(re.findall(r"\d\d\.\d{3}\.\d{3}/\d{4}-\d\d",t)), re.findall(r'data-(?:url|ajax)="([^"]+)"',t)[:3]))
open("relatorios/sondar_ma_to_al.md","w").write("\n".join(out))
