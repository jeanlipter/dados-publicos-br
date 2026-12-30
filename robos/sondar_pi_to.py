# Sonda paginas publicas: mural TCE-PI (transparenciapiaui), SICAP-LCO (TCE-TO), contratos TCE-BA. So estrutura, sem nomes.
import requests, re
H={"User-Agent":"Mozilla/5.0 (dados publicos; cadeaemenda)"}
out=[]
def ver(u, extra=False):
    try: x=requests.get(u,headers=H,timeout=60)
    except Exception as e: out.append(f"{u} ERRO {type(e).__name__}"); return ""
    t=x.text
    out.append(f"\n## {u}\nst={x.status_code} tipo={x.headers.get('content-type')} len={len(x.content)} captcha={bool(re.search('captcha',t,re.I))}")
    return t
for u in ["https://transparenciapiaui.com.br/robots.txt","https://app.tce.to.gov.br/robots.txt"]:
    out.append(ver(u)[:600])
t=ver("https://transparenciapiaui.com.br/municipios/nazaria/contratos/")
out.append("cnpjs=%d paginas=%s"%(len(re.findall(r"\d\d\.\d{3}\.\d{3}/\d{4}-\d\d",t)), sorted(set(re.findall(r"pagina=(\d+)",t)),key=int)[-3:]))
t=ver("https://transparenciapiaui.com.br/municipios/")
out.append("links_municipio=%d exemplos=%s"%(len(set(re.findall(r'href="(/municipios/[^"/]+/)',t))), list(set(re.findall(r'href="(/municipios/[^"/]+/)',t)))[:5]))
t=ver("https://app.tce.to.gov.br/lo_publico/pesquisar")
out.append("forms=%s"%re.findall(r"<form[^>]*>",t)[:4])
out.append("campos=%s"%re.findall(r'<(?:input|select)[^>]*name="([^"]+)"',t)[:30])
for i in (400179, 609514, 750000, 900000):
    t=ver(f"https://app.tce.to.gov.br/lo_publico/busca/detalhes?id={i}")
    out.append("cnpjs=%d contratado=%s"%(len(re.findall(r"\d\d\.\d{3}\.\d{3}/\d{4}-\d\d",t)), "Contratado" in t))
t=ver("https://www.tce.ba.gov.br/contratos/dados-abertos")
out.append("cabecalho="+t[:400].split("\n")[0])
open("relatorios/sondar_pi_to.md","w").write("\n".join(out))
