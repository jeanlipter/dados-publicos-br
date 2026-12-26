# Brasil inteiro: emenda PIX (fontes 1706/2706) nas 5.570 prefeituras pela contabilidade enviada ao Tesouro (Siconfi, MSC).
# Por ano e tipo de despesa: empenhado e pago. Retomável (cache em ~/siconfi_cache). Para sozinho após ~5h10.
import requests, json, os, time, gzip
from concurrent.futures import ThreadPoolExecutor, as_completed
import pandas as pd
B = "https://apidatalake.tesouro.gov.br/ords/siconfi/tt/msc_orcamentaria"
C = os.path.expanduser("~/siconfi_cache"); os.makedirs(C, exist_ok=True)
T0 = time.time(); LIM = 5 * 3600 + 600
S = requests.Session(); S.headers["User-Agent"] = "Mozilla/5.0 (pesquisa transparencia publica)"
CONTAS = {"622130400": "pago", "622130100": "empenhado_a_liquidar", "622130300": "liquidado_a_pagar", "622130200": "em_liquidacao"}
def pagina(p):
    off = 0
    while True:
        for t in range(5):
            try:
                r = S.get(B, params={**p, "offset": off, "limit": 5000}, timeout=300)
                if r.status_code == 200: j = r.json(); break
            except Exception: pass
            time.sleep(5 * (t + 1))
        else:
            raise RuntimeError("falhou")
        yield from j.get("items", [])
        if not j.get("hasMore"): return
        off += len(j.get("items", []))
def baixa(ibge, ano, mes):
    f = f"{C}/{ibge}_{ano}_{mes:02d}.json.gz"
    if os.path.exists(f): return "cache"
    if time.time() - T0 > LIM: return "tempo"
    rows = [{"c": x["conta_contabil"], "f": x.get("fonte_recursos"), "nd": x.get("natureza_despesa"), "fu": x.get("funcao"), "v": x.get("valor"), "nat": x.get("natureza_conta")}
            for x in pagina({"id_ente": ibge, "an_referencia": ano, "me_referencia": mes, "co_tipo_matriz": "MSCC", "classe_conta": 6, "id_tv": "ending_balance"})
            if str(x.get("fonte_recursos") or "")[-3:] == "706" and x.get("conta_contabil") in CONTAS]
    json.dump(rows, gzip.open(f, "wt"))
    return len(rows)
muns = requests.get("https://servicodados.ibge.gov.br/api/v1/localidades/municipios", timeout=120).json()
M = {str(m["id"]): (m["nome"], m["microrregiao"]["mesorregiao"]["UF"]["sigla"]) if m.get("microrregiao") else (m["nome"], "") for m in muns}
# dezembro de cada ano fechado; 2026: último mês disponível (tenta 11, depois 10)
tarefas = [(i, a, 12) for a in (2025, 2024, 2023) for i in M] + [(i, 2026, 11) for i in M]
erros = 0
with ThreadPoolExecutor(10) as ex:
    fut = [ex.submit(baixa, *t) for t in tarefas]
    for x in as_completed(fut):
        try: x.result()
        except Exception: erros += 1
L = []
for i, (nome, uf) in M.items():
    for a, ms in ((2023, 12), (2024, 12), (2025, 12), (2026, 11)):
        f = f"{C}/{i}_{a}_{ms:02d}.json.gz"
        if os.path.exists(f):
            for r in json.load(gzip.open(f, "rt")):
                L.append({"ibge": i, "mun": nome, "uf": uf, "ano": a, "mes": ms, "conta": CONTAS[r["c"]], "fonte": r["f"], "natureza": r["nd"], "funcao": r["fu"],
                          "valor": float(r["v"] or 0) * (1 if (r.get("nat") or "C") == "C" else -1)})
D = pd.DataFrame(L)
feitos = sum(os.path.exists(f"{C}/{i}_{a}_{ms:02d}.json.gz") for i in M for a, ms in ((2023, 12), (2024, 12), (2025, 12), (2026, 11)))
rel = [f"# Emenda PIX nas prefeituras do Brasil inteiro (Siconfi/Tesouro, contabilidade mensal)\n", f"Consultas feitas: {feitos:,} de {len(M)*4:,} · erros {erros}\n"]
if len(D):
    D["valor"] = D.valor.abs()
    G = D.pivot_table(index=["ibge", "mun", "uf", "ano", "natureza", "funcao"], columns="conta", values="valor", aggfunc="sum", fill_value=0).reset_index()
    for c in CONTAS.values():
        if c not in G: G[c] = 0.0
    G["empenhado"] = G[list(CONTAS.values())].sum(axis=1)
    G.to_csv("site_dados/siconfi_pix_mun.csv.gz", sep=";", index=False, compression="gzip")
    rel.append(f"Prefeituras com despesa de emenda PIX: {G.ibge.nunique():,} · empenhado R$ {G.empenhado.sum()/1e9:,.2f} bi · pago R$ {G.pago.sum()/1e9:,.2f} bi")
    rel.append("\nPor ano (pago): " + ", ".join(f"{k}: R$ {v/1e6:,.0f} mi" for k, v in G.groupby('ano').pago.sum().items()))
    rel.append("\n## Por estado (pago, R$ mi)\n" + G.groupby("uf").pago.sum().div(1e6).round(1).sort_values(ascending=False).to_string())
    G["tipo"] = G.natureza.fillna("").str[:4].map({"4490": "Obras e equipamentos", "3390": "Custeio (serviços e material)", "3350": "Repasse a entidades sem fins lucrativos", "4450": "Repasse a entidades (investimento)", "3190": "Pessoal", "3360": "Repasse a entidades privadas", "4590": "Compra de imóveis/participações"}).fillna("Outros")
    rel.append("\n## Em quê (pago, R$ mi)\n" + G.groupby("tipo").pago.sum().div(1e6).round(1).sort_values(ascending=False).to_string())
    rel.append("\n## Cidades que mais pagaram\n" + G.groupby(["uf", "mun"]).pago.sum().sort_values(ascending=False).head(20).map(lambda x: f"R$ {x:,.0f}").to_string())
open("relatorios/siconfi_pix.md", "w").write("\n".join(rel))
