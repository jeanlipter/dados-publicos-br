# Brasil inteiro: saídas das contas específicas da emenda PIX (extrato público do Transferegov, o mesmo que o Portal da Transparência mostra).
# Guarda só: plano de ação, município, data, valor, tipo de operação, tipo de pessoa e, para EMPRESA (tipo 2), os 8 dígitos visíveis do CNPJ.
# Nunca guarda nome, CPF, banco, agência ou conta. Retomável (~/extrato_cache). Para sozinho após ~5h10.
import requests, json, os, time, gzip, re
from concurrent.futures import ThreadPoolExecutor, as_completed
import pandas as pd
B = "https://especiais.transferegov.sistema.gov.br/maisbrasil-transferencia-especial-backend/api/public"
D = "https://api.transferegov.gestao.gov.br/transferenciasespeciais/plano_acao_especial"
C = os.path.expanduser("~/extrato_cache"); os.makedirs(C, exist_ok=True)
T0 = time.time(); LIM = 5 * 3600 + 600
S = requests.Session(); S.headers.update({"User-Agent": "Mozilla/5.0 (pesquisa transparencia publica)", "Accept": "application/json"})
def get(url, **p):
    for t in range(5):
        try:
            r = S.get(url, params=p, timeout=180)
            if r.status_code == 200: return r.json()
            if r.status_code in (400, 404): return None
        except Exception: pass
        time.sleep(4 * (t + 1))
    raise RuntimeError("falhou")
# lista de planos de ação (API de dados abertos)
fp = f"{C}/planos2.json.gz"
if not os.path.exists(fp) or time.time() - os.path.getmtime(fp) > 6 * 86400:
    P, off = [], 0
    while True:
        lote = get(D, select="id_plano_acao,ano_plano_acao,cnpj_beneficiario_plano_acao,nome_beneficiario_plano_acao,uf_beneficiario_plano_acao,codigo_parlamentar_emenda_plano_acao,nome_parlamentar_emenda_plano_acao", limit=1000, offset=off, order="id_plano_acao")
        if not lote: break
        P += lote; off += len(lote)
        if len(lote) < 1000: break
    json.dump(P, gzip.open(fp, "wt"))
P = json.load(gzip.open(fp, "rt"))
RECENTES = {p["id_plano_acao"] for p in P if int(p.get("ano_plano_acao") or 0) >= time.localtime().tm_year - 2}
def um(pid):
    f = f"{C}/{pid}.json.gz"
    # planos dos últimos anos ainda movimentam a conta: relê se o arquivo tem mais de 6 dias
    if os.path.exists(f) and not (pid in RECENTES and time.time() - os.path.getmtime(f) > 6 * 86400): return "cache"
    if time.time() - T0 > LIM: return "tempo"
    contas = get(f"{B}/extrato-bancario/contas", planoAcaoId=pid) or []
    saidas = []
    for c in contas:
        pg = 0
        while True:
            e = get(f"{B}/extrato-bancario", planoAcaoId=pid, page=pg, size=100, dadoBancarioId=c.get("id"))
            if not e: break
            for x in e.get("content", []):
                if x.get("tipoOperacao") != "D": continue
                tp = str(x.get("tipoPessoaDepositante") or "")
                vis = re.sub(r"\D", "", str(x.get("cpfCnpjDepositante") or "")) if tp == "2" else ""
                saidas.append({"data": x.get("dataMovimento") or x.get("dataEvento"), "valor": x.get("valorLancamento"), "op": (x.get("descricaoOperacao") or "")[:40],
                               "tp": tp, "cnpj8": vis if len(vis) == 8 else "", "exec": c.get("executorCnpj")})
            pg += 1
            if pg >= (e.get("totalPages") or 0): break
    json.dump(saidas, gzip.open(f, "wt"))
    return len(saidas)
erros = 0
ids = [p["id_plano_acao"] for p in sorted(P, key=lambda p: -int(p.get("ano_plano_acao") or 0))]
with ThreadPoolExecutor(8) as ex:
    fut = [ex.submit(um, i) for i in ids]
    for x in as_completed(fut):
        try: x.result()
        except Exception: erros += 1
L = []
info = {p["id_plano_acao"]: p for p in P}
feitos = 0
for i in ids:
    f = f"{C}/{i}.json.gz"
    if not os.path.exists(f): continue
    feitos += 1
    p = info[i]
    for s in json.load(gzip.open(f, "rt")):
        L.append({"plano": i, "ano_emenda": p.get("ano_plano_acao"), "uf": p.get("uf_beneficiario_plano_acao"), "ente_cnpj": p.get("cnpj_beneficiario_plano_acao"),
                  "ente": p.get("nome_beneficiario_plano_acao"), "parlamentar": p.get("nome_parlamentar_emenda_plano_acao"), **s})
X = pd.DataFrame(L)
rel = [f"# Extratos das contas da emenda PIX (Transferegov) — saídas\n", f"Planos de ação: {len(P):,} · extratos lidos: {feitos:,} · erros {erros}\n"]
if len(X):
    X["valor"] = pd.to_numeric(X.valor, errors="coerce").abs()
    X["ano"] = X.data.astype(str).str[:4]
    pag = X[~X.op.str.contains(r"APLIC|Aplica|Resgate|RENDE|Provis|Movimento do Dia", case=False, na=False)]
    X.to_csv("site_dados/pix_extratos_saidas.csv.gz", sep=";", index=False, compression="gzip")
    # várias emendas usam a mesma conta: nos totais, cada lançamento conta uma vez (o arquivo guarda todos, por plano)
    CH = ["ente_cnpj", "data", "valor", "op", "tp", "cnpj8", "exec"]
    X = X.assign(occ=X.groupby(CH + ["plano"], dropna=False).cumcount()).drop_duplicates(CH + ["occ"]).drop(columns="occ")
    pag = X[~X.op.str.contains(r"APLIC|Aplica|Resgate|RENDE|Provis|Movimento do Dia", case=False, na=False)]
    rel.append(f"Saídas: {len(X):,} · R$ {X.valor.sum()/1e9:,.2f} bi · sem aplicação/resgate: R$ {pag.valor.sum()/1e9:,.2f} bi")
    rel.append("Por tipo de pessoa (sem aplicações): " + ", ".join(f"{ {'2':'empresa','1':'pessoa física','0':'não informado'}.get(k,k)}: R$ {v/1e6:,.0f} mi" for k, v in pag.groupby('tp').valor.sum().items()))
    rel.append("Empresas com 8 dígitos visíveis: " + f"{(pag.cnpj8 != '').sum():,} pagamentos, R$ {pag[pag.cnpj8 != ''].valor.sum()/1e9:,.2f} bi")
    rel.append("\nPor ano do pagamento: " + ", ".join(f"{k}: R$ {v/1e6:,.0f} mi" for k, v in pag.groupby('ano').valor.sum().items()))
    rel.append("\n## Tipos de operação\n" + X.groupby("op").valor.agg(["count", "sum"]).sort_values("sum", ascending=False).head(15).to_string())
open("relatorios/pix_extratos.md", "w").write("\n".join(rel))
