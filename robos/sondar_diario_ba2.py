# Sonda (so estrutura) das plataformas de diario achadas. Respeita robots.txt; 401/403 = nao entra.
import requests, re, urllib.robotparser
from urllib.parse import urljoin, urlparse
H={"User-Agent":"Mozilla/5.0 (dados publicos; cadeaemenda)"}
U=["https://pmconceicaodafeira.transparenciaoficialba.com/diariooficial/","https://conceicaodafeira.ba.gov.br/Site/DiarioOficial/",
"http://www.acessoinformacao.com.br/ba/prado/diario-oficial","https://itapicuru.ba.gov.br/diario","https://tremedal.ba.gov.br/Site/DiarioOficial",
"https://licinio.ba.gov.br/diario-oficial/","https://liciniodealmeida.ba.gov.br/diario-oficial/","https://diario.indap.org.br/"]
out=[]
for u in U:
    b="{0.scheme}://{0.netloc}".format(urlparse(u))
    try:
        r=requests.get(b+"/robots.txt",headers=H,timeout=30)
        if r.status_code in (401,403): out.append(f"{u}: recusa robos {r.status_code}"); continue
        txt=r.text if r.ok and "html" not in r.headers.get("content-type","") else ""
        rp=urllib.robotparser.RobotFileParser(); rp.parse(txt.splitlines())
        if not rp.can_fetch(H["User-Agent"],u): out.append(f"{u}: robots nao permite"); continue
        p=requests.get(u,headers=H,timeout=60)
        links=[urljoin(p.url,l) for l in re.findall(r'(?:href|action|src|data-url)="([^"#]+)"',p.text)]
        links=sorted({re.sub(r"\d+","N",l) for l in links if re.search(r"(?i)diario|edi[cç]|\.pdf|arquivo|download|ajax|busca|pesquis",l) and not re.search(r"\.(css|js|png|jpg)",l)})[:14]
        forms=re.findall(r'<form[^>]*>',p.text)[:3]; inputs=sorted(set(re.findall(r'<(?:input|select)[^>]*name="([^"]+)"',p.text)))[:12]
        out.append(f"{u}: st={p.status_code} len={len(p.text)} captcha={'captcha' in p.text.lower()}\n  links={links}\n  forms={forms} inputs={inputs}")
    except Exception as e: out.append(f"{u}: {type(e).__name__}")
open("relatorios/sondar_diario_ba2.md","w").write("\n".join(out))
