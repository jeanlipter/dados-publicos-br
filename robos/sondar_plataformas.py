# So estrutura: para onde os sites oficiais das cidades com mais valor sem empresa mandam (diario/contratos). Respeita robots.txt.
import requests, re, unicodedata, collections, urllib.robotparser, pandas as pd
from urllib.parse import urljoin, urlparse
from concurrent.futures import ThreadPoolExecutor
H={"User-Agent":"Mozilla/5.0 (dados publicos; cadeaemenda)"}
def sonda(t):
    uf,mun=t
    slug=re.sub(r"[^a-z]","",unicodedata.normalize("NFKD",mun).encode("ascii","ignore").decode().lower())
    b=f"https://www.{slug}.{uf.lower()}.gov.br"
    try:
        r=requests.get(b+"/robots.txt",headers=H,timeout=25)
        if r.status_code in (401,403): return uf,mun,"recusa",[]
        rp=urllib.robotparser.RobotFileParser()
        rp.parse(r.text.splitlines() if r.ok and "html" not in r.headers.get("content-type","") else [])
        if not rp.can_fetch(H["User-Agent"],b+"/"): return uf,mun,"robots",[]
        p=requests.get(b+"/",headers=H,timeout=40)
        if p.status_code!=200: return uf,mun,str(p.status_code),[]
        ls=[urljoin(p.url,x) for x in re.findall(r'href="([^"#]+)"',p.text)]
        ls=[l for l in ls if re.search(r"(?i)diario|contrat|licita|transparen",l)]
        return uf,mun,"ok",sorted(set(ls))[:8]
    except Exception as e: return uf,mun,type(e).__name__,[]
g=pd.read_csv("site_dados/pix_sem_empresa_por_cidade.csv.gz",sep=";")
g=g[~g.mun.str.startswith("ESTADO")].sort_values("valor_sem_empresa",ascending=False)
alvos=[(u,m) for u in ("TO","MA","GO","MG","MT") for m in g[g.uf==u].mun.head(30)]
with ThreadPoolExecutor(15) as ex: res=list(ex.map(sonda,alvos))
dom=collections.defaultdict(set)
for uf,mun,st,ls in res:
    for l in ls:
        d=urlparse(l).netloc.replace("www.","")
        if not d.endswith(f".{uf.lower()}.gov.br"): dom[(uf,d)].add(mun)
out=["# Plataformas usadas"]+[f"{u} {d}: {len(m)}" for (u,d),m in sorted(dom.items(),key=lambda x:-len(x[1]))[:30]]
out+=["","# Por cidade"]+[f"{u} {m}: {s} {l[:4]}" for u,m,s,l in res]
open("relatorios/sondar_plataformas.md","w").write("\n".join(out))
