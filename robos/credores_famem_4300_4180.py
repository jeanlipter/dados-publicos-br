# Diário Oficial da FAMEM (municípios do Maranhão), edições em PDF públicas no painel.siganet.net.br.
# Lê os extratos de contrato e guarda SÓ (MA, cidade, CNPJ de 14 dígitos) — nada de nome, nada de CPF.
import subprocess, sys, re, io, time, unicodedata, os
PARTE = re.search(r"famem_(\d+)_(\d+)", os.path.basename(__file__))
INI, FIM = (int(PARTE.group(1)), int(PARTE.group(2))) if PARTE else (4060, 2600)
SUF = ("_%d_%d" % (INI, FIM)) if PARTE else ""
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "pypdf"], check=True)
import requests, urllib3, pandas as pd
from pypdf import PdfReader
from concurrent.futures import ThreadPoolExecutor
urllib3.disable_warnings()
H = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia publica)"}
BASE = "http://painel.siganet.net.br/upload/0000000002/cms/publicacoes/diario/dom-federacao-dos-municipios-do-estado-do-maranhao-ano-%s-edicao-%d-assinado.pdf"
ANOS = ["xx", "xix", "xviii", "xvii", "xxi", "xvi", "xv", "xiv", "xxii"]
import urllib.robotparser
_r = requests.get("http://painel.siganet.net.br/robots.txt", headers=H, timeout=60)
_rp = urllib.robotparser.RobotFileParser(); _rp.parse(_r.text.splitlines() if _r.ok and "html" not in _r.headers.get("content-type", "") else [])
if _r.status_code in (401, 403) or not _rp.can_fetch(H["User-Agent"], BASE % ("xx", 1)): raise SystemExit("robots nao permite")
def norm(s): return re.sub(r"\s+", " ", unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().upper()).strip()
G = pd.read_csv("site_dados/pix_sem_empresa_por_cidade.csv.gz", sep=";")
MUNS = sorted(set(G[G.uf == "MA"].mun) | set(), key=len, reverse=True)
CN = re.compile(r"\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}")
CAB = re.compile(r"(?:PREFEITURA|MUNIC[IÍ]PIO|C[AÂ]MARA) (?:MUNICIPAL )?DE ([A-ZÀ-Ú' ]{3,40}?)(?:\s*[-–/,]\s*MA\b|\n| - | – )")
T0 = time.time()
def edicao(n):
    if time.time() - T0 > 120 * 60: return []
    for a in ANOS:
        try:
            r = requests.get(BASE % (a, n), headers=H, timeout=120, verify=False)
            if r.ok and r.content[:4] == b"%PDF":
                break
        except Exception:
            r = None
    else:
        return []
    out = []
    try:
        txt = "\n".join((p.extract_text() or "") for p in PdfReader(io.BytesIO(r.content)).pages)
    except Exception:
        return []
    up = norm(txt)
    cabs = [(m.start(), m.group(1).strip()) for m in CAB.finditer(up)]
    for m in CN.finditer(up):
        janela = up[max(0, m.start() - 1500):m.start()]
        if "EXTRATO" not in janela and "CONTRATAD" not in janela: continue
        ant = [c for c in cabs if c[0] < m.start()]
        if not ant: continue
        mun = ant[-1][1]
        out.append(("MA", mun, re.sub(r"\D", "", m.group(0))))
    print("edicao", n, len(out), flush=True)
    return out
with ThreadPoolExecutor(10) as ex:
    L = [x for xs in ex.map(edicao, range(INI, FIM, -1)) for x in xs]
D = pd.DataFrame(sorted(set(L)), columns=["uf", "mun", "cnpj"]); D["ano"] = ""; D["portal"] = "diario_famem"
D = D[D.mun.isin(set(G[G.uf == "MA"].mun)) | True]
D.to_csv("site_dados/credores_famem%s.csv.gz" % SUF, sep=";", index=False, compression="gzip")
alvo = D[D.mun.isin(set(G[G.uf == "MA"].mun))]
open("relatorios/credores_famem%s.md" % SUF, "w").write("# Diário da FAMEM (MA)\n\nPares cidade×CNPJ: %d em %d cidades · %d dessas cidades ainda têm pagamento sem empresa única\n" % (len(D), D.mun.nunique(), alvo.mun.nunique()))
print("fim", len(D), D.mun.nunique(), alvo.mun.nunique())
