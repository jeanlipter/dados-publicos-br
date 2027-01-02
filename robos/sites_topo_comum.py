# Sites proprios das prefeituras com valor sem empresa: paginas de contrato/licitacao/diario e seus PDFs.
# Respeita robots.txt; 401/403 = nao entra. Guarda SO (UF, cidade, CNPJ, ano). Sem nomes e sem CPF.
import requests, re, io, sys, time, html, os, threading, unicodedata, subprocess, urllib.robotparser, logging
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "pypdf"], check=True)
from urllib.parse import urljoin, urlparse
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
from pypdf import PdfReader
logging.getLogger("pypdf").setLevel(logging.ERROR)
H = {"User-Agent": "Mozilla/5.0 (dados publicos; cadeaemenda)"}
CNPJ = re.compile(r"\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}")
CONTR = re.compile(r"(?:CONTRATAD[AO]|VENCEDORA?|FORNECEDORA?)S?\b(?:(?!CONTRATANTE).){0,260}?(\d{2}\.\d{3}\.\d{3}\s?/\s?\d{4}\s?-?\s?\d{2})", re.I | re.S)
R = {}
def pode(u):
    b = "{0.scheme}://{0.netloc}".format(urlparse(u))
    if b not in R:
        rp = urllib.robotparser.RobotFileParser()
        try:
            r = requests.get(b + "/robots.txt", headers=H, timeout=25)
            if r.status_code in (401, 403): rp.disallow_all = True
            else: rp.parse(r.text.splitlines() if r.ok and "html" not in r.headers.get("content-type", "") else [])
        except Exception: rp.disallow_all = True
        rp.modified(); R[b] = rp
    return R[b].can_fetch(H["User-Agent"], u)
def ler(u):
    """devolve (links, cnpjs, e_pdf)"""
    try:
        if not pode(u): return [], set(), False
        r = requests.get(u, headers=H, timeout=40, stream=True)
        if r.status_code != 200 or int(r.headers.get("content-length") or 0) > 20_000_000: return [], set(), False
        c = r.content
        if c[:4] == b"%PDF":
            t = "\n".join((p.extract_text() or "") for p in PdfReader(io.BytesIO(c)).pages[:40])
            return [], {re.sub(r"\D", "", m) for m in CONTR.findall(t)}, True
        if "html" not in r.headers.get("content-type", ""): return [], set(), False
        t = r.text
        ls = [urljoin(r.url, html.unescape(x)) for x in re.findall(r'href="([^"#]+)"', t)]
        cs = {re.sub(r"\D", "", m) for m in CNPJ.findall(t)} if re.search(r"contrat|licita", r.url, re.I) else set()
        return ls, cs, False
    except Exception:
        return [], set(), False
INT = re.compile(r"contrat|licita|diario|edic|download|\.pdf|anexo|detalhe|materia", re.I)
FORA = re.compile(r"\.(css|js|png|jpe?g|svg|ico|gif|zip|rar|docx?|xlsx?)(\?|$)|instagram|facebook|twitter|whatsapp|youtube|7-zip|win-rar|\.gov\.br/governodigital", re.I)
def cidade(uf, mun, minutos=7, maximo=700):
    slug = re.sub(r"[^a-z]", "", unicodedata.normalize("NFKD", mun).encode("ascii", "ignore").decode().lower())
    curto = re.sub(r"(domaranhao|dotocantins|degoias|deminas)$", "", slug)
    home = None
    for s in dict.fromkeys([slug, curto]):
        for b in (f"https://www.{s}.{uf.lower()}.gov.br/", f"https://{s}.{uf.lower()}.gov.br/"):
            ls, _, _ = ler(b)
            if ls: home = (b, ls); break
        if home: break
    if not home: return set(), 0, 0
    dom = f"{s}.{uf.lower()}.gov.br"
    externos = ("administracaopublica.com.br", "siganet.net.br")
    fila = [u for u in dict.fromkeys(home[1]) if INT.search(u) and not FORA.search(u) and (dom in u)]
    vistos, cnpjs, pdfs, t0 = set(fila), set(), 0, time.time()
    with ThreadPoolExecutor(5) as ex:
        while fila and len(vistos) < maximo * 2 and time.time() - t0 < minutos * 60:
            fila.sort(key=lambda u: (0 if re.search(r"contrat", u, re.I) else 1))
            lote, fila = fila[:20], fila[20:]
            for u, (ls, cs, pdf) in zip(lote, ex.map(ler, lote)):
                cnpjs |= cs; pdfs += pdf
                for v in ls:
                    if v not in vistos and INT.search(v) and not FORA.search(v) and (dom in v or any(e in v for e in externos)) and "siganet.net.br/upload/0000000002" not in v:
                        vistos.add(v); fila.append(v)
            if len(vistos) - len(fila) >= maximo: break
    return cnpjs, len(vistos) - len(fila), pdfs
def rodar(parte, partes=5, minutos=115, ufs=("MA", "TO", "GO", "MG", "PA", "MT"), tag=None):
    tag = parte if tag is None else tag
    g = pd.read_csv("site_dados/pix_sem_empresa_por_cidade.csv.gz", sep=";")
    g = g[g.uf.isin(list(ufs)) & ~g.mun.str.startswith("ESTADO")].sort_values("valor_sem_empresa", ascending=False)
    linhas, rel, T0 = set(), [], time.time()
    def grava():
        pd.DataFrame(sorted(linhas), columns=["uf", "mun", "cnpj", "ano"]).to_csv(f"site_dados/pncp_vencedores_sites2_{tag}.csv.gz", sep=";", index=False, compression="gzip")
        open(f"relatorios/sites_topo_{tag}.md", "w").write("\n".join(rel) + f"\npares={len(linhas)}\n")
    def fim(): grava(); os._exit(0)
    w = threading.Timer((minutos + 10) * 60, fim); w.daemon = True; w.start()
    for uf, mun in g[["uf", "mun"]].iloc[parte::partes].itertuples(index=False):
        if time.time() - T0 > minutos * 60: break
        cs, n, p = cidade(uf, mun)
        linhas.update((uf, mun, c, "") for c in cs if len(c) == 14)
        rel.append(f"{uf} {mun}: paginas {n} · pdfs {p} · cnpjs {len(cs)}"); grava()
        print(rel[-1], flush=True)
    grava()
