"""Parte 1.9: empresas e entidades que receberam dinheiro e se têm punição do governo.
Fontes (Portal da Transparência): CEIS (empresas inidôneas e suspensas), CNEP (empresas punidas pela Lei Anticorrupção),
CEPIM (entidades sem fins lucrativos impedidas), Acordos de Leniência.
Cruza com: fornecedores dos convênios, contratos dos convênios e favorecidos das emendas.
Regra de linguagem: "tem punição registrada", nunca "é corrupta"; mostra período, órgão que puniu e o motivo do cadastro."""
import io, os, re, sys, zipfile, datetime, requests
import pandas as pd
UA = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"}
os.makedirs("relatorios", exist_ok=True); os.makedirs("site_dados", exist_ok=True)
out = ["# Parte 1.9 — empresas com punição registrada\n"]

def baixar_lista(nome):
    hoje = datetime.date.today()
    for k in range(0, 15):
        d = (hoje - datetime.timedelta(days=k)).strftime("%Y%m%d")
        r = requests.get(f"https://portaldatransparencia.gov.br/download-de-dados/{nome}/{d}", headers=UA, timeout=300)
        if r.ok and r.content[:2] == b"PK":
            z = zipfile.ZipFile(io.BytesIO(r.content))
            f = next(i for i in z.infolist() if i.filename.lower().endswith(".csv"))
            df = pd.read_csv(z.open(f), sep=";", dtype=str, encoding="latin-1")
            out.append(f"- {nome}: arquivo de {d}, {len(df):,} registros · colunas: {', '.join(df.columns)}")
            return df
    out.append(f"- {nome}: não consegui baixar nos últimos 15 dias")
    return pd.DataFrame()

def col(df, *p):
    for x in p:
        c = next((c for c in df.columns if re.search(x, c, re.I)), None)
        if c: return c

def so_num(s): return s.astype(str).str.replace(r"\D", "", regex=True)

lst = []
for nome in ["ceis", "cnep", "cepim", "acordos-leniencia"]:
    df = baixar_lista(nome)
    if df.empty: continue
    c_id = col(df, r"CPF OU CNPJ", r"CNPJ", r"CPF")
    c_nm = col(df, r"NOME (DO|DA) (SANCIONAD|ENTIDADE|EMPRESA)", r"RAZ.O SOCIAL", r"NOME")
    c_cat = col(df, r"CATEGORIA DA SAN", r"MOTIVO", r"SITUA")
    c_ini = col(df, r"DATA IN.CIO", r"IN.CIO")
    c_fim = col(df, r"DATA FINAL", r"DATA FIM", r"FIM")
    c_org = col(df, r"(ÓRGÃO|ORGAO) SANCIONADOR$", r"(ÓRGÃO|ORGAO) SANCIONADOR", r"(ÓRGÃO|ORGAO)")
    c_abr = col(df, r"ABRAG|ABRANG")
    t = pd.DataFrame({"cadastro": nome.upper(), "id": so_num(df[c_id]) if c_id else "", "nome": df[c_nm] if c_nm else "",
                      "categoria": df[c_cat] if c_cat else "", "inicio": df[c_ini] if c_ini else "", "fim": df[c_fim] if c_fim else "",
                      "orgao": df[c_org] if c_org else "", "abrangencia": df[c_abr] if c_abr else ""})
    lst.append(t)
pun = pd.concat(lst) if lst else pd.DataFrame(columns=["cadastro", "id"])
pun = pun[pun.id.str.len() == 14]  # só empresas e entidades (CNPJ); pessoas físicas ficam fora do site
pun["raiz"] = pun.id.str[:8]
out.append(f"\nPunições com CNPJ: {len(pun):,} · empresas/entidades diferentes: {pun.raiz.nunique():,}\n")
out.append(pun.groupby("cadastro").raiz.nunique().to_frame("empresas").to_markdown())

def data(s):
    return pd.to_datetime(s, format="%d/%m/%Y", errors="coerce")
pun["ini"], pun["fim_d"] = data(pun.inicio), data(pun.fim)
pun.drop(columns=["ini", "fim_d"]).to_csv("site_dados/punicoes.csv.gz", index=False, sep=";", compression="gzip")

