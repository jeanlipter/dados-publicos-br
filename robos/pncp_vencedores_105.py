# Vencedores das compras publicadas no PNCP pelas prefeituras que ainda têm emenda PIX sem empresa identificada.
# Guarda só CNPJ de empresa (pessoa física fica de fora). O número no nome do arquivo é a parte (de 16, a partir de 100).
import os, re, glob, time, requests, unicodedata
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
PARTES = 16
parte = int(re.search(r"_(\d+)\.py$", os.path.basename(__file__)).group(1)) - 100
UA = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)", "Accept": "application/json"}
def norm(s): return re.sub(r"\s+", " ", unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().upper().replace("-", " ").replace("'", " ")).strip()
S = pd.read_csv("site_dados/pix_sem_empresa_por_cidade.csv.gz", sep=";")
S = S[~S.mun.str.startswith(("ESTADO D", "GOVERNO D"))].sort_values("valor_sem_empresa", ascending=False).reset_index(drop=True)
# cidades já lidas na primeira rodada não voltam
FEITAS = set()
for f in glob.glob("site_dados/pncp_vencedores_[0-9].csv.gz"):
    d = pd.read_csv(f, sep=";", dtype=str); FEITAS |= set(zip(d.uf, d.mun))
S = S[[(u, m) not in FEITAS for u, m in zip(S.uf, S.mun)]].reset_index(drop=True)
IBGE = {}
for m in requests.get("https://servicodados.ibge.gov.br/api/v1/localidades/municipios", headers=UA, timeout=120).json():
    uf = (((m.get("regiao-imediata") or {}).get("regiao-intermediaria") or {}).get("UF") or {}).get("sigla")
    if uf: IBGE[(uf, norm(m["nome"]))] = m["id"]
t0 = time.time(); ERROS = [0]; LIMITE = [0]
def get(u, **p):
    for espera in (0, 3, 12):
        time.sleep(espera)
        try:
            r = requests.get(u, params=p or None, headers=UA, timeout=60)
            if r.status_code in (204, 404): return None
            if r.ok: return r.json()
            if r.status_code == 429: LIMITE[0] += 1; time.sleep(20)
        except Exception: pass
    ERROS[0] += 1
def compras(ibge):
    for mod in (4, 5, 8, 9, 6, 7):  # obras primeiro
        for ano in (2024, 2025, 2023, 2026):
            p = 1
            while True:
                j = get("https://pncp.gov.br/api/consulta/v1/contratacoes/publicacao", dataInicial=f"{ano}0101", dataFinal=f"{ano}1231",
                        codigoModalidadeContratacao=mod, codigoMunicipioIbge=ibge, pagina=p, tamanhoPagina=50)
                if not j: break
                for x in j.get("data") or []:
                    o = x.get("orgaoEntidade") or {}
                    if o.get("esferaId") == "M": yield o.get("cnpj"), x.get("anoCompra"), x.get("sequencialCompra")
                if p >= min(j.get("totalPaginas") or 0, 20): break
                p += 1
def vencedores(c):
    org, ano, seq = c
    base = f"https://pncp.gov.br/api/pncp/v1/orgaos/{org}/compras/{ano}/{seq}/itens"
    out = set()
    for it in (get(base, pagina=1, tamanhoPagina=100) or [])[:100]:
        if not it.get("temResultado"): continue
        for x in get(f"{base}/{it['numeroItem']}/resultados") or []:
            d = re.sub(r"\D", "", str(x.get("niFornecedor")))
            if x.get("tipoPessoa") == "PJ" and len(d) == 14: out.add((d, ano))
    return out
linhas, feitas = [], 0
saida = f"site_dados/pncp_vencedores_r2_{parte}.csv.gz"
for r in S.iloc[parte::PARTES].itertuples():
    ib = IBGE.get((r.uf, r.mun))
    if not ib or time.time() - t0 > 130 * 60: continue
    cs = []
    for c in compras(ib):
        cs.append(c)
        if len(cs) >= 600 or time.time() - t0 > 130 * 60: break
    with ThreadPoolExecutor(24) as ex:
        v = set().union(*ex.map(vencedores, cs)) if cs else set()
    linhas += [(r.uf, r.mun, c, a) for c, a in v]; feitas += 1
    pd.DataFrame(linhas, columns=["uf", "mun", "cnpj", "ano"]).to_csv(saida, sep=";", index=False, compression="gzip")
    print(r.uf, r.mun, "compras", len(cs), "empresas", len({c for c, _ in v}), "erros", ERROS[0], "429:", LIMITE[0], "min", int((time.time() - t0) / 60), flush=True)
print("cidades:", feitas, "linhas:", len(linhas), "erros:", ERROS[0])
