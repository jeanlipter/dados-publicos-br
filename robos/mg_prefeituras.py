"""MG: pagamentos das 853 prefeituras (SICOM/TCE-MG, pacote de Empenhos que o Jean baixa no site e sobe no Drive).
Liga empenho -> fonte do dinheiro -> credor (CNPJ). Guarda:
  site_dados/mg_pix_pares.csv.gz   (ano, mun, cnpj, empresa, pago) so com fonte de emenda PIX (Transferencia Especial)
  site_dados/mg_fontes_resumo.csv.gz (ano, fonte, pago, cidades) para conferir os codigos de fonte
  relatorios/mg_prefeituras.md
Nunca guarda CPF: credor com 11 digitos vira 'Pessoa fisica' e fica fora dos pares."""
import os, io, re, glob, zipfile, subprocess, sys, unicodedata, requests
import pandas as pd
PASTA = "https://drive.google.com/drive/folders/1MPr-GzhEA0iERXq0TEgTq53DrG_6ZP10"
D = os.path.expanduser("~/mg_sicom"); os.makedirs(D, exist_ok=True)
for velho in glob.glob(f"{D}/**/*empenho*.zip", recursive=True):
    if os.path.getsize(velho) < 300e6: os.remove(velho)  # download incompleto de rodada anterior
subprocess.run([sys.executable, "-m", "gdown", "--folder", PASTA, "-O", D], check=False)
def norm(s): return re.sub(r"\s+", " ", unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().upper().replace("-", " ").replace("'", " ")).strip()
try:
    ib = requests.get("https://servicodados.ibge.gov.br/api/v1/localidades/estados/31/municipios", timeout=60).json()
    NOMES = {str(m["id"]): norm(m["nome"]) for m in ib}
except Exception:
    NOMES = {}
def ler(Z, nome):
    for enc in ("utf-8-sig", "latin-1"):
        try:
            b = Z.read(nome)
            try:
                return pd.read_csv(io.BytesIO(b), sep=";", dtype=str, encoding=enc, on_bad_lines="skip")
            except pd.errors.ParserError:
                d = pd.read_csv(io.BytesIO(b), sep=";", dtype=str, encoding=enc, on_bad_lines="skip", quoting=3)
                d.columns = [c.strip('"') for c in d.columns]
                return d.apply(lambda col: col.str.strip('"'))
        except UnicodeDecodeError:
            continue
    return pd.DataFrame()
def num(s): return pd.to_numeric(s.astype(str).str.replace(",", ".", regex=False), errors="coerce").fillna(0)
EMENDA = r"TRANSF\w* ESPECIA|EMENDA|^ ?706|\b1706\b|\b2706\b"
pares, fontes, out = [], [], ["# Minas Gerais — pagamentos das prefeituras (SICOM / TCE-MG)\n"]
POR_ANO = {}
for pacote in glob.glob(f"{D}/**/*empenho*.zip", recursive=True):  # um arquivo por ano (o maior), ignora copias
    a = int(re.search(r"(20\d\d)", os.path.basename(pacote)).group(1))
    if a not in POR_ANO or os.path.getsize(pacote) > os.path.getsize(POR_ANO[a]): POR_ANO[a] = pacote
