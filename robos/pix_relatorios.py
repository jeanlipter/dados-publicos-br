# Brasil inteiro: pagamentos declarados pelas prefeituras no Relatório de Gestão de cada emenda PIX (Transferegov, público).
# Aprovado pelo Jean em 27/12/2026, com estas regras de privacidade:
# - guarda só recebedores EMPRESA (CNPJ): CNPJ, nome, valor, data, natureza e descrição curta;
# - pessoa física: só quantidade e soma, sem nome nem CPF;
# - nunca guarda o histórico do relatório (tem CPF de servidores);
# - apaga de nome e descrição qualquer número com cara de CPF (empresário individual usa o nome da pessoa).
import requests, json, os, time, gzip, re
from concurrent.futures import ThreadPoolExecutor, as_completed
import pandas as pd

B = "https://especiais.transferegov.sistema.gov.br/maisbrasil-transferencia-especial-backend/api/public"
D = "https://api.transferegov.gestao.gov.br/transferenciasespeciais"
C = os.path.expanduser("~/relatorio_cache"); os.makedirs(C, exist_ok=True)
T0 = time.time(); LIM = 5 * 3600 + 600
S = requests.Session(); S.headers.update({"User-Agent": "Mozilla/5.0 (pesquisa transparencia publica)", "Accept": "application/json"})


def get(url, **p):
    for t in range(5):
        try:
            r = S.get(url, params=p, timeout=180)
            if r.status_code == 200:
                return r.json()
            if r.status_code in (400, 403, 404):
                return None
        except Exception:
            pass
        time.sleep(4 * (t + 1))
    raise RuntimeError("falhou")


def todos(rota, campos):
    out, off = [], 0
    while True:
        lote = get(f"{D}/{rota}", select=campos, limit=1000, offset=off, order=campos.split(",")[0])
        if not lote:
            break
        out += lote; off += len(lote)
        if len(lote) < 1000:
            break
    return out


def dig(s):
    return re.sub(r"\D", "", str(s or ""))


CPF = re.compile(r"\d{3}\.?\d{3}\.?\d{3}-?\d{2}")


def limpa(s, n):
    return CPF.sub("", re.sub(r"\s+", " ", str(s or "")))[:n].strip()


REL = todos("relatorio_gestao_novo_especial", "id_relatorio_gestao_novo,id_plano_acao,tipo_relatorio_gestao_novo,situacao_relatorio_gestao_novo,valor_executado_relatorio_gestao_novo")
PLA = {p["id_plano_acao"]: p for p in todos("plano_acao_especial", "id_plano_acao,ano_plano_acao,cnpj_beneficiario_plano_acao,nome_beneficiario_plano_acao,uf_beneficiario_plano_acao,nome_parlamentar_emenda_plano_acao")}
print("relatórios:", len(REL), "planos:", len(PLA), flush=True)


def um(rid):
    f = f"{C}/{rid}.json.gz"
    if os.path.exists(f) and time.time() - os.path.getmtime(f) < 6 * 86400:
        return "cache"
    if time.time() - T0 > LIM:
        return "tempo"
    j = get(f"{B}/relatorio-gestao/{rid}") or {}
    docs = []
    for d in j.get("listaDocLiq") or []:
        cnpj = dig(d.get("cnpjRecebedor"))
        pj = len(cnpj) == 14
        docs.append({"data": d.get("dataPagamento"), "valor": d.get("valorPagamento"), "natureza": d.get("natureza"), "situacao": d.get("situacao"),
                     "pj": pj, "cnpj": cnpj if pj else "",
                     "nome": limpa(d.get("nomeRecebedor"), 120) if pj else "",
                     "descricao": limpa(d.get("descricao"), 300) if pj else ""})
    json.dump({"docs": docs}, gzip.open(f, "wt"))
    return len(docs)


erros = 0
with ThreadPoolExecutor(8) as ex:
    fut = [ex.submit(um, r["id_relatorio_gestao_novo"]) for r in REL]
    for x in as_completed(fut):
        try:
            x.result()
        except Exception:
            erros += 1

L, PF, lidos = [], [], 0
for r in REL:
    f = f"{C}/{r['id_relatorio_gestao_novo']}.json.gz"
    if not os.path.exists(f):
        continue
    lidos += 1
    p = PLA.get(r["id_plano_acao"], {})
    base = {"relatorio": r["id_relatorio_gestao_novo"], "plano": r["id_plano_acao"], "tipo_rel": r.get("tipo_relatorio_gestao_novo"),
            "sit_rel": r.get("situacao_relatorio_gestao_novo"), "ano_emenda": p.get("ano_plano_acao"), "uf": p.get("uf_beneficiario_plano_acao"),
            "ente_cnpj": p.get("cnpj_beneficiario_plano_acao"), "ente": p.get("nome_beneficiario_plano_acao"),
            "parlamentar": p.get("nome_parlamentar_emenda_plano_acao")}
    for d in json.load(gzip.open(f, "rt"))["docs"]:
        if d["pj"]:
            L.append({**base, **d})
        else:
            PF.append({"uf": base["uf"], "valor": d["valor"]})

X = pd.DataFrame(L); Y = pd.DataFrame(PF)
rel = ["# Pagamentos declarados nos Relatórios de Gestão da emenda PIX (Transferegov)\n",
       f"Relatórios: {len(REL):,} · lidos: {lidos:,} · erros {erros}\n"]
if len(X):
    X["valor"] = pd.to_numeric(X.valor, errors="coerce")
    X["ente14"] = X.ente_cnpj.map(dig).str.zfill(14)
    X["para_propria_prefeitura"] = X.cnpj == X.ente14
    X.drop(columns=["pj"]).to_csv("site_dados/pix_relatorios_pagamentos.csv.gz", sep=";", index=False, compression="gzip")
    emp = X[~X.para_propria_prefeitura]
    rel.append(f"Pagamentos a empresas: {len(emp):,} · R$ {emp.valor.sum()/1e9:,.2f} bi · {emp.cnpj.nunique():,} empresas · {emp.ente.nunique():,} entes")
    rel.append(f"Para a própria prefeitura: R$ {X[X.para_propria_prefeitura].valor.sum()/1e6:,.1f} mi")
    rel.append(f"Pessoa física (só total): {len(Y):,} pagamentos · R$ {pd.to_numeric(Y.valor, errors='coerce').sum()/1e6:,.1f} mi" if len(Y) else "Pessoa física: nenhum")
    rel.append("\n## Por estado (R$ mi)\n" + emp.groupby("uf").valor.sum().div(1e6).round(1).sort_values(ascending=False).to_string())
    rel.append("\n## Empresas que mais receberam\n" + emp.groupby(["cnpj", "nome"]).valor.sum().sort_values(ascending=False).head(20).map(lambda v: f"R$ {v:,.0f}").to_string())
open("relatorios/pix_relatorios.md", "w").write("\n".join(rel))
