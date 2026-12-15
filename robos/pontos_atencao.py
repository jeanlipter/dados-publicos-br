"""ETAPA 2 (preparação): pontos de atenção — sempre como PERGUNTA, com a fonte de cada dado. Nunca acusação."""
import pandas as pd, glob, os, re, datetime
os.makedirs("site_dados/pontos", exist_ok=True)
HOJE = pd.Timestamp(datetime.date.today())
def dig(s): return re.sub(r"\D", "", str(s))
out = ["# Pontos de atenção — rascunho da Etapa 2 (não publicado)\n",
       "Cada ponto é uma PERGUNTA a partir de dados oficiais, com a fonte. Há explicações legítimas possíveis para todos.\n"]
# --- pares cidade × empresa pagos com emenda (todos os estados ligados)
pares = []
for f in glob.glob("site_dados/*_pix_pares.csv.gz"):
    d = pd.read_csv(f, sep=";", dtype={"cnpj": str}); d["uf"] = os.path.basename(f)[:2].upper(); pares.append(d)
if os.path.exists("site_dados/es_pix_obras.csv.gz"):
    e = pd.read_csv("site_dados/es_pix_obras.csv.gz", sep=";", dtype={"cnpj": str})
    e = e.groupby(["mun", "cnpj", "NomeCredorFornecedor"]).pago.first().reset_index().rename(columns={"NomeCredorFornecedor": "empresa"}); e["uf"] = "ES"; pares.append(e)
pares = pd.concat(pares); pares["cnpj"] = pares.cnpj.map(dig).str.zfill(14)
# P1 — empresa com punição (CEIS/CNEP) recebendo dinheiro de emenda
pu = pd.read_csv("site_dados/punicoes.csv.gz", sep=";", dtype=str)
pu["id"] = pu.id.map(dig); pu["fim_d"] = pd.to_datetime(pu.fim, dayfirst=True, errors="coerce"); pu["ini_d"] = pd.to_datetime(pu.inicio, dayfirst=True, errors="coerce")
puv = pu[(pu.fim_d.isna() | (pu.fim_d >= "2023-01-01")) & (pu.ini_d <= "2025-12-31") & pu.categoria.str.contains(r"Inidoneidade|Impedimento|Suspens|Proibi", case=False, na=False)]
puv = puv.sort_values("ini_d").drop_duplicates("id")
pa = pares.dropna(subset=["ano"]) if "ano" in pares.columns else pares.assign(ano=None)
p1 = pa.merge(puv[["id", "cadastro", "categoria", "inicio", "fim", "orgao", "ini_d", "fim_d"]], left_on="cnpj", right_on="id")
p1["ano"] = pd.to_numeric(p1.ano, errors="coerce")
# a punição estava em vigor em algum momento do ano do pagamento
p1 = p1[(p1.ini_d <= pd.to_datetime(p1.ano.astype("Int64").astype(str) + "-12-31", errors="coerce")) & (p1.fim_d.isna() | (p1.fim_d >= pd.to_datetime(p1.ano.astype("Int64").astype(str) + "-01-01", errors="coerce")))]
p1 = p1.groupby(["uf", "mun", "cnpj", "empresa", "cadastro", "categoria", "inicio", "fim"], dropna=False).agg(pago=("pago", "sum"), anos=("ano", lambda s: ", ".join(str(int(a)) for a in sorted(set(s))))).reset_index()
p1 = p1.assign(pergunta=lambda x: "A empresa " + x.empresa.astype(str) + " recebeu R$ " + x.pago.map(lambda v: f"{v:,.2f}") + " de dinheiro de emenda da prefeitura de " + x.mun.astype(str) + "/" + x.uf + " em " + x.anos + ", ano(s) em que constava no cadastro de punidos (" + x.cadastro + ": " + x.categoria.astype(str) + ", desde " + x.inicio.astype(str) + "). O pagamento foi antes ou depois da data da punição? A punição alcançava contratos com prefeituras?")
p1.to_csv("site_dados/pontos/p1_empresa_punida.csv.gz", sep=";", index=False)
out.append(f"## P1 — empresa com punição recebendo dinheiro de emenda: {len(p1):,} casos · R$ {p1.pago.sum():,.2f}\n")
out += ["- " + q for q in p1.sort_values("pago", ascending=False).pergunta.head(8)]
# P2 — pagamento com emenda sem contrato publicado no PNCP
ob = pd.read_csv("site_dados/pix_obras_estados.csv.gz", sep=";", dtype={"cnpj": str}) if os.path.exists("site_dados/pix_obras_estados.csv.gz") else pd.DataFrame(columns=["uf", "mun", "cnpj"])
ob["cnpj"] = ob.cnpj.map(dig).str.zfill(14)
tem = set(zip(ob.uf, ob.mun, ob.cnpj))
if os.path.exists("site_dados/es_pix_obras.csv.gz"):
    eo = pd.read_csv("site_dados/es_pix_obras.csv.gz", sep=";", dtype={"cnpj": str}).dropna(subset=["controle"]); tem |= {("ES", m, dig(c).zfill(14)) for m, c in zip(eo.mun, eo.cnpj)}
