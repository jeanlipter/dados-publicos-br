"""Para cada estado com gastos das prefeituras já baixados, procura o dinheiro de emenda PIX (fonte 706 / transferência especial)
nos pagamentos e compara, cidade por cidade, com o que a cidade recebeu (Portal da Transparência)."""
import pandas as pd, glob, re, unicodedata, os
APELIDOS = {"SAO CAITANO": "SAO CAETANO", "LAGOA DO ITAENGA": "LAGOA DE ITAENGA", "EMBU-GUACU": "EMBU GUACU", "EMBU GUACU": "EMBU GUACU", "PALMARES PAULISTA": "PALMARES PAULISTA", "FLORINEA": "FLORINEA"}
def _n(s): return re.sub(r"\s+", " ", unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().upper().replace("-", " ").replace("'", " ")).strip()
def norm(s):
    x = _n(s); return APELIDOS.get(x, x)
out = ["# Ligação emenda PIX → pagamento das prefeituras, por estado\n"]
rec = []
for ano in (2023, 2024, 2025, 2026):
    d = pd.read_csv(f"site_dados/cidades_{ano}.csv.gz", sep=None, engine="python")
    d = d[d.tipo_emenda.astype(str).str.contains("Especiais") & (d.categoria == "Prefeitura e órgãos da cidade")]
    g = d.groupby("cidade").valor.sum().reset_index(); g["ano"] = ano; rec.append(g)
rec = pd.concat(rec); rec["uf"] = rec.cidade.str[:2]; rec["mun"] = rec.cidade.str.split("|").str[1].map(norm)
PADRAO = re.compile(r"706|TRANSFER[EÊ]NCIA ESPECIAL|EMENDA", re.I)
for pasta in sorted(glob.glob("dl/*")):
    uf = pasta.split("-")[-1].upper()
    arqs = sorted(glob.glob(f"{pasta}/*.csv.gz"))
    out.append(f"\n## {uf} — {len(arqs)} arquivos")
    for f in arqs[:12]:
        try:
            d = pd.read_csv(f, sep=";", dtype=str, nrows=200000)
        except Exception as e:
            out.append(f"- {os.path.basename(f)}: erro {e}"); continue
        fcols = [c for c in d.columns if re.search(r"fonte", c, re.I)]
        out.append(f"- {os.path.basename(f)} · colunas: {list(d.columns)} · fonte: {fcols}")
        for c in fcols:
            vals = d[c].dropna().astype(str)
            hit = vals[vals.str.contains(PADRAO)].value_counts().head(8)
            out.append(f"  - {c}: {d[c].nunique()} valores; exemplos {list(vals.value_counts().head(5).index)}; com emenda/706: {dict(hit)}")
        break
open("relatorios/ligacao_estados.md", "w").write("\n".join(out) + "\n"); print("\n".join(out))

# ---------- Ligação de verdade para os estados cuja fonte do recurso identifica emenda ----------
REGRAS = {
    "SP": dict(arq="dl/dados-sp/pagamentos_*.csv.gz", mun="municipio", cred="credor_id", nome="credor", fonte="fonte", pago="pago",
               padrao=r"EMENDAS PARLAMENTARES INDIVIDUAIS"),
    "PE": dict(arq="dl/dados-pe/pagamentos_*.csv.gz", mun="NOMEUNIDADEGESTORA", cred="CPF_CNPJ", nome="FORNECEDOR", fonte="FONTERECURSO", pago="VALORPAGO",
               padrao=r"Transfer[eê]ncia Especial da Uni[aã]o"),
    "PB": dict(arq="dl/dados-pb/pagamentos_*.csv.gz", mun="municipio", cred="cpf_cnpj", nome="nome_credor", fonte="codigo_fonte_recurso", pago="pago",
               padrao=r"^\s*706"),
    "PR": dict(arq="dl/dados-pr/pagamentos_*.csv.gz", mun="municipio", cred="credor_id", nome="credor", fonte="fonte", pago="pago",
               padrao=r"^\s*1016\b"),
    "AM": dict(arq="dl/dados-am/empenhos_*.csv.gz", mun="nomeUnidadeGestora", cred="cnpjCnpjCredor", nome="nomCredor", fonte="desFonteRecurso", pago="vlEmpenho",
               padrao=r"Transfer[eê]ncia Especial da Uni|\b706\b", nota="No Amazonas o Tribunal publica só o valor empenhado (reservado), não o pago."),
    "CE": dict(arq="dl/dados-ce/pagamentos_*.csv.gz", mun="municipio", cred="credor_id", nome="credor", fonte="codigo_fonte", pago="pago",
               padrao=r"^\s*706"),
}
PE_NOMES = {}
try:
    import requests as _rq, json as _js
    _m = _js.loads(_rq.get("https://sistemas.tce.pe.gov.br/DadosAbertos/Municipios!json", headers={"User-Agent": "Mozilla/5.0"}, timeout=300).content.decode("iso-8859-1"))["resposta"]["conteudo"]
    PE_NOMES = {str(x.get("CODIGO")).strip(): norm(x.get("MUNICIPIO") or x.get("NOME") or "") for x in _m if str(x.get("UNIDADEFEDERATIVA")).strip() == "PE"}
    print("PE nomes:", len(PE_NOMES), list(PE_NOMES.items())[:3])
