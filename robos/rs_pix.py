"""RS (maquina no Brasil): pagamentos das prefeituras gauchas com dinheiro de emenda (TCE-RS, empenhos por ano).
Guarda o zip em ~/rs_cache para nao baixar de novo. Separa fontes cujo nome fala em emenda / transferencia especial.
So guarda empresas (CNPJ); pessoa fisica fica fora."""
import io, os, re, zipfile, requests
import pandas as pd
UA = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia publica)"}
C = os.path.expanduser("~/rs_cache"); os.makedirs(C, exist_ok=True)
ANOS = (os.environ.get("ANOS") or "2026 2025 2024 2023").split()
USAR = ["ano_operacao", "cd_orgao", "nome_orgao", "tipo_operacao", "cd_fonte_recurso", "cd_recurso", "nm_recurso",
        "tp_pessoa", "cnpj_cpf", "nm_credor", "historico", "vl_pagamento", "ano_contrato", "nr_contrato"]
EMENDA = re.compile(r"EMENDA|TRANSF\w*\s+ESPECIA|ESPECIAL\s+DA\s+UNI|\b706\b|\b1706\b", re.I)
out = ["# Rio Grande do Sul — pagamentos das prefeituras com dinheiro de emenda (TCE-RS)\n"]
pares, fontes = [], []
for ano in ANOS:
    p = f"{C}/rs-{ano}.zip"
    try:
        old = f"dados/rs-{ano}.zip"
        if not os.path.exists(p) and os.path.exists(old): os.replace(old, p)
        if not os.path.exists(p) or os.path.getsize(p) < 1e6:
            with requests.get(f"https://dados.tce.rs.gov.br/dados/municipal/empenhos/{ano}.csv.zip", headers=UA, timeout=3600, stream=True) as r:
                r.raise_for_status()
                with open(p + ".part", "wb") as f:
                    for b in r.iter_content(1 << 22): f.write(b)
            os.replace(p + ".part", p)
        z = zipfile.ZipFile(p); info = next(i for i in z.infolist() if i.filename.lower().endswith(".csv"))
        rec, chave = [], ["cd_orgao", "ano_empenho", "nr_empenho"]
        cols = USAR + ["ano_empenho", "nr_empenho"]
        def ler():
            return pd.read_csv(z.open(info), sep=",", dtype=str, usecols=cols, chunksize=1_000_000, on_bad_lines="skip", encoding_errors="replace")
        # 1a passada: empenhos (linhas E) da fonte 706 — so elas trazem fonte, credor e CNPJ
        emp = []
        for ch in ler():
            ch = ch[(ch.tipo_operacao == "E")]
            fontes.append(ch.groupby(["cd_fonte_recurso"]).size().reset_index(name="v").assign(ano=ano))
            emp.append(ch[ch.cd_fonte_recurso.fillna("").str.strip().isin(["706", "1706", "2706"])])
        emp = pd.concat(emp).drop_duplicates(chave)
        alvo = set(map(tuple, emp[chave].values))
        # 2a passada: pagamentos (linhas P) desses empenhos
        pag = []
        for ch in ler():
            ch = ch[ch.tipo_operacao == "P"]
            k = list(map(tuple, ch[chave].values))
            ch = ch[[x in alvo for x in k]]
            t = ch.vl_pagamento.astype(str).str.strip()
            t = t.where(~t.str.contains(","), t.str.replace(".", "", regex=False).str.replace(",", ".", regex=False))
            ch = ch.assign(v=pd.to_numeric(t, errors="coerce").fillna(0))
            pag.append(ch.groupby(chave + ["ano_operacao"], dropna=False).v.sum().reset_index())
        pag = pd.concat(pag)
        rec = [pag.merge(emp.drop(columns=["vl_pagamento", "ano_operacao", "tipo_operacao"]), on=chave, how="left")]
        e = pd.concat(rec)
        e["doc"] = e.cnpj_cpf.fillna("").str.replace(r"\D", "", regex=True)
        pj = e[(e.doc.str.len() == 14) | (e.tp_pessoa == "PJ")]
        g = pj.groupby(["ano_operacao", "nome_orgao", "doc", "nm_credor", "nm_recurso"], dropna=False).v.sum().reset_index()
        pares.append(g)
        out.append(f"\n## {ano}: zip {os.path.getsize(p)/1e6:,.0f} MB · pago com emenda R$ {e.v.sum():,.2f} (a empresas R$ {pj.v.sum():,.2f}) · órgãos {e.nome_orgao.nunique()}")
    except Exception as ex:
        out.append(f"\n## {ano}: erro {type(ex).__name__}: {str(ex)[:300]}")
    print(out[-1], flush=True)
if fontes:
    f = pd.concat(fontes)
    out.append("\n## Fontes STN mais usadas nos empenhos (n. de empenhos)\n\n" + f.groupby("cd_fonte_recurso").v.sum().sort_values(ascending=False).head(15).reset_index().to_markdown(index=False, floatfmt=",.2f"))
if pares:
    g = pd.concat(pares)
    g.to_csv("site_dados/rs_emendas_pares.csv.gz", sep=";", index=False, compression="gzip")
    out.append("\n## Maiores recebedores\n\n" + g.groupby(["nm_credor"]).v.sum().sort_values(ascending=False).head(12).reset_index().to_markdown(index=False, floatfmt=",.2f"))
open("relatorios/rs_pix.md", "w").write("\n".join(out) + "\n")
print("\n".join(out)[-6000:])
