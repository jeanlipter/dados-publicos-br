# Diarios proprios de prefeituras da BA em duas plataformas publicas (acessoinformacao.com.br e transparenciaoficialba.com).
# Respeita robots.txt. Guarda SO (UF, cidade, CNPJ citado como CONTRATADA(O), ano). Sem nomes e sem CPF.
import requests, re, io, os, sys, time, html, unicodedata, subprocess, urllib.robotparser
from urllib.parse import urljoin, urlparse
from concurrent.futures import ThreadPoolExecutor
try: import pypdf
except ImportError: subprocess.run([sys.executable, "-m", "pip", "install", "-q"] + ([] if os.environ.get("GITHUB_ACTIONS") and "hostedtoolcache" in sys.executable else ["--user", "--break-system-packages"]) + ["pypdf"], check=True); import importlib; importlib.invalidate_caches()
import logging, pandas as pd
from pypdf import PdfReader
logging.getLogger("pypdf").setLevel(logging.ERROR)
H = {"User-Agent": "Mozilla/5.0 (dados publicos; cadeaemenda)"}
CONTR = re.compile(r"(?:CONTRATAD[AO]|VENCEDORA?)S?\b(?:(?!CONTRATANTE).){0,260}?(\d{2}\.\d{3}\.\d{3}\s?/\s?\d{4}\s?-?\s?\d{2})", re.I | re.S)
import os, threading
S = int(os.environ.get("SHARD", -1)); LIM = int(os.environ.get("LIMITE_MIN", 150)) * 60; SUF = "" if S < 0 else f"_{S}"
T0 = time.time(); ROBOTS = {}
def pode(u):
    b = "{0.scheme}://{0.netloc}".format(urlparse(u))
    if b not in ROBOTS:
        rp = urllib.robotparser.RobotFileParser()
        try:
            r = requests.get(b + "/robots.txt", headers=H, timeout=30)
            if r.status_code in (401, 403): rp.disallow_all = True
            else: rp.parse(r.text.splitlines() if r.ok and "html" not in r.headers.get("content-type", "") else [])
        except Exception: rp.disallow_all = True
        rp.modified(); ROBOTS[b] = rp
    return ROBOTS[b].can_fetch(H["User-Agent"], u)
def get(u):
    if not pode(u): return None
    try:
        r = requests.get(u, headers=H, timeout=60)
        return r if r.status_code == 200 and len(r.content) < 25_000_000 else None
    except Exception: return None
def links(u):
    r = get(u)
    if not r: return []
    out = [urljoin(r.url, html.unescape(x)) for x in re.findall(r'href="([^"#]+)"', r.text)]
    return [x for x in out if re.search(r"downloader\.php\?hurl=|/arquivos/publicacoes/.+\.pdf", x)]
def pdf(u):
    r = get(u)
    if not r or r.content[:4] != b"%PDF": return None
    try:
        t = "\n".join((p.extract_text() or "") for p in PdfReader(io.BytesIO(r.content)).pages[:80])
    except Exception: return None
    a = re.search(r"\b20(2[2-6])\b", t[:3000])
    return {(re.sub(r"\D", "", m), "20" + a.group(1) if a else "") for m in CONTR.findall(t)}
g = pd.read_csv("site_dados/pix_sem_empresa_por_cidade.csv.gz", sep=";")
g = g[(g.uf == "BA") & ~g.mun.str.startswith("ESTADO")].sort_values("valor_sem_empresa", ascending=False)
linhas, rel = set(), []
def grava():
    pd.DataFrame(sorted(linhas), columns=["uf", "mun", "cnpj", "ano"]).to_csv(f"site_dados/pncp_vencedores_diario_ba_plat{SUF}.csv.gz", sep=";", index=False, compression="gzip")
    open(f"relatorios/diario_ba_plat{SUF}.md", "w").write("# Diarios proprios BA (plataformas)\n" + "\n".join(rel) + f"\npares={len(linhas)}\n")
def fim(): grava(); print("limite de tempo", flush=True); os._exit(0)
w = threading.Timer(LIM + 120, fim); w.daemon = True; w.start()
import glob
feitas = {l.split(":")[0] for f in glob.glob("relatorios/diario_ba_plat*.md") if not f.endswith(f"plat{SUF}.md") for l in open(f) if ":" in l}
PULAR = int(os.environ.get("PULAR", 0))
if PULAR:
    sobra = {m for f in glob.glob("relatorios/diario_ba_plat*.md") for m, n, l in re.findall(r"^(.+?): arquivos (\d+) · lidos (\d+)", open(f).read(), re.M) if int(n) > 900}
    resto = g.mun[g.mun.isin(sobra)].iloc[S % 4::4]
else: resto = g.mun if S < 0 else g.mun[~g.mun.isin(feitas)].iloc[S % 4::4]
for mun in resto:
    if time.time() - T0 > LIM: break
    slug = re.sub(r"[^a-z]", "", unicodedata.normalize("NFKD", mun).encode("ascii", "ignore").decode().lower())
    urls = []
    a = f"https://www.acessoinformacao.com.br/ba/{slug}/diario-oficial"
    for u in [a] + [f"{a}?_f%5Bano%5D={y}" for y in (2026, 2025, 2024, 2023, 2022)]: urls += links(u)
    t = f"https://pm{slug}.transparenciaoficialba.com/diariooficial/"
    for y in (2026, 2025, 2024, 2023, 2022):
        for f in ("contratos", "licitacoes"): urls += links(f"{t}?ano={y}&filtro={f}")
    urls = list(dict.fromkeys(urls))
    urls = urls[PULAR:]
    if not urls: continue
    lidos, antes, ini = 0, len(linhas), time.time()
    with ThreadPoolExecutor(6) as ex:
        for k in range(0, min(len(urls), 3000), 30):
            for res in ex.map(pdf, urls[k:k + 30]):
                if res is None: continue
                lidos += 1
                linhas.update(("BA", mun, c, y) for c, y in res)
            if time.time() - ini > (60 if PULAR else 15) * 60: break
    rel.append(f"{mun}: arquivos {len(urls)} · lidos {lidos} · pares {len(linhas) - antes}"); grava()
    print(rel[-1], flush=True)
grava()
