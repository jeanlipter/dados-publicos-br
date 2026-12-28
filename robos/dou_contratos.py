# Extratos de contrato publicados por PREFEITURAS no Diário Oficial da União (seção 3), base aberta mensal da Imprensa Nacional.
# Guarda só (UF, município, ano, CNPJ de 14 dígitos citado no extrato). CPF nunca é guardado.
import requests, re, io, zipfile, unicodedata, os, time
import pandas as pd
from concurrent.futures import ThreadPoolExecutor
H = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia publica)"}
BASE = "https://www.in.gov.br/acesso-a-informacao/dados-abertos/base-de-dados"
MESES = ["Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho", "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro"]
UF = {"ACRE": "AC", "ALAGOAS": "AL", "AMAPA": "AP", "AMAZONAS": "AM", "BAHIA": "BA", "CEARA": "CE", "DISTRITO FEDERAL": "DF", "ESPIRITO SANTO": "ES", "GOIAS": "GO", "MARANHAO": "MA", "MATO GROSSO DO SUL": "MS", "MATO GROSSO": "MT", "MINAS GERAIS": "MG", "PARA": "PA", "PARAIBA": "PB", "PARANA": "PR", "PERNAMBUCO": "PE", "PIAUI": "PI", "RIO DE JANEIRO": "RJ", "RIO GRANDE DO NORTE": "RN", "RIO GRANDE DO SUL": "RS", "RONDONIA": "RO", "RORAIMA": "RR", "SANTA CATARINA": "SC", "SAO PAULO": "SP", "SERGIPE": "SE", "TOCANTINS": "TO"}
def norm(s): return re.sub(r"\s+", " ", unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().upper().replace("-", " ").replace("'", " ")).strip()
CNPJ = re.compile(r"\b\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}\b")
OUT = "site_dados/dou_teste.csv.gz" if os.environ.get("DOU_TESTE") else "site_dados/dou_contratos_prefeituras.csv.gz"
feitos = set()
if os.path.exists(OUT):
    old = pd.read_csv(OUT, sep=";", dtype=str); feitos = set(old.mes_arquivo.dropna())
else:
    old = pd.DataFrame()
def links(ano, mes):
    for t in range(3):
        try:
            r = requests.get(BASE, params={"ano": ano, "mes": mes}, headers=H, timeout=120)
            return sorted(set(u.replace("&amp;", "&") for u in re.findall(r'href="([^"]*/S03\d{6}[^"]*\.zip[^"]*)"', r.text)))
        except Exception: time.sleep(10)
    return []
def um(am):
    ano, mi = am; mes = MESES[mi]; chave_mes = f"{ano}-{mi+1:02d}"
    if chave_mes in feitos: return []
    ls = links(ano, mes)
    if not ls: print("sem arquivo", chave_mes, flush=True); return []
    dados = b""
    for u in ls:  # arquivos divididos em partes (.zip.001, .zip.002) se juntam em sequência
        for t in range(3):
            try: dados += requests.get(u if u.startswith("http") else "https://www.in.gov.br" + u, headers=H, timeout=1800).content; break
            except Exception: time.sleep(20)
    try: z = zipfile.ZipFile(io.BytesIO(dados))
    except Exception as e: print("zip ruim", chave_mes, e, flush=True); return []
    out = []
    for n in z.namelist():
        if not n.lower().endswith(".xml"): continue
        x = z.read(n).decode("utf-8", "replace")
        cat = norm(" ".join(re.findall(r'artCategory="([^"]*)"', x)))
        tipo = norm(" ".join(re.findall(r'artType="([^"]*)"', x)))
        if "PREFEITURA" not in cat and "MUNICIPIO" not in cat: continue
        if not re.search(r"CONTRAT|ADITIV|HOMOLOG|ADJUDIC|ATA DE REGISTRO|RESULTADO", tipo + " " + cat): continue
        uf = next((s for nome, s in sorted(UF.items(), key=lambda k: -len(k[0])) if f"ESTADO D" in cat and nome in cat), None)
        m = re.search(r"(?:PREFEITURA MUNICIPAL|MUNICIPIO) D[EOA]S? ([A-Z ]+?)(?:/|$| SECRETARIA| FUNDO| CAMARA)", cat)
        if not uf or not m: continue
        mun = m.group(1).strip()
        txt = re.sub(r"<[^>]+>", " ", x)
        for c in set(CNPJ.findall(txt)):
            out.append({"uf": uf, "mun": mun, "ano": str(ano), "cnpj": re.sub(r"\D", "", c), "mes_arquivo": chave_mes})
    print("ok", chave_mes, len(out), flush=True)
    return out
L = []
with ThreadPoolExecutor(3) as ex:
    lista_meses = [(2024, 0)] if os.environ.get("DOU_TESTE") else [(a, m) for a in range(2020, 2027) for m in range(12)]
    for res in ex.map(um, lista_meses): L += res
D = pd.concat([old, pd.DataFrame(L)]) if L else old
if len(D):
    D = D.drop_duplicates(); D.to_csv(OUT, sep=";", index=False, compression="gzip")
rel = ["# Extratos de contrato de prefeituras no DOU (seção 3)\n", f"Registros: {len(D):,} · prefeituras {D.groupby(['uf','mun']).ngroups if len(D) else 0} · CNPJs {D.cnpj.nunique() if len(D) else 0}"]
if len(D): rel.append(D.groupby("uf").mun.nunique().sort_values(ascending=False).to_string())
if os.environ.get("DOU_TESTE") and len(D): rel.append("\nExemplos de categoria → município: " + ", ".join(sorted(set(D.uf + " " + D.mun))[:40]))
open("relatorios/dou_teste.md" if os.environ.get("DOU_TESTE") else "relatorios/dou_contratos.md", "w").write("\n".join(rel)); print("\n".join(rel))
