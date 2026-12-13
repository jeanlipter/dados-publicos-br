"""Partes 1.6 e 1.7: convênios e contratos de repasse (Transferegov) e os pagamentos às empresas.
Liga: emenda -> proposta -> convênio -> dinheiro federal que entrou (desembolso) + contrapartida da prefeitura
      -> licitação -> contrato -> pagamento a cada fornecedor.
Confere as contas de cada convênio e lista o que não fecha (sem acusar: "conta a explicar").
Fonte: https://api-publica.transferegov.gestao.gov.br/downloads/dadosgov/ (atualizado todo dia)."""
import io, os, re, sys, zipfile, requests
import pandas as pd

UA = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"}
B = "https://api-publica.transferegov.gestao.gov.br/downloads/dadosgov/"
os.makedirs("relatorios", exist_ok=True); os.makedirs("site_dados", exist_ok=True); os.makedirs("dados", exist_ok=True)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import chave

def baixar(nome, usecols=None, chunks=False):
    p = f"dados/{nome}.zip"
    if not os.path.exists(p):
        with requests.get(B + nome + ".zip", headers=UA, timeout=1800, stream=True) as r:
            r.raise_for_status()
            with open(p, "wb") as f:
                for b in r.iter_content(1 << 20): f.write(b)
    z = zipfile.ZipFile(p)
    info = next(i for i in z.infolist() if i.filename.lower().endswith(".csv"))
    kw = dict(sep=";", dtype=str, encoding="utf-8", encoding_errors="replace", usecols=usecols, low_memory=False)
    return pd.read_csv(z.open(info), chunksize=500_000, **kw) if chunks else pd.read_csv(z.open(info), **kw)

def num(s):
    return pd.to_numeric(s.astype(str).str.strip().str.replace(".", "", regex=False).str.replace(",", ".", regex=False), errors="coerce")

def r(v): return f"R$ {v:,.2f}"

out = ["# Partes 1.6 e 1.7 — convênios e pagamentos às empresas\n",
       "Fonte: Transferegov, arquivos completos (siconv_*). Valores em reais. Nada é apagado: o que não fecha vai para a lista de contas a explicar.\n"]

# ---------- convênios ----------
cv = baixar("siconv_convenio")
out_dup = cv.NR_CONVENIO.duplicated().sum()
for c in ["VL_GLOBAL_CONV", "VL_REPASSE_CONV", "VL_CONTRAPARTIDA_CONV", "VL_EMPENHADO_CONV", "VL_DESEMBOLSADO_CONV", "VL_INGRESSO_CONTRAPARTIDA", "VL_RENDIMENTO_APLICACAO"]:
    cv[c] = num(cv[c]).fillna(0)
pr = baixar("siconv_proposta", usecols=["ID_PROPOSTA", "UF_PROPONENTE", "MUNIC_PROPONENTE", "COD_MUNIC_IBGE", "DESC_ORGAO_SUP", "NATUREZA_JURIDICA",
                                        "MODALIDADE", "IDENTIF_PROPONENTE", "NM_PROPONENTE", "OBJETO_PROPOSTA", "ANO_PROP"])
cv = cv.merge(pr, on="ID_PROPOSTA", how="left")
sem_prop = cv.UF_PROPONENTE.isna().sum()
cv["cidade"] = [chave(u, m) for u, m in zip(cv.UF_PROPONENTE, cv.MUNIC_PROPONENTE)]
out.append(f"## Convênios\n\nTotal: {len(cv):,} convênios · valor global {r(cv.VL_GLOBAL_CONV.sum())} · federal {r(cv.VL_REPASSE_CONV.sum())} · "
           f"contrapartida {r(cv.VL_CONTRAPARTIDA_CONV.sum())} · sem proposta ligada: {sem_prop:,} · números de convênio repetidos: {out_dup:,}\n")
d = (cv.VL_GLOBAL_CONV - cv.VL_REPASSE_CONV - cv.VL_CONTRAPARTIDA_CONV).round(2)
out.append(f"Conferência 1 — valor global = federal + contrapartida: fecha em {(d.abs() < 0.01).sum():,}; não fecha em {(d.abs() >= 0.01).sum():,} (diferença somada {r(d.abs().sum())})")