except Exception as e:
    print("PE nomes falhou", e)
def cidade_de(s):
    s = norm(s)
    m = re.search(r"(?:PREFEITURA|FUNDO|SECRETARIA|CAMARA)[A-Z ]* (?:MUNICIPAL )?D[EOA]S? (.+)$", s)
    return m.group(1).strip() if m else s
for uf, r in REGRAS.items():
    pags = []
    for f in sorted(glob.glob(r["arq"])):
        ano = int(re.search(r"(\d{4})", f).group(1))
        if ano < 2023: continue
        d = pd.read_csv(f, sep=";", dtype=str)
        d = d[d[r["fonte"]].astype(str).str.contains(r["padrao"], case=False, regex=True, na=False)].copy()
        d["pago_v"] = pd.to_numeric(d[r["pago"]], errors="coerce").fillna(0)
        if uf == "AM":  # o TCE-AM também traz órgãos do Estado: só os municipais
            d = d[d[r["mun"]].astype(str).map(norm).str.contains(r"MUNICIP|PREFEITURA|CAMARA")].copy()
        d["ano"] = ano
        if uf == "PE" and "CODIGO_MUNICIPIO" in d.columns and PE_NOMES:
            d["mun"] = d["CODIGO_MUNICIPIO"].astype(str).str.strip().map(PE_NOMES).fillna(d[r["mun"]].map(cidade_de))
        else:
            d["mun"] = d[r["mun"]].map(cidade_de if uf in ("PE", "AM") else norm)
        pags.append(d)
    if not pags:
        out.append(f"\n## {uf}: sem arquivos"); continue
    p = pd.concat(pags)
    if uf == "AM":  # órgãos da Prefeitura de Manaus vêm com o nome da secretaria (ex.: SECRETARIA MUNICIPAL DE INFRAESTRUTURA - SEMINF)
        conhecidas = set(rec[rec.uf == uf].mun)
        p.loc[~p.mun.isin(conhecidas), "mun"] = "MANAUS"
    porcid = p.groupby(["ano", "mun"]).pago_v.sum().rename("pago").reset_index()
    rr = rec[rec.uf == uf][["ano", "mun", "valor"]].rename(columns={"valor": "recebido"})
    m = rr.merge(porcid, on=["ano", "mun"], how="outer").fillna({"recebido": 0, "pago": 0})
    m.to_csv(f"site_dados/{uf.lower()}_pix_recebido_x_pago.csv.gz", index=False, sep=";", compression="gzip")
    out.append(f"\n# {uf} — emenda PIX recebida × paga com a fonte de emenda\n\nFonte usada: “{r['padrao']}”\n" + (f"\n{r['nota']}\n" if r.get("nota") else ""))
    out.append(m.groupby("ano").agg(cidades_receberam=("recebido", lambda s: (s > 0).sum()), cidades_pagaram=("pago", lambda s: (s > 0).sum()), recebido=("recebido", "sum"), pago=("pago", "sum")).to_markdown(floatfmt=",.2f"))
    sem = sorted(set(porcid.mun) - set(rr.mun))
    out.append(f"\nNomes que não casaram (pagaram mas não aparecem recebendo): {len(sem)} → {sem[:15]}")
    tot = m.groupby("mun")[["recebido", "pago"]].sum(); tot["ainda_nao_pago"] = tot.recebido - tot.pago
    out.append("\nMaior dinheiro de emenda PIX ainda não pago:\n\n" + tot.sort_values("ainda_nao_pago", ascending=False).head(10).to_markdown(floatfmt=",.2f"))
    p[r["nome"]] = p[r["nome"]].astype(str).str.replace(r"\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b", "", regex=True).str.strip()  # nunca CPF dentro do nome (MEI)
    _d = p[r["cred"]].astype(str).str.replace(r"\D", "", regex=True)
    emp = p[(p[r["cred"]] != "CPF oculto") & (_d.str.len() > 11)].groupby([r["cred"], r["nome"]]).agg(pago=("pago_v", "sum"), cidades=("mun", "nunique")).sort_values("pago", ascending=False)
    emp.reset_index().to_csv(f"site_dados/{uf.lower()}_pix_empresas.csv.gz", index=False, sep=";", compression="gzip")
    _ok = (p[r["cred"]] != "CPF oculto") & (_d.str.len() > 11)
    if not os.path.exists(f"site_dados/{uf.lower()}_pix_pares.tce"):  # o TCE do estado é mais completo: não sobrescrever
     p[_ok].assign(cnpj=_d[_ok]).groupby(["ano", "mun", "cnpj", r["nome"]]).pago_v.sum().rename("pago").reset_index().rename(columns={r["nome"]: "empresa"}) \
        .to_csv(f"site_dados/{uf.lower()}_pix_pares.csv.gz", index=False, sep=";", compression="gzip")
    out.append("\nQuem mais recebeu dinheiro de emenda das prefeituras:\n\n" + emp.head(12).to_markdown(floatfmt=",.2f"))
open("relatorios/ligacao_estados.md", "w").write("\n".join(out) + "\n")
