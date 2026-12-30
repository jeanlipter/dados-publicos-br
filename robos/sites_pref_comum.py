# Le paginas e PDFs publicos dos sites das prefeituras (diario oficial, contratos, licitacoes), respeitando robots.txt.
# Guarda somente UF, cidade, CNPJ citado como CONTRATADA(O) e ano. Sem nomes e sem CPF.
import requests, re, io, os, sys, time, html, unicodedata, subprocess
from urllib.parse import urljoin, urlparse
from urllib import robotparser
from concurrent.futures import ThreadPoolExecutor, as_completed
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "pypdf"], check=True)
import logging, pandas as pd
from pypdf import PdfReader
logging.getLogger("pypdf").setLevel(logging.ERROR)
UA = "Mozilla/5.0 (dados publicos; cadeaemenda)"
H = {"User-Agent": UA}
INTERESSE = re.compile(r"diario|contrat|licita|edition|edicao|materia|extrato|publica|transparencia|download|\.pdf", re.I)
CONTRATADA = re.compile(r"CONTRATAD[AO]S?\b(?:(?!CONTRATANTE).){0,260}?(\d{2}\.\d{3}\.\d{3}\s?/\s?\d{4}\s?-\s?\d{2})", re.I | re.S)
T0 = time.time()
def baixa(u):
    try:
        with requests.get(u, headers=H, timeout=30, stream=True) as r:
            if r.status_code != 200: return None
            b = b""
            for p in r.iter_content(65536):
                b += p
                if len(b) > 8_000_000: return None
            return r.url, r.headers.get("content-type", ""), b, r.encoding
    except Exception:
        return None
def texto_pdf(b):
    try: return "\n".join((p.extract_text() or "") for p in PdfReader(io.BytesIO(b)).pages[:60])
    except Exception: return ""
def cidade(uf, mun, valor):
    slug = re.sub(r"[^a-z]", "", mun.lower())
    achou, lidas = set(), 0
    for base in (f"https://www.{slug}.{uf.lower()}.gov.br", f"https://{slug}.{uf.lower()}.gov.br"):
        if baixa(base + "/"): break
    else:
        return uf, mun, achou, 0, "sem site"
    dom = urlparse(base).netloc.replace("www.", "")
    rp = robotparser.RobotFileParser()
    rb = baixa(base + "/robots.txt")
    rp.parse(rb[2].decode("utf-8", "ignore").splitlines() if rb and "text/plain" in rb[1] else [])
    fila = [base + p for p in ("/", "/diariooficial", "/diario-oficial", "/transparencia", "/contratos")]
    visto, ini = set(fila), time.time()
    with ThreadPoolExecutor(3) as ex:
        while fila and lidas < 500 and time.time() - ini < 600:
            lote, fila = [u for u in fila[:12] if rp.can_fetch(UA, u)], fila[12:]
            for r in ex.map(baixa, lote):
                if not r: continue
                url, tipo, b, enc = r
                lidas += 1
                if b[:4] == b"%PDF":
                    t = texto_pdf(b)
                else:
                    if "html" not in tipo: continue
                    bruto = b.decode(enc or "utf-8", "ignore")
                    for h in re.findall(r'href="([^"#]+)"', bruto):
                        v = urljoin(url, html.unescape(h))
                        if urlparse(v).netloc.replace("www.", "") == dom and v not in visto and INTERESSE.search(v) and not re.search(r"\.(jpg|png|css|js|zip|mp4|docx?|xlsx?)($|\?)|login|admin|captcha", v, re.I):
                            visto.add(v)
                            # diario e contratos primeiro
                            if re.search(r"contrat|edition|edicao|materia|\.pdf", v, re.I): fila.insert(0, v)
                            else: fila.append(v)
                    t = html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"(?is)<(script|style).*?</\1>", " ", bruto)))
                for m in CONTRATADA.finditer(t):
                    ano = re.search(r"\b20(1\d|2\d)\b", t[max(0, m.start() - 300):m.end() + 200])
                    achou.add((re.sub(r"\D", "", m[1]), ano[0] if ano else ""))
            time.sleep(0.3)
    return uf, mun, achou, lidas, "ok"
def rodar(parte, partes):
    G = pd.read_csv("site_dados/pix_sem_empresa_por_cidade.csv.gz", sep=";")
    G = G[~G.mun.str.startswith(("ESTADO D", "GOVERNO D")) & (G.valor_sem_empresa >= 700_000)].sort_values("valor_sem_empresa", ascending=False)
    G = G.iloc[parte::partes]
    saida = f"site_dados/pncp_vencedores_sites_{parte}.csv.gz"
    linhas, est = [], []
    def grava():
        pd.DataFrame(linhas, columns=["uf", "mun", "cnpj", "ano"]).to_csv(saida, sep=";", index=False, compression="gzip")
        open(f"relatorios/sites_pref_{parte}.md", "w").write("# Sites de prefeituras, parte %d\nuf;cidade;situacao;paginas;cnpjs\n" % parte + "\n".join(est) + "\n")
    with ThreadPoolExecutor(4) as ex:
        fut = [ex.submit(lambda r: cidade(r.uf, r.mun, r.valor_sem_empresa) if time.time() - T0 < 7500 else (r.uf, r.mun, set(), 0, "sem tempo"), r) for r in G.itertuples()]
        for f in as_completed(fut):
            uf, mun, achou, lidas, sit = f.result()
            linhas.extend((uf, mun, c, a) for c, a in achou)
            est.append(f"{uf};{mun};{sit};{lidas};{len(achou)}")
            grava()
    grava()
