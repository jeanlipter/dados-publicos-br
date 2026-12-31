# Vencedores das compras de órgãos do próprio governo do estado no PNCP (o robô das prefeituras os deixa de fora).
# Guarda só CNPJ de empresa. Órgãos: os que assinam contratos estaduais no PNCP + os das contas da emenda PIX.
import os, re, time, glob, requests
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
H = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)", "Accept": "application/json"}
S = requests.Session(); S.headers.update(H)

def rodar(uf, ente, parte=0, partes=1, minutos=130):
    t0 = time.time(); os.makedirs("dl/pncp", exist_ok=True)
    rel = requests.get("https://api.github.com/repos/jeanlipter/dados-publicos-br/releases/tags/dados-pncp", timeout=60).json()
    for a in rel.get("assets", []):
        if a["name"].endswith(".csv.gz"): open("dl/pncp/" + a["name"], "wb").write(requests.get(a["browser_download_url"], timeout=300).content)
    E = pd.read_csv("site_dados/pix_extratos_empresas.csv.gz", sep=";", dtype=str, usecols=["uf", "mun", "ente_cnpj"])
    orgs = set(E[(E.uf == uf) & (E.mun == ente)].ente_cnpj.dropna().str.replace(r"\D", "", regex=True).str.zfill(14))
    for f in glob.glob("dl/pncp/*.csv.gz"):
        try: d = pd.read_csv(f, sep=";", dtype=str, usecols=["esfera", "uf", "orgao_cnpj"])
        except Exception: continue
        orgs |= set(d[(d.esfera == "E") & (d.uf == uf)].orgao_cnpj.dropna())
    orgs = sorted(orgs - {"0" * 14}); meus = orgs[parte::partes]
    print("órgãos do estado:", len(orgs), "nesta parte:", len(meus), flush=True)
    erros = [0]
    def get(u, **p):
        for espera in (0, 3, 15):
            time.sleep(espera)
            try:
                r = S.get(u, params=p or None, timeout=40)
                if r.status_code in (204, 400, 404): return []
                if r.status_code == 429: time.sleep(30); continue
                if r.ok: return r.json()
            except Exception: pass
        erros[0] += 1
    def compra(a):
        org, ano, seq = a
        base = f"https://pncp.gov.br/api/pncp/v1/orgaos/{org}/compras/{ano}/{seq}/itens"
        its = get(base, pagina=1, tamanhoPagina=100)
        if not its: return its is None, set()
        out = set()
        for it in [i for i in its if i.get("temResultado")][:60]:
            for x in get(f"{base}/{it['numeroItem']}/resultados") or []:
                d = re.sub(r"\D", "", str(x.get("niFornecedor")))
                if x.get("tipoPessoa") == "PJ" and len(d) == 14: out.add((d, ano))
        return True, out
    achou, total = set(), 0
    saida = f"site_dados/pncp_vencedores_estado_{uf.lower()}_{parte}.csv.gz"
    for i, org in enumerate(meus):
        for ano in (2025, 2024, 2023, 2026):
            ini = 1
            while ini < 3000 and time.time() - t0 < minutos * 60:
                with ThreadPoolExecutor(8) as ex: res = list(ex.map(compra, [(org, ano, s) for s in range(ini, ini + 24)]))
                existe = sum(e for e, _ in res); total += existe
                for _, v in res: achou |= v
                if existe == 0: break
                ini += 24
        pd.DataFrame([(uf, ente, c, a) for c, a in sorted(achou)], columns=["uf", "mun", "cnpj", "ano"]).to_csv(saida, sep=";", index=False, compression="gzip")
        print(i + 1, "/", len(meus), "compras", total, "empresas", len({c for c, _ in achou}), "erros", erros[0], "min", int((time.time() - t0) / 60), flush=True)
        if time.time() - t0 >= minutos * 60: break
    os.makedirs("relatorios", exist_ok=True)
    open(f"relatorios/pncp_estado_{uf.lower()}_{parte}.md", "w").write(f"órgãos {len(meus)} compras {total} empresas {len({c for c, _ in achou})} erros {erros[0]}\n")
