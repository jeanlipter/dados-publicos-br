# Vencedores das compras da própria prefeitura no PNCP, pelo endereço de cada compra (CNPJ / ano / número em sequência).
# A lista por cidade do PNCP dá tempo esgotado; o endereço direto da compra responde rápido.
# Guarda só CNPJ de empresa (pessoa física fica de fora). O número no nome do arquivo é a parte (de 8).
import os, re, glob, time, requests
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
PARTES = 4
parte = int(re.search(r"_(\d+)\.py$", os.path.basename(__file__)).group(1)) % 100
H = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)", "Accept": "application/json"}
E = pd.read_csv("site_dados/pix_extratos_empresas.csv.gz", sep=";", dtype=str, usecols=["uf", "mun", "ente_cnpj", "cnpj", "valor"])
E = E[E.cnpj.isna() & ~E.mun.str.startswith(("ESTADO D", "GOVERNO D"))].copy()
E["valor"] = E.valor.astype(float); E["ente_cnpj"] = E.ente_cnpj.fillna("").str.replace(r"\D", "", regex=True).str.zfill(14)
G = E.groupby(["uf", "mun"]).agg(valor=("valor", "sum"), orgaos=("ente_cnpj", lambda x: sorted(set(x) - {"0" * 14}))).reset_index()
# cidades já lidas na rodada anterior não voltam
FEITAS = set()
for f in glob.glob("site_dados/pncp_vencedores_r[34]_*.csv.gz"):
    d = pd.read_csv(f, sep=";", dtype=str); FEITAS |= set(zip(d.uf, d.mun))
G = G[[(u, m) not in FEITAS for u, m in zip(G.uf, G.mun)]]
print("cidades por ler:", len(G), "já lidas:", len(FEITAS), flush=True)
G = G.sort_values(["valor", "uf", "mun"], ascending=[False, True, True]).iloc[parte::PARTES]
t0 = time.time(); ERROS = [0]; LIMITE = [0]; PEDIDOS = [0]
S = requests.Session(); S.headers.update(H)
def get(u, **p):
    for espera in (0, 3, 15):
        time.sleep(espera); PEDIDOS[0] += 1
        try:
            r = S.get(u, params=p or None, timeout=40)
            if r.status_code in (204, 400, 404): return []
            if r.status_code == 429: LIMITE[0] += 1; time.sleep(30); continue
            if r.ok: return r.json()
        except Exception: pass
    ERROS[0] += 1
def compra(a):
    org, ano, seq = a
    base = f"https://pncp.gov.br/api/pncp/v1/orgaos/{org}/compras/{ano}/{seq}/itens"
    its = get(base, pagina=1, tamanhoPagina=100)
    if not its: return its is None, set()  # sem resposta conta como "pode existir"
    out = set()
    for it in [i for i in its if i.get("temResultado")][:60]:
        for x in get(f"{base}/{it['numeroItem']}/resultados") or []:
            d = re.sub(r"\D", "", str(x.get("niFornecedor")))
            if x.get("tipoPessoa") == "PJ" and len(d) == 14: out.add((d, ano))
    return True, out
linhas, feitas, total = [], 0, 0
saida = f"site_dados/pncp_vencedores_r6_{parte}.csv.gz"
for r in G.itertuples():
    if time.time() - t0 > 135 * 60: break
    achou, n = set(), 0
    for org in r.orgaos[:3]:
        for ano in (2025, 2024, 2023, 2026):
            ini = 1
            while ini < 1500 and time.time() - t0 < 138 * 60:
                lote = [(org, ano, s) for s in range(ini, ini + 24)]
                with ThreadPoolExecutor(8) as ex: res = list(ex.map(compra, lote))
                existe = sum(e for e, _ in res); n += existe
                for _, v in res: achou |= v
                if existe == 0: break  # 24 números seguidos sem compra: acabou o ano
                ini += 24
    linhas += [(r.uf, r.mun, c, a) for c, a in achou]; feitas += 1; total += n
    pd.DataFrame(linhas, columns=["uf", "mun", "cnpj", "ano"]).to_csv(saida, sep=";", index=False, compression="gzip")
    print(r.uf, r.mun, "compras", n, "empresas", len({c for c, _ in achou}), "pedidos", PEDIDOS[0], "erros", ERROS[0], "429:", LIMITE[0], "min", int((time.time() - t0) / 60), flush=True)
print("cidades:", feitas, "compras:", total, "linhas:", len(linhas), "erros:", ERROS[0], "429:", LIMITE[0])