# ---------- desembolsos (dinheiro federal que entrou na conta do convênio) ----------
de = baixar("siconv_desembolso", usecols=["NR_CONVENIO", "ANO_DESEMBOLSO", "VL_DESEMBOLSADO"])
de["v"] = num(de.VL_DESEMBOLSADO).fillna(0)
ds = de.groupby("NR_CONVENIO").v.sum()
cv["desembolso_arquivo"] = cv.NR_CONVENIO.map(ds).fillna(0)
d = (cv.desembolso_arquivo - cv.VL_DESEMBOLSADO_CONV).round(2)
out.append(f"Conferência 2 — soma dos desembolsos = desembolsado do convênio: fecha em {(d.abs() < 0.01).sum():,}; não fecha em {(d.abs() >= 0.01).sum():,} (diferença {r(d.abs().sum())})")
out.append("\nDinheiro federal que entrou nas contas dos convênios, por ano:\n\n" + de.groupby("ANO_DESEMBOLSO").v.sum().tail(10).to_frame("R$").to_markdown(floatfmt=",.2f"))

# ---------- contrapartida ----------
ic = baixar("siconv_ingresso_contrapartida")
ic["v"] = num(ic.VL_INGRESSO_CONTRAPARTIDA).fillna(0)
cv["contrapartida_arquivo"] = cv.NR_CONVENIO.map(ic.groupby("NR_CONVENIO").v.sum()).fillna(0)
d = (cv.contrapartida_arquivo - cv.VL_INGRESSO_CONTRAPARTIDA).round(2)
out.append(f"\nConferência 3 — contrapartida depositada (arquivo) = campo do convênio: fecha em {(d.abs() < 0.01).sum():,}; não fecha em {(d.abs() >= 0.01).sum():,}")

# ---------- pagamentos às empresas ----------
pg_conv, pg_forn = [], []
tipos = {}
for ch in baixar("siconv_pagamento", usecols=["NR_CONVENIO", "IDENTIF_FORNECEDOR", "NOME_FORNECEDOR", "TP_MOV_FINANCEIRA", "DATA_PAG", "VL_PAGO"], chunks=True):
    ch["v"] = num(ch.VL_PAGO).fillna(0)
    ch["ano"] = ch.DATA_PAG.astype(str).str[-4:]
    pf = ch.IDENTIF_FORNECEDOR.astype(str).str.replace(r"\D", "", regex=True).str.len() == 11
    ch.loc[pf, "IDENTIF_FORNECEDOR"] = "CPF oculto"; ch.loc[pf, "NOME_FORNECEDOR"] = "Pessoa física"
    for t, v in ch.groupby("TP_MOV_FINANCEIRA").v.sum().items(): tipos[t] = tipos.get(t, 0) + v
    pg_conv.append(ch.groupby("NR_CONVENIO").v.sum())
    pg_forn.append(ch.groupby(["NR_CONVENIO", "IDENTIF_FORNECEDOR", "NOME_FORNECEDOR"], dropna=False).agg(v=("v", "sum"), n=("v", "size"), ultimo=("ano", "max")))
pgc = pd.concat(pg_conv).groupby(level=0).sum()
pgf = pd.concat(pg_forn).groupby(level=[0, 1, 2]).agg(v=("v", "sum"), n=("n", "sum"), ultimo=("ultimo", "max")).reset_index()
cv["pago_fornecedores"] = cv.NR_CONVENIO.map(pgc).fillna(0)
out.append(f"\n## Pagamentos feitos com o dinheiro dos convênios\n\nTotal pago: {r(pgc.sum())} · fornecedores diferentes: {pgf.IDENTIF_FORNECEDOR.nunique():,}\n")
out.append("Por tipo de movimento:\n\n" + pd.Series(tipos).sort_values(ascending=False).to_frame("R$").to_markdown(floatfmt=",.2f"))
entrou = cv.VL_DESEMBOLSADO_CONV + cv.VL_INGRESSO_CONTRAPARTIDA + cv.VL_RENDIMENTO_APLICACAO
mais = cv[cv.pago_fornecedores > entrou + 1]
out.append(f"\nConferência 4 — pago às empresas ≤ dinheiro que entrou (federal + contrapartida + rendimentos): "
           f"fecha em {len(cv) - len(mais):,}; pagou mais do que entrou em {len(mais):,} convênios (excesso {r((mais.pago_fornecedores - entrou[mais.index]).sum())}) — conta a explicar")
