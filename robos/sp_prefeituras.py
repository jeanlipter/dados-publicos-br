"""SP (estado por estado): gastos de todas as 644 prefeituras e câmaras paulistas (TCE-SP), ligados aos convênios federais.
Fonte: https://transparencia.tce.sp.gov.br/conjunto-de-dados (um arquivo por ano, todas as cidades menos a capital).
Para cada ano: resume quem a prefeitura pagou (por cidade x credor x fonte de recurso), sem nome de pessoa física.
Ligação: convênio federal da cidade -> contrato com empresa (Transferegov) -> pagamentos da prefeitura a essa empresa (TCE-SP).
Saídas: site_dados/sp/pagamentos_AAAA.csv.gz (vai para a área de arquivos grandes) e relatorios/sp.md"""
import os, re, sys, zipfile, requests
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
UA = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"}
ANOS = (os.environ.get("ANOS") or "2025 2024 2023").split()
os.makedirs("dados", exist_ok=True); os.makedirs("site_dados/sp", exist_ok=True); os.makedirs("relatorios", exist_ok=True)
out = ["# São Paulo — do dinheiro que chega à prefeitura até quem recebeu\n",
       "Fonte: TCE-SP, despesas de todas as prefeituras e câmaras paulistas (exceto a capital, que tem portal próprio).\n"]

def num(s):
    return pd.to_numeric(s.astype(str).str.strip().str.replace(".", "", regex=False).str.replace(",", ".", regex=False), errors="coerce").fillna(0)

resumos = []
for ano in ANOS:
    p = f"dados/despesas-{ano}.zip"
    if not os.path.exists(p):
        try:
            with requests.get(f"https://transparencia.tce.sp.gov.br/sites/default/files/conjunto-dados/despesas-{ano}.zip", headers=UA, timeout=3600, stream=True) as r:
                r.raise_for_status()
                with open(p, "wb") as f:
                    for b in r.iter_content(1 << 22): f.write(b)
        except Exception as e:
            out.append(f"\n## {ano}: não baixou ({e})"); continue
    z = zipfile.ZipFile(p)
    info = next(i for i in z.infolist() if i.filename.lower().endswith(".csv"))
    tot, partes, n = {}, [], 0
    cols = ["ds_municipio", "codigo_municipio_ibge", "ds_orgao", "tp_despesa", "tp_identificador_despesa", "nr_identificador_despesa",
            "ds_despesa", "vl_despesa", "ds_fonte_recurso", "ds_funcao_governo", "ds_modalidade_lic", "dt_emissao_despesa"]
    for ch in pd.read_csv(z.open(info), sep=";", dtype=str, encoding="latin-1", chunksize=1_000_000, usecols=cols, on_bad_lines="skip"):
        n += len(ch)
        ch["v"] = num(ch.vl_despesa)
        for k, x in ch.groupby("tp_despesa").v.sum().items(): tot[k] = tot.get(k, 0) + x
        pg = ch[ch.tp_despesa == "Valor Pago"].copy()
        pf = pg.tp_identificador_despesa.astype(str).str.contains("FÍSICA|FISICA", case=False)
        pg.loc[pf, "nr_identificador_despesa"] = "CPF oculto"; pg.loc[pf, "ds_despesa"] = "Pessoa física"
        pg["federal"] = pg.ds_fonte_recurso.astype(str).str.contains("FEDERA", case=False)
        pg["estadual"] = pg.ds_fonte_recurso.astype(str).str.contains("ESTADU", case=False)
        K = ["codigo_municipio_ibge", "ds_municipio", "ds_orgao", "nr_identificador_despesa", "ds_despesa", "ds_fonte_recurso", "ds_funcao_governo"]
        pg[K] = pg[K].fillna("(não informado)")
        partes.append(pg.groupby(["codigo_municipio_ibge", "ds_municipio", "ds_orgao", "nr_identificador_despesa", "ds_despesa", "ds_fonte_recurso", "ds_funcao_governo"],
                                 dropna=False).v.sum())
    g = pd.concat(partes).groupby(level=list(range(7))).sum().reset_index()
    g.columns = ["ibge", "municipio", "orgao", "credor_id", "credor", "fonte", "funcao", "pago"]
    g.to_csv(f"site_dados/sp/pagamentos_{ano}.csv.gz", index=False, sep=";", compression="gzip")
    dif = abs(g.pago.sum() - tot.get("Valor Pago", 0))
    out.append(f"\n## {ano}\n\nLançamentos: {n:,} · cidades: {g.ibge.nunique():,} · credores diferentes: {g.credor_id.nunique():,}")
    out.append("Totais: " + " · ".join(f"{k} R$ {v:,.2f}" for k, v in sorted(tot.items(), key=lambda x: -x[1])))
    out.append(f"Conferência — soma do resumo de pagamentos = total pago do arquivo: diferença R$ {dif:,.2f}")
    fo = g.groupby("fonte").pago.sum().sort_values(ascending=False)
    out.append("\nPago por fonte do dinheiro (é aqui que aparece o dinheiro federal e estadual gasto pela prefeitura):\n\n" + fo.head(12).to_frame("R$").to_markdown(floatfmt=",.2f"))
    resumos.append((ano, g))

