"""Emendas PIX (Transferências Especiais) de todo o Brasil pelo Transferegov: deputado → cidade → objeto/metas → executado."""
import requests, time, os, re
import pandas as pd
UA = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"}
B = "https://api.transferegov.gestao.gov.br/transferenciasespeciais"
os.makedirs("site_dados/pix", exist_ok=True)
def tudo(t, sel=None):
    lin, off, N = [], 0, 1000
    while True:
        for k in range(5):
            try:
                p = {"limit": N, "offset": off}
                r = requests.get(f"{B}/{t}", params=p, headers=UA, timeout=300); r.raise_for_status(); js = r.json(); break
            except Exception as e:
                print(t, off, e); time.sleep(10 * (k + 1)); js = None
        if js is None: raise RuntimeError(f"{t} offset {off}")
        lin += js
        if len(js) < N:
            d = pd.DataFrame(lin)
            return d[[c for c in d.columns if not re.search(r"banco|agencia|conta|bancari", c)]]
        off += N
pa = tudo("plano_acao_especial", "id_plano_acao,codigo_plano_acao,ano_plano_acao,situacao_plano_acao,cnpj_beneficiario_plano_acao,nome_beneficiario_plano_acao,uf_beneficiario_plano_acao,nome_parlamentar_emenda_plano_acao,numero_emenda_parlamentar_plano_acao,codigo_descricao_areas_politicas_publicas_plano_acao,valor_custeio_plano_acao,valor_investimento_plano_acao")
ex = tudo("executor_especial", "id_plano_acao,id_executor,cnpj_executor,nome_executor,objeto_executor,vl_custeio_executor,vl_investimento_executor")
me = tudo("meta_especial", "id_executor,id_meta,sequencial_meta,desc_meta,un_medida_meta,qt_uniade_meta,vl_custeio_emenda_especial_meta,vl_investimento_emenda_especial_meta,qt_meses_meta")
rg = tudo("relatorio_gestao_novo_especial")
rga = tudo("relatorio_gestao_especial")
emp = tudo("empenho_especial"); dh = tudo("documento_habil_especial"); ob = tudo("ordem_pagamento_ordem_bancaria_especial")
print("empenho cols", list(emp.columns)); print("dh cols", list(dh.columns)); print("ob cols", list(ob.columns))
obok = ob[ob.descricao_situacao_op.astype(str).str.contains("Enviada|Paga|Efetivad", case=False)]
dhp = dh[dh.id_dh.isin(obok.id_dh)].copy(); dhp["valor_dh"] = pd.to_numeric(dhp.valor_dh, errors="coerce").fillna(0)
chave = "id_plano_acao" if "id_plano_acao" in emp.columns else None
if chave:
    pago_uniao = dhp.merge(emp[["id_empenho", chave]], on="id_empenho").groupby(chave).valor_dh.sum().rename("pago_uniao").reset_index()
else:
    pago_uniao = pd.DataFrame(columns=["id_plano_acao", "pago_uniao"])
print("planos com pagamento da União:", len(pago_uniao), "R$", pago_uniao.pago_uniao.sum() if len(pago_uniao) else 0)
for nome, d in [("empenhos_uniao", emp), ("docs_uniao", dh), ("ordens_uniao", ob)]:
    d.to_csv(f"site_dados/pix/{nome}.csv.gz", sep=";", index=False)
pt = tudo("plano_trabalho_especial", "id_plano_acao,situacao_plano_trabalho,data_inicio_execucao_plano_trabalho,data_fim_execucao_plano_trabalho,prazo_execucao_meses_plano_trabalho")
for nome, d in [("planos", pa), ("executores", ex), ("metas", me), ("relatorios_gestao", rg), ("relatorios_gestao_antigos", rga), ("planos_trabalho", pt)]:
    d.to_csv(f"site_dados/pix/{nome}.csv.gz", sep=";", index=False)
pa["valor"] = pd.to_numeric(pa.valor_custeio_plano_acao, errors="coerce").fillna(0) + pd.to_numeric(pa.valor_investimento_plano_acao, errors="coerce").fillna(0)
rg["dt"] = pd.to_datetime(rg.data_e_hora_relatorio_gestao_novo, errors="coerce")
ult = rg.sort_values("dt").groupby("id_plano_acao").tail(1)[["id_plano_acao", "tipo_relatorio_gestao_novo", "valor_executado_relatorio_gestao_novo", "valor_pendente_relatorio_gestao_novo"]]
j = pa.merge(ult, on="id_plano_acao", how="left")
j["executado"] = pd.to_numeric(j.valor_executado_relatorio_gestao_novo, errors="coerce")
obj = ex.groupby("id_plano_acao").objeto_executor.agg(lambda s: " | ".join(str(x).strip()[:150] for x in s.dropna().unique()[:3])).rename("objeto")
j = j.merge(obj, on="id_plano_acao", how="left").merge(pago_uniao, on="id_plano_acao", how="left")
j.to_csv("site_dados/pix/emendas_pix_brasil.csv.gz", sep=";", index=False)
f = j[pd.to_numeric(j.ano_plano_acao, errors="coerce") >= 2023]
out = ["# Emendas PIX — Brasil (Transferegov)\n", f"Planos de ação: {len(pa):,} · executores: {len(ex):,} · metas: {len(me):,} · relatórios de gestão: {len(rg):,}\n",
       "## 2023 em diante, por UF\n",
       f.groupby("uf_beneficiario_plano_acao").agg(emendas=("id_plano_acao", "count"), valor=("valor", "sum"), com_objeto=("objeto", lambda s: s.notna().sum()), com_relatorio=("executado", lambda s: s.notna().sum()), pago_uniao=("pago_uniao", "sum"), executado=("executado", "sum")).sort_values("valor", ascending=False).to_markdown(floatfmt=",.2f"),
       "\n## Exemplo RJ (maiores)\n", f[f.uf_beneficiario_plano_acao == "RJ"].sort_values("valor", ascending=False).head(10)[["ano_plano_acao", "nome_beneficiario_plano_acao", "nome_parlamentar_emenda_plano_acao", "valor", "executado", "objeto"]].to_markdown(index=False, floatfmt=",.2f")]
open("relatorios/transferegov_pix.md", "w").write("\n".join(out) + "\n")
