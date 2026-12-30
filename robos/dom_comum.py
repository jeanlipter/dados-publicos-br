# Diarios oficiais dos municipios (diariomunicipal.com.br; robots.txt libera). Usa o formulario publico de calendario,
# baixa o PDF de cada edicao e guarda SO (UF, cidade, CNPJ citado como CONTRATADA(O), ano). Sem nomes e sem CPF.
import requests, re, io, sys, time, datetime as dt, unicodedata, subprocess
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "pypdf"], check=True)
import logging, pandas as pd
from pypdf import PdfReader
logging.getLogger("pypdf").setLevel(logging.ERROR)
H = {"User-Agent": "Mozilla/5.0 (dados publicos; cadeaemenda)"}
def norm(s): return re.sub(r"[ \t]+", " ", unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().upper().replace("-", " ").replace("'", " "))
CONTR = re.compile(r"CONTRATAD[AO]S?\b(?:(?!CONTRATANTE).){0,260}?(\d{2}\.\d{3}\.\d{3}\s?/\s?\d{4}\s+?\d{2}|\d{2}\.\d{3}\.\d{3}\s?/\s?\d{4}\s?\d{2})", re.S)
def rodar(codigo, uf, parte=0, partes=1, desde="2022-01-01", minutos=135, ate=None, sufixo=""):
    T0 = time.time()
    saida = f"site_dados/pncp_vencedores_dom_{codigo}_{parte}{sufixo}.csv.gz"
    rel = f"relatorios/dom_{codigo}_{parte}{sufixo}.md"
    base = f"https://www.diariomunicipal.com.br/{codigo}/"
    s = requests.Session(); s.headers.update(H)
    def token():
        for n in range(5):
            try: t = s.get(base, timeout=90).text; break
            except requests.RequestException:
                t = ""; time.sleep(30 * (n + 1))
        f = re.search(r'<form name="calendar".*?</form>', t, re.S)
        return dict(re.findall(r'name="(calendar\[[^\]]+\])"[^>]*?value="([^"]*)"', f.group(0))) if f else None
    campos = token()
    if campos is None:
        open(rel, "w").write(f"{codigo}: sem calendario publico\n"); return
    E = pd.read_csv("site_dados/pix_extratos_empresas.csv.gz", sep=";", dtype=str, usecols=["uf", "mun"])
    muns = sorted({m for m in E[E.uf == uf].mun.dropna() if not m.startswith(("ESTADO D", "GOVERNO D"))}, key=len, reverse=True)
    CID = re.compile(r"(?:PREFEITURA(?: MUNICIPAL)? (?:DE|DO|DA)|MUNICIPIO (?:DE|DO|DA))\s+(" + "|".join(re.escape(m) for m in muns) + r")\b")
    linhas, vistas, dias, falhas, eds = set(), set(), 0, 0, 0
    d, fim = (dt.date.fromisoformat(ate) if ate else dt.date.today()), dt.date.fromisoformat(desde)
    while d >= fim and time.time() - T0 < minutos * 60:
        dia, d = d, d - dt.timedelta(days=1)
        if dia.toordinal() % partes != parte: continue
        dias += 1
        try:
            campos.update({"calendar[day]": str(dia.day), "calendar[month]": str(dia.month), "calendar[year]": str(dia.year)})
            x = s.post(base + "materia/calendario", data=campos, timeout=90)
            if "json" not in x.headers.get("content-type", ""):
                campos = token() or campos; falhas += 1; continue
            j = x.json()
            for e in j.get("edicao") or []:
                if e["link_diario"] in vistas: continue
                vistas.add(e["link_diario"])
                p = s.get(j["url_arquivos"] + e["link_diario"] + ".pdf", timeout=180)
                if p.content[:4] != b"%PDF": falhas += 1; continue
                t = norm("\n".join((pg.extract_text() or "") for pg in PdfReader(io.BytesIO(p.content)).pages))
                eds += 1
                cids = [(m.start(), m.group(1)) for m in CID.finditer(t)]
                i = 0; atual = None
                for m in CONTR.finditer(t):
                    while i < len(cids) and cids[i][0] <= m.end(): atual = cids[i][1]; i += 1
                    if atual: linhas.add((uf, atual, re.sub(r"\D", "", m.group(1)), str(dia.year)))
        except Exception:
            falhas += 1
        if dias % 10 == 0 or d < fim: grava(linhas, saida, rel, codigo, dias, eds, falhas, d)
        time.sleep(0.5)
    grava(linhas, saida, rel, codigo, dias, eds, falhas, d)
def grava(linhas, saida, rel, codigo, dias, eds, falhas, d):
    pd.DataFrame(sorted(linhas), columns=["uf", "mun", "cnpj", "ano"]).to_csv(saida, sep=";", index=False, compression="gzip")
    open(rel, "w").write(f"# Diario {codigo}\ndias={dias} edicoes={eds} falhas={falhas} parou_em={d} pares={len(linhas)}\n")
