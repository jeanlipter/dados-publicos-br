# Credores-empresa de cada prefeitura a partir dos pagamentos completos que os Tribunais de Contas publicam
# (SP, PE, PB, PR, AM, CE — os mesmos arquivos usados na ligação por fonte). Usa TODOS os pagamentos 2023–2026, não só a fonte da emenda:
# serve para desempatar pagamentos com várias empresas possíveis. Guarda SÓ uf, cidade e CNPJ de 14 dígitos.
import pandas as pd, glob, re, unicodedata
def _n(s): return re.sub(r"\s+", " ", unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().upper().replace("-", " ").replace("'", " ")).strip()
def cidade_de(s):
    s = _n(s); m = re.search(r"(?:^P\.? ?M\.?|PREFEITURA|FUNDO|SECRETARIA|CAMARA|MUNICIPIO)[A-Z ]* (?:MUNICIPAL )?D[EOA]S? (.+)$", s)
    return m.group(1).strip() if m else s
R = {"SP": ("dl/dados-sp/pagamentos_*.csv.gz", "municipio", "credor_id", False), "PE": ("dl/dados-pe/pagamentos_*.csv.gz", "NOMEUNIDADEGESTORA", "CPF_CNPJ", True),
     "PB": ("dl/dados-pb/pagamentos_*.csv.gz", "municipio", "cpf_cnpj", False), "PR": ("dl/dados-pr/pagamentos_*.csv.gz", "municipio", "credor_id", False),
     "AM": ("dl/dados-am/empenhos_*.csv.gz", "nomeUnidadeGestora", "cnpjCnpjCredor", True), "CE": ("dl/dados-ce/pagamentos_*.csv.gz", "municipio", "credor_id", False)}
def detecta(pat):
    fs = sorted(glob.glob(pat))
    if not fs: return None
    cols = list(pd.read_csv(fs[0], sep=";", dtype=str, nrows=5).columns)
    cm = next((c for c in cols if re.search(r"^munic|nome_?munic|municipio", c, re.I)), None) or next((c for c in cols if re.search(r"nome_orgao|^ente$|entidade|unidadegestora|nome.*unidade", c, re.I)), None) or next((c for c in cols if re.search(r"unidade|orgao", c, re.I)), None)
    cc = next((c for c in cols if re.search(r"cnpj|cpf|credor_id|documento|nr_doc|cd_credor|codigocredor", c, re.I)), None)
    print(pat, "colunas:", cols[:25], "->", cm, cc, flush=True)
    return (pat, cm, cc, not re.search(r"^munic|nome_?munic|municipio", cm or "", re.I)) if cm and cc else None
for uf, pat in (("RS", "dl/dados-rs/pagamentos_*.csv.gz"), ("RJ", "dl/dados-rj/pagamentos_*.csv.gz"), ("ES", "dl/dados-es/empenhos_*.csv.gz")):
    x = detecta(pat)
    if x: R[uf] = x
G = pd.read_csv("site_dados/pix_sem_empresa_por_cidade.csv.gz", sep=";")
ALVO = set(zip(G.uf, G.mun.map(_n)))
OUT = set(); rel = []
for uf, (pat, cm, cc, unid) in R.items():
    arqs = [f for f in sorted(glob.glob(pat)) if not re.search(r"20(1\d|2[0-2])", f)] or sorted(glob.glob(pat))
    n0 = len(OUT)
    for f in arqs:
        try:
            for d in pd.read_csv(f, sep=";", dtype=str, usecols=[cm, cc], chunksize=500000):
                mun = d[cm].map(cidade_de if unid else _n); doc = d[cc].fillna("").str.replace(r"\D", "", regex=True)
                for m_, c_ in zip(mun, doc):
                    if len(c_) == 14 and (uf, m_) in ALVO: OUT.add((uf, m_, c_))
        except Exception as e:
            rel.append("%s %s erro %s" % (uf, f, e))
    rel.append("%s: %d arquivos, %d pares cidade×CNPJ" % (uf, len(arqs), len(OUT) - n0))
    if len(OUT) == n0 and arqs:
        amostra = pd.read_csv(arqs[-1], sep=";", dtype=str, usecols=[cm], nrows=300000)[cm].value_counts().head(15)
        print(uf, "amostra de nomes:", list(amostra.index), "->", [cidade_de(x) for x in amostra.index][:15], flush=True)
D = pd.DataFrame(sorted(OUT), columns=["uf", "mun", "cnpj"]); D["ano"] = ""; D["portal"] = "tribunal"
try:  # soma com a rodada anterior: cidades já resolvidas saem da lista de alvos, mas os credores delas continuam valendo
    A = pd.read_csv("site_dados/credores_tce.csv.gz", sep=";", dtype=str).fillna("")
    D = pd.concat([A, D.astype(str)]).drop_duplicates(["uf", "mun", "cnpj"])
except Exception:
    pass
D.to_csv("site_dados/credores_tce.csv.gz", sep=";", index=False, compression="gzip")
open("relatorios/credores_tce.md", "w").write("# Credores das prefeituras nos dados dos Tribunais de Contas\n\n" + "\n".join(rel) + "\n\nCidades: %d · pares: %d\n" % (D[["uf", "mun"]].drop_duplicates().shape[0], len(D)))
print("\n".join(rel), len(D))
