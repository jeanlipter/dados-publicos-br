# So estrutura: o que as paginas de contrato/diario das cidades do topo (MA e TO) oferecem. Respeita robots.txt; 401/403 = nao entra.
import requests, re, unicodedata, html, urllib.robotparser, pandas as pd
from urllib.parse import urljoin, urlparse
from concurrent.futures import ThreadPoolExecutor
H={"User-Agent":"Mozilla/5.0 (dados publicos; cadeaemenda)"}
R={}
def pode(u):
    b="{0.scheme}://{0.netloc}".format(urlparse(u))
    if b not in R:
        rp=urllib.robotparser.RobotFileParser()
        try:
            r=requests.get(b+"/robots.txt",headers=H,timeout=25)
            if r.status_code in (401,403): rp.disallow_all=True
            else: rp.parse(r.text.splitlines() if r.ok and "html" not in r.headers.get("content-type","") else [])
        except Exception: rp.disallow_all=True
        rp.modified(); R[b]=rp
    return R[b].can_fetch(H["User-Agent"],u)
def pag(u):
    if not pode(u): return None
    try:
        p=requests.get(u,headers=H,timeout=40)
        return p if p.status_code==200 and "html" in p.headers.get("content-type","") else None
    except Exception: return None
def links(p,rx):
    return sorted({urljoin(p.url,html.unescape(x)) for x in re.findall(r'href="([^"#]+)"',p.text) if re.search(rx,x,re.I)})
def sonda(t):
    uf,mun=t
    slug=re.sub(r"[^a-z]","",unicodedata.normalize("NFKD",mun).encode("ascii","ignore").decode().lower())
    slugs=[slug]+([slug.replace("domaranhao","").replace("dotocantins","")] if "dom" in slug or "dot" in slug else [])
    for s in dict.fromkeys(slugs):
        b=f"https://www.{s}.{uf.lower()}.gov.br"; p=pag(b+"/")
        if p: break
    else: return f"{uf} {mun}: sem acesso"
    out=[f"{uf} {mun}: {p.url}"]
    for l in links(p,r"contrat|diario|licita")[:5]:
        q=pag(l)
        if not q: out.append(f"  x {l}"); continue
        pdf=links(q,r"\.pdf|download|arquivo|anexo")
        sub=links(q,r"contrat|edic|ver|detalhe")
        out.append(f"  {l} len={len(q.text)} pdfs={len(pdf)} cnpjs={len(set(re.findall(r'[0-9]{2}[.][0-9]{3}[.][0-9]{3}/[0-9]{4}-[0-9]{2}',q.text)))} sub={len(sub)} ex={(pdf+sub)[:2]}")
    return "\n".join(out)
g=pd.read_csv("site_dados/pix_sem_empresa_por_cidade.csv.gz",sep=";")
g=g[~g.mun.str.startswith("ESTADO")].sort_values("valor_sem_empresa",ascending=False)
alvos=[(u,m) for u in ("MA","TO") for m in g[g.uf==u].mun.head(25)]
with ThreadPoolExecutor(10) as ex: res=list(ex.map(sonda,alvos))
open("relatorios/sondar_paginas_topo.md","w").write("\n".join(res))