sem = pd.Series([(u, m, c) not in tem for u, m, c in zip(pares.uf, pares.mun, pares.cnpj)], index=pares.index)
p2 = pares[sem & (pares.pago >= 500_000)].copy()
ENT = r"SANTA CASA|IRMANDADE|INSTITUTO|ASSOCIA|FUNDA|CONSORCIO|CONS\.|HOSPITAL|SOCIEDADE|BENEFICEN|MISERIC|APAE|COOPERAT"
p2["tipo"] = p2.empresa.astype(str).str.upper().str.contains(ENT).map({True: "entidade/consórcio (pode ser convênio ou contrato de gestão)", False: "empresa"})
p2 = p2[p2.tipo == "empresa"]
p2["pergunta"] = "A prefeitura de " + p2.mun.astype(str) + "/" + p2.uf + " pagou R$ " + p2.pago.map(lambda v: f"{v:,.2f}") + " de dinheiro de emenda à empresa " + p2.empresa.astype(str) + ", mas não há contrato dela com essa empresa no Portal Nacional de Contratações Públicas (PNCP). Onde está o contrato?"
p2.sort_values("pago", ascending=False).to_csv("site_dados/pontos/p2_pago_sem_contrato_pncp.csv.gz", sep=";", index=False)
out.append(f"\n## P2 — pagamento com emenda (≥ R$ 500 mil) sem contrato no PNCP: {len(p2):,} casos · R$ {p2.pago.sum():,.2f}\n")
out += ["- " + q for q in p2.sort_values("pago", ascending=False).pergunta.head(8)]
# P3 — emenda PIX com prazo de execução vencido e nada declarado como executado (Transferegov)
if os.path.exists("dl/dados-pix/emendas_pix_brasil.csv.gz"):
    em = pd.read_csv("dl/dados-pix/emendas_pix_brasil.csv.gz", sep=";", dtype=str)
    pt = pd.read_csv("dl/dados-pix/planos_trabalho.csv.gz", sep=";", dtype=str)
    pt["fim"] = pd.to_datetime(pt.data_fim_execucao_plano_trabalho, errors="coerce")
    em = em.merge(pt.groupby("id_plano_acao").fim.max().reset_index(), on="id_plano_acao", how="left")
    em["valor"] = pd.to_numeric(em.valor, errors="coerce"); em["executado"] = pd.to_numeric(em.executado, errors="coerce")
    em["pago_uniao"] = pd.to_numeric(em.get("pago_uniao"), errors="coerce").fillna(0)
    out.append(f"Emendas PIX com dinheiro efetivamente mandado pela União: {(em.pago_uniao > 0).sum():,} · R$ {em.pago_uniao.sum():,.2f}")
    antigos = set()
    if os.path.exists("dl/dados-pix/relatorios_gestao_antigos.csv.gz"):
        ra = pd.read_csv("dl/dados-pix/relatorios_gestao_antigos.csv.gz", sep=";", dtype=str)
        antigos = set(ra[ra.situacao_relatorio_gestao.astype(str).str.upper().str.contains("DISPONIBILIZADO|APROVADO|ENVIADO|CONCLU")].id_plano_acao)
        out.append(f"(Relatórios no sistema antigo, sem valor, mas preenchidos: {len(antigos):,} planos — ficam fora da pergunta 3)")
    p3 = em[(em.fim < HOJE - pd.Timedelta(days=60)) & (em.executado.fillna(0) == 0) & (em.pago_uniao >= 100_000) & ~em.id_plano_acao.isin(antigos)].copy()
    p3["pergunta"] = "A emenda PIX " + p3.numero_emenda_parlamentar_plano_acao.astype(str) + " (" + p3.nome_parlamentar_emenda_plano_acao.astype(str) + ") mandou R$ " + p3.valor.map(lambda v: f"{v:,.2f}") + " para " + p3.nome_beneficiario_plano_acao.astype(str) + "/" + p3.uf_beneficiario_plano_acao.astype(str) + " para: " + p3.objeto.astype(str).str.slice(0, 120) + ". O prazo terminou em " + p3.fim.dt.strftime("%d/%m/%Y") + " e o beneficiário não declarou nada executado no Transferegov. O que foi feito com o dinheiro?"
    p3.sort_values("pago_uniao", ascending=False).to_csv("site_dados/pontos/p3_prazo_vencido_nada_executado.csv.gz", sep=";", index=False)
    out.append(f"\n## P3 — emenda PIX paga pela União, com prazo vencido e R$ 0 declarado executado: {len(p3):,} casos · R$ {p3.pago_uniao.sum():,.2f}\n")
    out.append(p3.groupby("uf_beneficiario_plano_acao").pago_uniao.agg(["count", "sum"]).sort_values("sum", ascending=False).head(10).to_markdown(floatfmt=",.2f"))
    out += ["- " + q for q in p3.sort_values("pago_uniao", ascending=False).pergunta.head(8)]
