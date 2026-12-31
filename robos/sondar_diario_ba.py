# Sonda (so estrutura): diarios proprios das prefeituras da BA com mais valor sem empresa. Respeita robots.txt; 401/403 = nao entra.
import requests, re, unicodedata, urllib.robotparser, pandas as pd
H={"User-Agent":"Mozilla/5.0 (dados publicos; cadeaemenda)"}
g=pd.read_csv("site_dados/pix_sem_empresa_por_cidade.csv.gz",sep=";")
g=g[(g.uf=="BA")&~g.mun.str.startswith("ESTADO")].sort_values("valor_sem_empresa",ascending=False).head(25)
out=[]
for mun in g.mun:
    slug=re.sub(r"[^a-z]","",unicodedata.normalize("NFKD",mun).encode("ascii","ignore").decode().lower())
    base=f"https://www.{slug}.ba.gov.br"
    try:
        r=requests.get(base+"/robots.txt",headers=H,timeout=30)
        if r.status_code in (401,403): out.append(f"{mun}: recusa robos ({r.status_code})"); continue
        rp=urllib.robotparser.RobotFileParser(); rp.parse(r.text.splitlines() if r.ok and "html" not in r.headers.get("content-type","") else [])
        u=base+"/Site/DiarioOficial"
        if not rp.can_fetch(H["User-Agent"],u): out.append(f"{mun}: robots nao permite"); continue
        p=requests.get(u,headers=H,timeout=45)
        links=sorted({re.sub(r"\d+","N",l) for l in re.findall(r'(?:href|src|action)="([^"#]+)"',p.text) if re.search(r"(?i)diario|edic|pdf|arquivo|download",l)})[:8]
        out.append(f"{mun}: st={p.status_code} len={len(p.text)} {links}")
    except Exception as e: out.append(f"{mun}: {type(e).__name__}")
open("relatorios/sondar_diario_ba.md","w").write("\n".join(out))