for ano, pacote in sorted(POR_ANO.items()):
    if ano < 2023: continue
    try:
        Z = zipfile.ZipFile(pacote); n_cid = 0
    except zipfile.BadZipFile:
        out.append(f"\n{ano}: ARQUIVO INCOMPLETO no Drive ({os.path.getsize(pacote)/1e6:.0f} MB) — subir de novo"); continue
    for interno in Z.namelist():
        if not interno.endswith(".zip"): continue
        try:
            Z2 = zipfile.ZipFile(io.BytesIO(Z.read(interno)))
            nomes = {n.split(".")[-2]: n for n in Z2.namelist()}
            e = ler(Z2, nomes["empenho"]); f = ler(Z2, nomes["empenhoFonte"]); c = ler(Z2, nomes["credorEmpenho"])
        except Exception as ex:
            print("falhou", interno, ex); continue
        if f.empty: continue
        cod = re.search(r"\.(\d{7})\.", interno).group(1)
        f["pago"] = num(f["vlr_pagamento"]) - num(f["vlr_anu_pagamento"])
        f["fonte"] = f["dsc_fonte_recurso"].astype(str).str.strip()
        fontes.append(f.groupby("fonte").pago.sum().reset_index().assign(ano=ano, cod=cod))
        fe = f[f.fonte.map(norm).str.contains(EMENDA, regex=True, na=False)]
        if not fe.empty and not c.empty:
            c = c.drop_duplicates("seq_empenho")[["seq_empenho", "num_doc_credor", "nom_credor"]]
            m = fe.merge(c, on="seq_empenho", how="left")
            doc = m["num_doc_credor"].astype(str).str.replace(r"\D", "", regex=True)
            m = m[doc.str.len() > 11].assign(cnpj=doc[doc.str.len() > 11].str.zfill(14))
            m["empresa"] = m["nom_credor"].astype(str).str.replace(r"\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b", "", regex=True).str.strip()
            fn = m["fonte"].map(norm)
            m["origem"] = "outra"
            m.loc[fn.str.contains(r"\b706\b|TRANSF\w* ESPECIA\w* DA UNIAO"), "origem"] = "emenda_federal"
            m.loc[fn.str.contains(r"710\.000|TRANSF\w* ESPECIA\w* DOS ESTADOS$"), "origem"] = "emenda_estadual"
            m.loc[fn.str.contains(r"BRUMADINHO|ACORDO JUDICIAL"), "origem"] = "acordo_brumadinho"
            pares.append(m.groupby(["origem", "cnpj", "empresa"]).pago.sum().reset_index().assign(ano=ano, mun=NOMES.get(cod, cod)))
        n_cid += 1
    out.append(f"\n{ano}: {n_cid} prefeituras lidas")
fo = pd.concat(fontes) if fontes else pd.DataFrame(columns=["fonte", "pago", "ano", "cod"])
res = fo.groupby(["ano", "fonte"]).agg(pago=("pago", "sum"), cidades=("cod", "nunique")).reset_index().sort_values("pago", ascending=False)
res.to_csv("site_dados/mg_fontes_resumo.csv.gz", index=False, sep=";", compression="gzip")
out.append("\n## Fontes com 'emenda' / 'transferência especial' no nome\n\n" + res[res.fonte.map(norm).str.contains(EMENDA, regex=True)].head(25).to_markdown(index=False, floatfmt=",.2f"))
out.append("\n## Maiores fontes (para conferir os códigos)\n\n" + res.head(25).to_markdown(index=False, floatfmt=",.2f"))
if pares:
    todos = pd.concat(pares); todos = todos[todos.pago > 0]
    todos.to_csv("site_dados/mg_transf_especiais_pares.csv.gz", index=False, sep=";", compression="gzip")
    out.append("\n## Por origem do dinheiro (pago a empresas)\n\n" + todos.groupby(["ano", "origem"]).agg(pago=("pago", "sum"), cidades=("mun", "nunique"), empresas=("cnpj", "nunique")).to_markdown(floatfmt=",.2f"))
    p = todos[todos.origem == "emenda_federal"][["ano", "mun", "cnpj", "empresa", "pago"]]
    p.to_csv("site_dados/mg_pix_pares.csv.gz", index=False, sep=";", compression="gzip")
    out.append(f"\n## Emenda PIX federal paga pelas prefeituras a empresas\n\nTotal: R$ {p.pago.sum():,.2f} · cidades: {p.mun.nunique()} · empresas: {p.cnpj.nunique()}")
    out.append("\n" + p.groupby(["cnpj", "empresa"]).agg(pago=("pago", "sum"), cidades=("mun", "nunique")).sort_values("pago", ascending=False).head(12).to_markdown(floatfmt=",.2f"))
open("relatorios/mg_prefeituras.md", "w").write("\n".join(out) + "\n")
print("\n".join(out)[:8000])