# ---------- ligação com os convênios federais em SP ----------
cvf = "site_dados/convenios.csv.gz"; ctf = "site_dados/convenios_contratos.csv.gz"
if resumos and os.path.exists(cvf) and os.path.exists(ctf):
    cv = pd.read_csv(cvf, sep=";", dtype=str)
    cv = cv[(cv.UF_PROPONENTE == "SP") & cv.NATUREZA_JURIDICA.astype(str).str.contains("Municipal", case=False)]
    ct = pd.read_csv(ctf, sep=";", dtype=str)
    ct = ct[ct.NR_CONVENIO.isin(cv.NR_CONVENIO)]
    ct["fornecedor"] = ct.ID_FORNECEDOR_CONTRATO.astype(str).str.replace(r"\D", "", regex=True).str.zfill(14)
    ct = ct.merge(cv[["NR_CONVENIO", "COD_MUNIC_IBGE", "ANO", "OBJETO_PROPOSTA", "VL_GLOBAL_CONV", "VL_DESEMBOLSADO_CONV", "pago_fornecedores"]], on="NR_CONVENIO")
    allp = pd.concat([g.assign(ano=a) for a, g in resumos])
    allp["credor14"] = allp.credor_id.astype(str).str.replace(r"\D", "", regex=True).str.zfill(14)
    pago_cid_forn = allp.groupby(["ibge", "credor14"]).pago.sum()
    ct["pago_pela_prefeitura_tce"] = [pago_cid_forn.get((i, f), 0) for i, f in zip(ct.COD_MUNIC_IBGE, ct.fornecedor)]
    ok = ct[ct.pago_pela_prefeitura_tce > 0]
    out.append(f"\n## Convênios federais em cidades de SP x pagamentos registrados no TCE-SP ({', '.join(a for a, _ in resumos)})\n")
    out.append(f"Contratos de convênio em prefeituras de SP: {len(ct):,} · com pagamento da mesma prefeitura à mesma empresa no TCE-SP: {len(ok):,} "
               f"({ok.NR_CONVENIO.nunique():,} convênios)")
    out.append("Obs.: o TCE-SP mostra o que a prefeitura pagou à empresa no ano, por qualquer motivo; a ligação com o convênio é pela cidade + empresa. "
               "Serve para confirmar que o pagamento existiu e para achar diferenças, não para provar que cada real veio do convênio.")
    mac = ct[ct.COD_MUNIC_IBGE == "3528205"][["NR_CONVENIO", "ANO", "OBJETO_PROPOSTA", "NOME_FORNECEDOR_CONTRATO", "v", "VL_DESEMBOLSADO_CONV", "pago_fornecedores", "pago_pela_prefeitura_tce"]]
    mac = mac.assign(OBJETO_PROPOSTA=mac.OBJETO_PROPOSTA.astype(str).str[:50])
    out.append("\nConferência com Macedônia:\n\n" + mac.sort_values("ANO", ascending=False).head(20).to_markdown(index=False, floatfmt=",.2f"))
    ct.to_csv("site_dados/sp_convenios_x_tce.csv.gz", index=False, sep=";", compression="gzip")
open("relatorios/sp.md", "w").write("\n".join(out) + "\n")
print("\n".join(out)[:10000])