parado = cv[(cv.VL_DESEMBOLSADO_CONV > 0) & (cv.pago_fornecedores == 0) & cv.SIT_CONVENIO.str.contains("execu", case=False, na=False)]
out.append(f"Dinheiro federal na conta e nenhum pagamento a fornecedor, com convênio em execução: {len(parado):,} convênios ({r(parado.VL_DESEMBOLSADO_CONV.sum())}) — ponto de atenção")

top = pgf[pgf.IDENTIF_FORNECEDOR != "CPF oculto"].groupby(["IDENTIF_FORNECEDOR", "NOME_FORNECEDOR"]).agg(v=("v", "sum"), convenios=("NR_CONVENIO", "nunique")).sort_values("v", ascending=False).head(25)
out.append("\nFornecedores que mais receberam (todos os anos):\n\n" + top.to_markdown(floatfmt=",.2f"))

# ---------- licitações e contratos ----------
li = baixar("siconv_licitacao", usecols=["ID_LICITACAO", "NR_CONVENIO", "MODALIDADE_LICITACAO", "TP_PROCESSO_COMPRA", "STATUS_LICITACAO", "VALOR_LICITACAO"])
li["v"] = num(li.VALOR_LICITACAO)
glob = li.NR_CONVENIO.map(cv.drop_duplicates("NR_CONVENIO").set_index("NR_CONVENIO").VL_GLOBAL_CONV)
absurdo = li[(li.v > 100 * glob) & (li.v > 1e7)]
out.append(f"\n## Licitações e contratos\n\nLicitações: {len(li):,} · com valor absurdo (mais de 100 vezes o valor do convênio, provável erro de digitação): {len(absurdo):,} — somam {r(absurdo.v.sum())} e ficam fora das somas")
ct = baixar("siconv_contrato", usecols=["ID_LICITACAO", "ID_CONTRATO", "OBJETO_CONTRATO", "TIPO_AQUISICAO_CONTRATO", "VALOR_GLOBAL_CONTRATO", "ID_FORNECEDOR_CONTRATO", "NOME_FORNECEDOR_CONTRATO", "DATA_ASSINATURA_CONTRATO"])
ct["v"] = num(ct.VALOR_GLOBAL_CONTRATO).fillna(0)
ct = ct.merge(li[["ID_LICITACAO", "NR_CONVENIO", "MODALIDADE_LICITACAO"]], on="ID_LICITACAO", how="left")
pf = ct.ID_FORNECEDOR_CONTRATO.astype(str).str.replace(r"\D", "", regex=True).str.len() == 11
ct.loc[pf, "ID_FORNECEDOR_CONTRATO"] = "CPF oculto"; ct.loc[pf, "NOME_FORNECEDOR_CONTRATO"] = "Pessoa física"
cv["contratado"] = cv.NR_CONVENIO.map(ct.groupby("NR_CONVENIO").v.sum()).fillna(0)
out.append(f"Contratos: {len(ct):,} · valor {r(ct.v.sum())} · sem licitação ligada: {ct.NR_CONVENIO.isna().sum():,}")
out.append("\nContratos por tipo:\n\n" + ct.groupby("TIPO_AQUISICAO_CONTRATO").v.agg(["sum", "size"]).sort_values("sum", ascending=False).to_markdown(floatfmt=",.2f"))

# ---------- emendas ligadas aos convênios ----------
em = baixar("siconv_emenda", usecols=["ID_PROPOSTA", "NR_EMENDA", "NOME_PARLAMENTAR", "TIPO_PARLAMENTAR", "VALOR_REPASSE_EMENDA"])
em["v"] = num(em.VALOR_REPASSE_EMENDA)
emc = em.merge(cv[["ID_PROPOSTA", "NR_CONVENIO", "ANO"]], on="ID_PROPOSTA", how="inner")
out.append(f"\n## Emendas dentro dos convênios\n\nLinhas emenda x convênio: {len(emc):,} · convênios com emenda: {emc.NR_CONVENIO.nunique():,} de {len(cv):,} · valor das emendas {r(emc.v.sum())}")
out.append("\nPor tipo, convênios assinados de 2023 em diante:\n\n" + emc[emc.ANO >= "2023"].groupby("TIPO_PARLAMENTAR").v.agg(["sum", "size"]).to_markdown(floatfmt=",.2f"))
emc.drop(columns="ANO").to_csv("site_dados/convenios_emendas.csv.gz", index=False, sep=";", compression="gzip")