achados = []
# 1) fornecedores pagos com dinheiro de convênio
f = "site_dados/convenios_fornecedores.csv.gz"
if os.path.exists(f):
    fo = pd.read_csv(f, sep=";", dtype={"NR_CONVENIO": str, "IDENTIF_FORNECEDOR": str})
    fo["raiz"] = so_num(fo.IDENTIF_FORNECEDOR).str.zfill(14).str[:8]
    j = fo.merge(pun.drop_duplicates(["raiz", "cadastro", "inicio"]), on="raiz")
    out.append(f"\n## Fornecedores de convênios com punição registrada (em qualquer época)\n\nEmpresas: {j.raiz.nunique():,} · convênios: {j.NR_CONVENIO.nunique():,} · valor recebido nesses convênios: R$ {fo[fo.raiz.isin(j.raiz)].v.sum():,.2f}")
    j["ano_ini"] = j.ini.dt.year; j["ano_fim"] = j.fim_d.dt.year.fillna(9999)
    dur = j[(pd.to_numeric(j.ultimo, errors="coerce") >= j.ano_ini) & (pd.to_numeric(j.ultimo, errors="coerce") <= j.ano_fim)]
    out.append(f"Recebeu pagamento no mesmo ano em que a punição estava valendo (ponto de atenção, precisa conferir a data exata): {dur.raiz.nunique():,} empresas · {dur.NR_CONVENIO.nunique():,} convênios")
    achados.append(j.assign(origem="fornecedor de convênio")[["origem", "cadastro", "IDENTIF_FORNECEDOR", "NOME_FORNECEDOR", "NR_CONVENIO", "v", "ultimo", "categoria", "inicio", "fim", "orgao"]])
# 2) contratos assinados durante a punição (data exata)
f = "site_dados/convenios_contratos.csv.gz"
if os.path.exists(f):
    ct = pd.read_csv(f, sep=";", dtype=str)
    ct["raiz"] = so_num(ct.ID_FORNECEDOR_CONTRATO).str.zfill(14).str[:8]
    ct["ass"] = data(ct.DATA_ASSINATURA_CONTRATO)
    # só punições que proíbem contratar (multa e acordo de leniência cumprido não proíbem)
    imped = pun[pun.categoria.astype(str).str.contains("Impedimento|proibi|Suspens|Inidoneidade", case=False, regex=True)]
    j = ct.merge(imped, on="raiz")
    durante = j[(j.ass >= j.ini) & ((j.ass <= j.fim_d) | j.fim_d.isna())]
    out.append(f"\n## Contratos assinados enquanto a empresa estava punida (data exata)\n\nContratos: {durante.ID_CONTRATO.nunique():,} · empresas: {durante.raiz.nunique():,} · valor: R$ {pd.to_numeric(durante.drop_duplicates('ID_CONTRATO').v, errors='coerce').sum():,.2f}")
    out.append("\nPor alcance da punição:\n\n" + durante.drop_duplicates("ID_CONTRATO").groupby("abrangencia").ID_CONTRATO.count().to_frame("contratos").to_markdown())
    out.append("\nPor tipo de punição:\n\n" + durante.drop_duplicates("ID_CONTRATO").groupby(["cadastro", "categoria"]).ID_CONTRATO.count().sort_values(ascending=False).head(15).to_frame("contratos").to_markdown())
    out.append("\nObs.: algumas punições valem só para o órgão que puniu ou só para um estado. O site precisa mostrar o alcance de cada punição antes de qualquer alerta.")
    durante.drop_duplicates(["ID_CONTRATO", "cadastro", "inicio"])[["ID_CONTRATO", "NR_CONVENIO", "ID_FORNECEDOR_CONTRATO", "NOME_FORNECEDOR_CONTRATO", "DATA_ASSINATURA_CONTRATO", "v",
        "cadastro", "categoria", "inicio", "fim", "orgao", "abrangencia"]].to_csv("site_dados/alerta_contrato_durante_punicao.csv.gz", index=False, sep=";", compression="gzip")
# 3) favorecidos de emendas
f = "site_dados/cidades_2025.csv.gz"
for ano in ["2025", "2026"]:
    f = f"site_dados/cidades_{ano}.csv.gz"
    if os.path.exists(f):
        cd = pd.read_csv(f, sep=";", dtype={"codigo_favorecido": str})
        cd["raiz"] = so_num(cd.codigo_favorecido).str.zfill(14).str[:8]
        j = cd.merge(pun.drop_duplicates(["raiz", "cadastro"]), on="raiz")
        out.append(f"\nFavorecidos de emenda pagos em {ano} que têm alguma punição registrada: {j.raiz.nunique():,} · valor R$ {cd[cd.raiz.isin(j.raiz)].valor.sum():,.2f}")
if achados:
    pd.concat(achados).to_csv("site_dados/alerta_fornecedor_com_punicao.csv.gz", index=False, sep=";", compression="gzip")
open("relatorios/empresas.md", "w").write("\n".join(out) + "\n")
print("\n".join(out)[:12000])
