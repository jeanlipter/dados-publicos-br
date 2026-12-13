"""MG (estado por estado): emendas dos deputados estaduais de Minas Gerais.
Fonte: dados.mg.gov.br, conjunto portal_emendas_estaduais (indicações + execução com credor).
Saída no formato comum a todos os estados: site_dados/estados/MG_emendas.csv.gz e MG_pagamentos.csv.gz; relatorios/estado_MG.md"""
import io, os, re, sys, requests
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
UA = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"}
os.makedirs("site_dados/estados", exist_ok=True); os.makedirs("relatorios", exist_ok=True)
pk = requests.get("https://dados.mg.gov.br/api/3/action/package_show", params={"id": "portal_emendas_estaduais"}, headers=UA, timeout=60).json()["result"]

def ler(url):
    c = requests.get(url, headers=UA, timeout=600).content
    for enc in ("utf-8-sig", "latin-1"):
        for sep in (";", ","):
            try:
                d = pd.read_csv(io.BytesIO(c), sep=sep, dtype=str, encoding=enc)
                if d.shape[1] > 5: return d
            except Exception: pass
    return pd.DataFrame()

def num(s):
    t = s.astype(str).str.strip()
    t = t.where(~t.str.contains(","), t.str.replace(".", "", regex=False).str.replace(",", ".", regex=False))
    return pd.to_numeric(t, errors="coerce").fillna(0)

res = {r["name"]: r["url"] for r in pk["resources"]}
ind = ler(next(u for n, u in res.items() if re.search(r"indica", n, re.I)))
exe_anos = [(n, u) for n, u in res.items() if re.match(r"execu..o 20\d\d", n, re.I)]
out = ["# Minas Gerais — emendas dos deputados estaduais\n", f"Fonte: {pk['title']} (dados.mg.gov.br) · indicações: {len(ind):,} linhas\n"]
for c in ["valor_indicacao", "valor_empenhado", "valor_liquidado", "valor_pago"]:
    ind[c] = num(ind[c])
ind["ano"] = ind.ano_exercicio
e = pd.DataFrame({"uf": "MG", "ano": ind.ano, "deputado": ind.responsavel, "tipo": ind.tipo_indicacao, "impositiva": ind.indicador_impositividade,
                  "status": ind.status_indicacao, "municipio_ibge": ind.municipio_ibge, "municipio": ind.municipio,
                  "beneficiario_cnpj": ind.beneficiario_cnpj, "beneficiario": ind.beneficiario_nome, "beneficiario_tipo": ind.beneficiario_tipo,
                  "orgao": ind.uo_sigla, "area": ind.funcao_descricao, "objeto": ind.descricao_indicacao.astype(str).str[:300],
                  "instrumento": ind.get("instrumento_numero"), "valor_indicado": ind.valor_indicacao, "empenhado": ind.valor_empenhado,
                  "liquidado": ind.valor_liquidado, "pago": ind.valor_pago})
e.to_csv("site_dados/estados/MG_emendas.csv.gz", index=False, sep=";", compression="gzip")
out.append("Por ano:\n\n" + e.groupby("ano")[["valor_indicado", "empenhado", "pago"]].sum().to_markdown(floatfmt=",.2f"))
out.append(f"\nDeputados diferentes: {e.deputado.nunique():,} · cidades: {e.municipio_ibge.nunique():,} de 853 · beneficiários: {e.beneficiario_cnpj.nunique():,}")
out.append("\nPara quem foi (tipo de beneficiário):\n\n" + e.groupby("beneficiario_tipo").pago.sum().sort_values(ascending=False).to_frame("pago R$").to_markdown(floatfmt=",.2f"))
out.append("\nDeputados que mais tiveram emenda paga (todos os anos):\n\n" + e.groupby("deputado").agg(pago=("pago", "sum"), cidades=("municipio_ibge", "nunique")).sort_values("pago", ascending=False).head(15).to_markdown(floatfmt=",.2f"))
sem_cidade = e[e.municipio_ibge.isna() | (e.municipio_ibge.astype(str).str.strip() == "")]
out.append(f"\nIndicações sem cidade: {len(sem_cidade):,} (R$ {sem_cidade.pago.sum():,.2f} pagos)")

# execução por credor (quem recebeu de fato)
ex = []
for n, u in exe_anos:
    d = ler(u)
    if d.empty: continue
    d["ano"] = re.search(r"20\d\d", n).group(0)
    ex.append(d)
if ex:
    x = pd.concat(ex)
    x["pago"] = num(x.valor_pago_financeiro) + num(x.get("valor_pago_rpnp", pd.Series(0, index=x.index))) + num(x.get("valor_pago_rpp", pd.Series(0, index=x.index)))
    x["empenhado"] = num(x.valor_despesa_empenhada)
    cred = x.cnpj_cpf_credor_formatado.astype(str)
    pf = cred.str.replace(r"\D", "", regex=True).str.len() == 11
    x.loc[pf, "cnpj_cpf_credor_formatado"] = "CPF oculto"; x.loc[pf, "razao_social_credor"] = "Pessoa física"
    p = x.groupby(["ano", "cnpj_cpf_credor_formatado", "razao_social_credor", "unidade_orcamentaria_sigla", "elemento_despesa_descricao"], dropna=False)[["empenhado", "pago"]].sum().reset_index()
    p.insert(0, "uf", "MG")
    p.to_csv("site_dados/estados/MG_pagamentos.csv.gz", index=False, sep=";", compression="gzip")
    out.append("\n## Pagamentos (execução, com quem recebeu)\n\n" + x.groupby("ano")[["empenhado", "pago"]].sum().to_markdown(floatfmt=",.2f"))
    out.append("\nQuem mais recebeu (todos os anos):\n\n" + p.groupby(["cnpj_cpf_credor_formatado", "razao_social_credor"]).pago.sum().sort_values(ascending=False).head(15).to_frame("R$").to_markdown(floatfmt=",.2f"))
    # conferência: indicações x execução por ano (o pago da indicação inclui restos de anos anteriores; a execução é por ano de pagamento)
    ci = e.groupby("ano").pago.sum(); cx = x.groupby("ano").pago.sum()
    out.append("\nConferência pago (indicações, por ano da emenda) x pago (execução, por ano do pagamento):\n\n" + pd.DataFrame({"indicações": ci, "execução": cx}).to_markdown(floatfmt=",.2f"))
    out.append(f"\nTotal: indicações R$ {ci.sum():,.2f} · execução R$ {cx.sum():,.2f} · diferença R$ {ci.sum() - cx.sum():,.2f} (a explicar: anos cobertos diferentes e restos a pagar)")
open("relatorios/estado_MG.md", "w").write("\n".join(out) + "\n")
print("\n".join(out)[:8000])