# P4 — prefeitura recebeu emenda PIX e não registrou nenhum pagamento com a fonte de emenda no ano seguinte
p4l = []
for f in glob.glob("site_dados/*_pix_recebido_x_pago.csv.gz"):
    d = pd.read_csv(f, sep=";"); d["uf"] = os.path.basename(f)[:2].upper()
    t = d[d.ano <= 2025].groupby("mun")[["recebido", "pago"]].sum().reset_index(); t["uf"] = d.uf.iloc[0]
    t = t[~((t.uf == "SP") & (t.mun == "SAO PAULO"))]
    p4l.append(t[(t.recebido >= 1_000_000) & (t.pago == 0)])
p4 = pd.concat(p4l)
p4["pergunta"] = "A prefeitura de " + p4.mun.astype(str) + "/" + p4.uf + " recebeu R$ " + p4.recebido.map(lambda v: f"{v:,.2f}") + " em emendas PIX entre 2023 e 2025 e não registrou no Tribunal de Contas nenhum pagamento com a fonte de emenda. O dinheiro foi gasto com outro código, está parado na conta, ou o que aconteceu?"
p4.sort_values("recebido", ascending=False).to_csv("site_dados/pontos/p4_recebeu_nao_pagou.csv.gz", sep=";", index=False)
out.append(f"\n## P4 — recebeu ≥ R$ 1 mi em emenda PIX (2023–2025) e não registrou pagamento com essa fonte: {len(p4):,} cidades · R$ {p4.recebido.sum():,.2f}\n")
out += ["- " + q for q in p4.sort_values("recebido", ascending=False).pergunta.head(8)]
open("relatorios/pontos_atencao.md", "w").write("\n".join(out) + "\n"); print("\n".join(out)[:6000])
