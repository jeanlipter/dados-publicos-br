# Sonda a pagina publica do diario dos municipios de Alagoas (robots.txt libera). So estrutura.
import requests, re
H={"User-Agent":"Mozilla/5.0 (dados publicos; cadeaemenda)"}
out=[]
for u in ["https://www.diariomunicipal.com.br/ama/","https://www.diariomunicipal.com.br/ama/download/edicao/8794B086"]:
    x=requests.get(u,headers=H,timeout=90)
    out.append(f"\n## {u}\nst={x.status_code} tipo={x.headers.get('content-type')} len={len(x.content)} final={x.url}")
    if "html" in x.headers.get("content-type",""):
        t=x.text
        out.append("links=%s"%sorted(set(re.findall(r'href="([^"]*(?:edicao|download|arquivo|calendario)[^"]*)"',t)))[:30])
        out.append("forms=%s"%re.findall(r"<form[^>]*>",t)[:6])
        out.append("campos=%s"%re.findall(r'<(?:input|select)[^>]*name="([^"]+)"',t)[:20])
        out.append("captcha=%s"%bool(re.search("captcha",t,re.I)))
open("relatorios/sondar_ama_al.md","w").write("\n".join(out))
