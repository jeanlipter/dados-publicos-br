# Diario Oficial do Estado do Tocantins: secao "Publicacoes dos Municipios". Guarda SO (UF, cidade, CNPJ citado, ano). Sem nomes e sem CPF.
import requests, re, io, sys, time, subprocess, unicodedata, urllib.robotparser
try: import pypdf
except ImportError:
    if subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--user", "pypdf"]).returncode: subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--user", "--break-system-packages", "pypdf"], check=True)
import logging, pandas as pd
from pypdf import PdfReader
logging.getLogger("pypdf").setLevel(logging.ERROR)
H = {"User-Agent": "Mozilla/5.0 (dados publicos; cadeaemenda)"}
def norm(s): return re.sub(r"[ \t]+", " ", unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().upper().replace("-", " ").replace("'", " "))
CNPJ = re.compile(r"(?<!\d)(\d{2}\.?\d{3}\.?\d{3}\s?/\s?\d{4}\s?\d{2})(?!\d)")
def rodar(parte, partes, ini=4530, fim=6100, minutos=135):
    T0 = time.time(); base = "https://doe.to.gov.br"
    saida = f"site_dados/pncp_vencedores_doe_to_{parte}.csv.gz"; rel = f"relatorios/doe_to_{parte}.md"
    s = requests.Session(); s.headers.update(H)
    rp = urllib.robotparser.RobotFileParser()
    r = s.get(base + "/robots.txt", timeout=60)
    rp.parse(r.text.splitlines() if r.status_code == 200 and "html" not in r.headers.get("content-type", "") else [])
    if r.status_code in (401, 403) or not rp.can_fetch(H["User-Agent"], base + "/diario/5016/download"):
        open(rel, "w").write(f"DOE-TO: robots.txt nao permite (st={r.status_code})\n"); return
    E = pd.read_csv("site_dados/pix_extratos_empresas.csv.gz", sep=";", dtype=str, usecols=["uf", "mun"])
    muns = sorted({m for m in E[E.uf == "TO"].mun.dropna() if not m.startswith(("ESTADO D", "GOVERNO D"))}, key=len, reverse=True)
    alt = "|".join(re.escape(m) for m in muns)
    CID = re.compile(rf"(?:^ ?({alt}) ?$|(?:PREFEITURA(?: MUNICIPAL)?|MUNICIPIO) (?:DE|DO|DA) ({alt})\b)", re.M)
    linhas, lidos, secao, falhas, ult = set(), 0, 0, 0, ini
    def grava():
        pd.DataFrame(sorted(linhas), columns=["uf", "mun", "cnpj", "ano"]).to_csv(saida, sep=";", index=False, compression="gzip")
        open(rel, "w").write(f"# DOE-TO parte {parte}\nlidos={lidos} com_secao={secao} falhas={falhas} ultimo_id={ult} pares={len(linhas)}\n")
    for i in range(fim - (fim - parte) % partes, ini - 1, -partes):  # do mais novo para o mais antigo
        if time.time() - T0 > minutos * 60: break
        ult = i
        try:
            p = s.get(f"{base}/diario/{i}/download", timeout=180)
            if p.content[:4] != b"%PDF": falhas += 1; continue
            t = norm("\n".join((pg.extract_text() or "") for pg in PdfReader(io.BytesIO(p.content)).pages))
            lidos += 1
            oc = [m.start() for m in re.finditer("PUBLICACOES DOS MUNICIPIOS", t)]
            if not oc: continue
            secao += 1
            a = re.search(r"DE (20[12]\d)\b", t); ano = a.group(1) if a else ""
            if ano and ano < "2022": continue
            corpo = t[oc[1] if len(oc) > 1 else oc[0]:]
            c = corpo.rfind("PUBLICACOES PARTICULARES")
            if c > 2000: corpo = corpo[:c]
            cids = [(m.start(), m.group(1) or m.group(2)) for m in CID.finditer(corpo)]
            k = 0; atual = None
            for m in CNPJ.finditer(corpo):
                while k < len(cids) and cids[k][0] <= m.start(): atual = cids[k][1]; k += 1
                if atual: linhas.add(("TO", atual, re.sub(r"\D", "", m.group(1)), ano))
        except Exception:
            falhas += 1
        if lidos % 10 == 0: grava()
        time.sleep(0.5)
    grava()