# ---------- por cidade e por ano ----------
cv["ano"] = cv.ANO
pc = cv[cv.ano >= "2019"].groupby(["cidade", "ano"]).agg(convenios=("NR_CONVENIO", "size"), global_=("VL_GLOBAL_CONV", "sum"),
     federal=("VL_REPASSE_CONV", "sum"), contrapartida=("VL_CONTRAPARTIDA_CONV", "sum"), entrou=("VL_DESEMBOLSADO_CONV", "sum"),
     pago=("pago_fornecedores", "sum"))
out.append(f"\nCidades com convênio desde 2019: {pc.index.get_level_values(0).nunique():,}")

# ---------- conferência com Macedônia ----------
mac = cv[cv.cidade == "SP|MACEDONIA"].sort_values("ANO", ascending=False)
cols = ["NR_CONVENIO", "ANO", "SIT_CONVENIO", "OBJETO_PROPOSTA", "VL_GLOBAL_CONV", "VL_REPASSE_CONV", "VL_CONTRAPARTIDA_CONV", "VL_DESEMBOLSADO_CONV", "pago_fornecedores", "contratado"]
m = mac[cols].head(15).copy(); m["OBJETO_PROPOSTA"] = m.OBJETO_PROPOSTA.astype(str).str[:60]
out.append("\n## Conferência com o protótipo — Macedônia (SP)\n\n" + m.to_markdown(index=False, floatfmt=",.2f"))
q = cv[cv.NR_CONVENIO == "981393"]
out.append(f"\nConvênio 981393 (quadras de areia): " + ("; ".join(f"{c}={q.iloc[0][c]}" for c in cols) if len(q) else "não encontrado"))

# ---------- saídas para o site ----------
keep = ["NR_CONVENIO", "ID_PROPOSTA", "ANO", "cidade", "UF_PROPONENTE", "COD_MUNIC_IBGE", "IDENTIF_PROPONENTE", "NM_PROPONENTE", "NATUREZA_JURIDICA",
        "DESC_ORGAO_SUP", "MODALIDADE", "SIT_CONVENIO", "SITUACAO_CONTRATACAO", "DIA_ASSIN_CONV", "DIA_FIM_VIGENC_CONV", "OBJETO_PROPOSTA",
        "VL_GLOBAL_CONV", "VL_REPASSE_CONV", "VL_CONTRAPARTIDA_CONV", "VL_EMPENHADO_CONV", "VL_DESEMBOLSADO_CONV", "VL_INGRESSO_CONTRAPARTIDA",
        "VL_RENDIMENTO_APLICACAO", "pago_fornecedores", "contratado"]
s = cv[cv.ANO >= "2015"][keep].copy(); s["OBJETO_PROPOSTA"] = s.OBJETO_PROPOSTA.astype(str).str[:400]
s.to_csv("site_dados/convenios.csv.gz", index=False, sep=";", compression="gzip")
ids = set(s.NR_CONVENIO)
pgf[pgf.NR_CONVENIO.isin(ids)].to_csv("site_dados/convenios_fornecedores.csv.gz", index=False, sep=";", compression="gzip")
ct[ct.NR_CONVENIO.isin(ids)].drop(columns=["VALOR_GLOBAL_CONTRATO"]).assign(OBJETO_CONTRATO=lambda x: x.OBJETO_CONTRATO.astype(str).str[:300]).to_csv(
    "site_dados/convenios_contratos.csv.gz", index=False, sep=";", compression="gzip")
pc.to_csv("site_dados/convenios_por_cidade.csv.gz", sep=";", compression="gzip")
out.append(f"\nArquivos para o site: convênios desde 2015 ({len(s):,}), fornecedores por convênio, contratos, emendas por convênio e resumo por cidade.")
open("relatorios/convenios.md", "w").write("\n".join(out) + "\n")
print("\n".join(out)[:20000])
