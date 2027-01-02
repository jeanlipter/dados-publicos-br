# Pesquisa, no Querido Diario (diarios oficiais municipais), cada CNPJ candidato dos pagamentos ainda sem empresa,
# so no diario da propria cidade. Vale se o trecho falar de contratacao/pagamento. Guarda SO (UF, cidade, CNPJ, ano).
import requests, re, gzip, json, time, unicodedata, urllib.robotparser
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
H = {"User-Agent": "Mozilla/5.0 (dados publicos; cadeaemenda)"}
API = "https://queridodiario.ok.org.br/api/gazettes"
def norm(s): return re.sub(r"\s+", " ", unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().upper().replace("-", " ").replace("'", " ")).strip()
rp = urllib.robotparser.RobotFileParser()
r = requests.get("https://queridodiario.ok.org.br/robots.txt", headers=H, timeout=30)
if r.status_code in (401, 403): raise SystemExit("robots recusado")
rp.parse(r.text.splitlines() if r.ok and "html" not in r.headers.get("content-type", "") else [])
if not rp.can_fetch(H["User-Agent"], API): raise SystemExit("robots nao permite a API")
IBGE = {}
for m in json.load(gzip.open("site_dados/ibge_municipios.json.gz", "rt")):
    ri = m.get("regiao-imediata") or {}
    uf = (((ri.get("regiao-intermediaria") or {}).get("UF")) or {}).get("sigla")
    if uf: IBGE[(uf, norm(m["nome"]))] = str(m["id"])
E = pd.read_csv("site_dados/pix_extratos_empresas.csv.gz", sep=";", dtype=str)
E = E[E.cnpj.isna() & E.candidatas.notna()]
E["valor"] = E.valor.astype(float)
alvo = {}
for uf, mun, cs, v in E[["uf", "mun", "candidatas", "valor"]].itertuples(index=False):
    for c in cs.split(","):
        c = c.strip().zfill(14)
        if (uf, mun) in IBGE: alvo[(uf, mun, c)] = alvo.get((uf, mun, c), 0) + v
fila = sorted(alvo, key=alvo.get, reverse=True)
print("pesquisas a fazer:", len(fila), "cidades:", len({k[:2] for k in fila}), flush=True)
BOM = re.compile(r"contrat|vencedor|credor|homolog|adjudic|empenho|pagament|fornecedor|licitac|dispensa", re.I)
def get(p):
    for t in range(3):
        try:
            x = requests.get(API, params=p, headers=H, timeout=60)
            if x.status_code == 200: return x.json()
            if x.status_code in (401, 403): raise SystemExit("recusado")
        except requests.RequestException: pass
        time.sleep(5 * (t + 1))
    return None
cobre, achou, falha, T0 = {}, set(), 0, time.time()
def tem(cid):
    if cid not in cobre:
        j = get({"territory_ids": IBGE[cid], "size": 1}); cobre[cid] = bool(j and j.get("total_gazettes"))
    return cobre[cid]
def um(k):
    global falha
    uf, mun, c = k
    if time.time() - T0 > 100 * 60 or not tem((uf, mun)): return None
    f = f"{c[:2]}.{c[2:5]}.{c[5:8]}/{c[8:12]}-{c[12:]}"
    j = get({"territory_ids": IBGE[(uf, mun)], "querystring": f'"{f}"', "size": 5, "excerpt_size": 600, "number_of_excerpts": 3})
    if j is None: falha += 1; return None
    for g in j.get("gazettes", []):
        t = " ".join(g.get("excerpts") or [])
        if re.sub(r"\D", "", f) in re.sub(r"\D", "", t) and BOM.search(t):
            return (uf, mun, c, str(g.get("date", ""))[:4])
def grava():
    pd.DataFrame(sorted(achou), columns=["uf", "mun", "cnpj", "ano"]).to_csv("site_dados/pncp_vencedores_qd_cnpj.csv.gz", sep=";", index=False, compression="gzip")
    open("relatorios/credores_qd_cnpj.md", "w").write(f"pesquisas: {len(fila)}\ncidades cobertas: {sum(cobre.values())} de {len(cobre)}\nachados: {len(achou)}\nfalhas: {falha}\n")
with ThreadPoolExecutor(5) as ex:
    for i, x in enumerate(ex.map(um, fila)):
        if x: achou.add(x)
        if i % 300 == 299: grava(); print(i + 1, "achados", len(achou), "cobertas", sum(cobre.values()), flush=True)
grava()
print(open("relatorios/credores_qd_cnpj.md").read())
