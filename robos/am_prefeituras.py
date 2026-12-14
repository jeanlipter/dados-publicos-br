"""AM: empenhos e pagamentos dos órgãos municipais do Amazonas pela API do TCE-AM (econtasapi)."""
import os, re, json, time, requests
import pandas as pd
from concurrent.futures import ThreadPoolExecutor
UA = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"}
B = "https://econtasapi.tce.am.gov.br/transparencia/dados-abertos"
ANOS = [int(a) for a in (os.environ.get("ANOS") or "2025 2024 2023 2026").split()]
os.makedirs("site_dados/am", exist_ok=True); os.makedirs("relatorios", exist_ok=True)
out = ["# AM — empenhos e pagamentos dos órgãos municipais (TCE-AM)\n", "Fonte: https://econtasapi.tce.am.gov.br/swagger-ui/index.html\n"]
def pega(tipo, ug, ano, mes):
    for espera in (0, 5, 20, 60):
        time.sleep(espera)
        try:
            r = requests.get(f"{B}/{tipo}/{ug}/{ano}/{mes}", headers=UA, timeout=120)
            if r.status_code == 200: return r.json() or []
            if r.status_code in (400, 404): return []
        except Exception: pass
    return None
# 1) descobrir as unidades gestoras existentes (ids de 1 a 3000) testando dezembro e janeiro do ano mais recente completo
def existe(ug):
    for mes in (1, 6, 12):
        d = pega("empenhos", ug, 2025, mes)
        if d: return (ug, d[0].get("nomeUnidadeGestora"), d[0].get("cnpjUnidadeGestora"))
    return None
with ThreadPoolExecutor(16) as ex:
    ugs = [u for u in ex.map(existe, range(1, 3001)) if u]
pd.DataFrame(ugs, columns=["ug", "nome", "cnpj"]).to_csv("site_dados/am/unidades.csv.gz", index=False, sep=";", compression="gzip")
out.append(f"Unidades gestoras encontradas: {len(ugs)} (ex.: {[u[1] for u in ugs[:5]]})")
for ano in ANOS:
    linhas, falhas = [], 0
    def mes_ug(arg):
        ug, mes = arg
        return pega("empenhos", ug, ano, mes)
    tarefas = [(u[0], m) for u in ugs for m in range(1, 13)]
    with ThreadPoolExecutor(16) as ex:
        for res in ex.map(mes_ug, tarefas):
            if res is None: falhas += 1
            else: linhas.extend(res)
    d = pd.DataFrame(linhas)
    if d.empty:
        out.append(f"\n## {ano}: nada"); continue
    if ano == ANOS[0]: out.append(f"Campos dos empenhos: {list(d.columns)}")
    vcols = [c for c in d.columns if re.match(r"^vl", c)]
    for c in vcols: d[c] = pd.to_numeric(d[c], errors="coerce").fillna(0)
    doc = d.get("cnpjCnpjCredor", pd.Series("", index=d.index)).astype(str)
    pf = (doc.str.replace(r"\D", "", regex=True).str.len() == 11) | d.get("codTipoPessoa", pd.Series("", index=d.index)).astype(str).isin(["1", "F"])
    d.loc[pf, "cnpjCnpjCredor"] = "CPF oculto"; d.loc[pf, "nomCredor"] = "Pessoa física"
    keys = [c for c in ["idUnidadeGestora", "nomeUnidadeGestora", "cnpjCnpjCredor", "nomCredor"] + [c for c in d.columns if re.search(r"fonte", c, re.I)] if c in d.columns]
    d[keys] = d[keys].fillna("(não informado)").astype(str)
    g = d.groupby(keys)[vcols].sum().reset_index()
    g.to_csv(f"site_dados/am/empenhos_{ano}.csv.gz", index=False, sep=";", compression="gzip")
    out.append(f"\n## {ano}\nEmpenhos: {len(d):,} · unidades: {d.idUnidadeGestora.nunique()} · falhas de consulta: {falhas}")
    for c in vcols: out.append(f"{c}: total R$ {d[c].sum():,.2f} · resumo R$ {g[c].sum():,.2f} · diferença R$ {abs(g[c].sum()-d[c].sum()):,.2f}")
    open("relatorios/am_prefeituras.md", "w").write("\n".join(out) + "\n")
open("relatorios/am_prefeituras.md", "w").write("\n".join(out) + "\n"); print("\n".join(out)[:5000])
