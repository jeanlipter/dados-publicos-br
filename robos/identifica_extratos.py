"""Quem recebeu cada pagamento da emenda PIX (extrato público): o extrato mostra 8 dígitos do CNPJ (posições 4 a 11).
Cruza com o cadastro de CNPJ da Receita (empresas na mesma cidade/UF da prefeitura), contratos do PNCP e os pagamentos confirmados pelos Tribunais de Contas.
Só empresas. Pessoa física nunca é identificada. Empresário individual (natureza 2135): só o CNPJ, sem o nome."""
import gzip, json, time
import requests, re, zipfile, io, os, glob, unicodedata, sys
import pandas as pd
UA = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"}
def norm(s): return re.sub(r"\s+", " ", unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().upper().replace("-", " ").replace("'", " ")).strip()
def dig(s): return re.sub(r"\D", "", str(s))
X = pd.read_csv("site_dados/pix_extratos_saidas.csv.gz", sep=";", dtype={"cnpj8": str, "tp": str, "ente_cnpj": str})
# Várias emendas do mesmo ente caem na mesma conta, e o extrato é devolvido inteiro para cada plano: conta cada lançamento uma vez só.
# Lançamentos iguais dentro de um mesmo extrato continuam valendo (occ); "planos_conta" guarda todos os planos que mostram o lançamento.
CH = ["ente_cnpj", "data", "valor", "op", "tp", "cnpj8", "exec"]
X["occ"] = X.groupby(CH + ["plano"], dropna=False).cumcount()
X["planos_conta"] = X.groupby(CH + ["occ"], dropna=False).plano.transform(lambda s: ",".join(sorted(set(s.astype(str)))))
_antes = len(X); X = X.drop_duplicates(CH + ["occ"]).drop(columns="occ")
print("lançamentos repetidos entre planos removidos:", _antes - len(X), "de", _antes, flush=True)
X = X[~X.op.fillna("").str.contains(r"APLIC|Aplica|Resgate|RENDE|Provis|Movimento do Dia", case=False)]
E = X[X.cnpj8.fillna("").str.len() == 8].copy()
# imposto, INSS e contas de consumo não são pagamento a fornecedor da obra/serviço: ficam à parte
TRIB = E.op.fillna("").str.contains(r"Impostos|INSS|Pagamento conta", case=False)
TRB = E[TRIB].copy(); E = E[~TRIB].copy()
# saída para outra conta da própria prefeitura (mesmo CNPJ): o TCU aponta isso como perda de rastro — não é empresa
E["ente14"] = E.ente_cnpj.map(dig).str.zfill(14)
propria = E.cnpj8 == E.ente14.str[3:11]
PROP = E[propria].copy(); E = E[~propria].copy()
E["mun"] = E.ente.map(lambda s: norm(re.sub(r"^(MUNIC[IÍ]PIO|PREFEITURA MUNICIPAL) D[EOA]S? ", "", str(s), flags=re.I)))
K = set(E.cnpj8)
print("pagamentos a empresa:", len(E), "chaves:", len(K), flush=True)
SH = "gn672Ad4CF8N6TK"; DAV = "https://arquivos.receitafederal.gov.br/public.php/webdav/Dados/Cadastros/CNPJ/"
def lista(u):
    r = requests.request("PROPFIND", u, auth=(SH, ""), headers={**UA, "Depth": "1"}, timeout=120)
    return re.findall(r"<d:href>([^<]+)</d:href>", r.text)
try:
    meses = sorted({m for h in lista(DAV) for m in re.findall(r"/(\d{4}-\d{2})/?$", h)}); base = DAV + meses[-1] + "/"
except Exception as e:  # servidor da Receita fora do ar: segue com o cache, sem razão social
    print("Receita indisponível:", type(e).__name__, flush=True); meses, base = [], None
arqs = sorted({h.rstrip("/").split("/")[-1] for h in lista(base) if re.search(r"(Estabelecimentos\d+|Municipios)\.zip$", h)}) if base else []
def baixa(a):
    for k in range(3):
        try: return zipfile.ZipFile(io.BytesIO(requests.get(base + a, auth=(SH, ""), headers=UA, timeout=3600).content))
        except Exception as e: print("de novo", a, e, flush=True)
    raise SystemExit("falhou " + a)
CACHE = "cache/cnpj8_candidatos.csv.gz"
C = pd.read_csv(CACHE, sep=";", dtype=str) if os.path.exists(CACHE) else None
if C is not None and "cnae" in C.columns:
    print("candidatos do cache:", len(C), flush=True)
else:
  z = baixa("Municipios.zip");   M = pd.read_csv(z.open(z.namelist()[0]), sep=";", header=None, dtype=str, encoding="latin-1"); M.columns = ["cod", "nome"]
  MUN = dict(zip(M.cod, M.nome.map(norm)))
  from concurrent.futures import ThreadPoolExecutor
  def um_arquivo(a):
    z = baixa(a); out = []
    for ch in pd.read_csv(z.open(z.namelist()[0]), sep=";", header=None, dtype=str, encoding="latin-1", chunksize=2_000_000, usecols=[0, 1, 2, 5, 11, 19, 20]):
        k = ch[0].str[3:8] + ch[1].str[:3]
        ch = ch[k.isin(K)]
        if len(ch): out.append(pd.DataFrame({"cnpj": ch[0] + ch[1] + ch[2], "cnpj8": ch[0].str[3:8] + ch[1].str[:3], "situacao": ch[5], "cnae": ch[11], "uf": ch[19], "mun": ch[20].map(MUN)}))
    print("ok", a, flush=True)
    return pd.concat(out) if out else pd.DataFrame()
  with ThreadPoolExecutor(4) as ex:  # 4 arquivos da Receita ao mesmo tempo
    EST = list(ex.map(um_arquivo, [x for x in arqs if x.startswith("Estabelecimentos")]))
  C = pd.concat(EST).drop_duplicates("cnpj")
  os.makedirs("cache", exist_ok=True); C.to_csv("cache/cnpj8_candidatos.csv.gz", sep=";", index=False, compression="gzip")
# PNCP: quem tem contrato com a prefeitura
pn = []
for f in sorted(glob.glob("dl/dados-pncp/*.csv.gz")):
    try: d = pd.read_csv(f, sep=";", dtype=str, usecols=lambda c: c in ["esfera", "municipio", "uf", "fornecedor_id"])
    except Exception: continue
    pn.append(d[d.esfera == "M"])
pn = pd.concat(pn) if pn else pd.DataFrame(columns=["municipio", "uf", "fornecedor_id"])
VALC = {}
for f in sorted(glob.glob("dl/dados-pncp/*.csv.gz")):
    try: d = pd.read_csv(f, sep=";", dtype=str, usecols=lambda c: c in ["fornecedor_id", "valor_global"])
    except Exception: continue
    d = d.dropna()
    for c, v in zip(d.fornecedor_id.map(dig), pd.to_numeric(d.valor_global, errors="coerce")):
        if v and v > 1000: VALC.setdefault(c, set()).add(round(v))
PN = set(zip(pn.uf, pn.municipio.map(norm), pn.fornecedor_id.map(dig)))
# pagamentos do próprio governo do estado: valem os contratos estaduais do PNCP
ENTE_UF = {(u, m) for u, m in zip(E.uf, E.mun) if m.startswith(("ESTADO D", "GOVERNO D"))}
pe = []
for f in sorted(glob.glob("dl/dados-pncp/*.csv.gz")):
    try: d = pd.read_csv(f, sep=";", dtype=str, usecols=lambda c: c in ["esfera", "uf", "fornecedor_id"])
    except Exception: continue
    pe.append(d[d.esfera == "E"])
if pe:
    pe = pd.concat(pe).drop_duplicates()
    for u, m in ENTE_UF:
        PN |= {(u, m, c) for c in pe[pe.uf == u].fornecedor_id.map(dig)}
    print("contratos estaduais:", len(pe), "para", ENTE_UF, flush=True)
# vencedores de licitações e dispensas da própria prefeitura no PNCP (muitas publicam a compra e não o contrato)
for f in glob.glob("site_dados/pncp_vencedores*.csv.gz"):
    d = pd.read_csv(f, sep=";", dtype=str)
    if len(d): PN |= set(zip(d.uf, d.mun, d.cnpj.str.zfill(14)))
# extratos de contrato publicados pela prefeitura no Diário Oficial da União também contam como "contrato com a prefeitura"
try:
    DO = pd.read_csv("site_dados/dou_contratos_prefeituras.csv.gz", sep=";", dtype=str)
    PN |= set(zip(DO.uf, DO.mun.map(norm), DO.cnpj.str.zfill(14)))
    print("contratos do DOU:", len(DO), flush=True)
except Exception as e:
    DO = pd.DataFrame(columns=["uf", "cnpj"]); print("sem DOU", e)
PNUF = set(zip(pn.uf, pn.fornecedor_id.map(dig))) | set(zip(DO.uf, DO.cnpj.str.zfill(14)))
# empresa que tem contrato com alguma prefeitura do país (PNCP ou DOU)
PNBR = set(pn.fornecedor_id.map(dig)) | set(DO.cnpj.str.zfill(14))  # empresa com contrato com alguma prefeitura do mesmo estado
# pagamentos confirmados pelos Tribunais de Contas
TCE, FIOR = set(), set()  # FIOR: pagamento com a fonte da emenda PIX no portal da própria prefeitura (Fiorilli)
for f in glob.glob("site_dados/*_pix_pares.csv.gz"):
    d = pd.read_csv(f, sep=";", dtype=str)
    if not len(d): continue
    uf = d.uf if "uf" in d else os.path.basename(f)[:2].upper()
    par = set(zip(pd.Series(uf, index=d.index).str.upper(), d.mun.map(norm), d.cnpj.map(dig).str.zfill(14)))
    if re.search(r"fiorilli|elotech", os.path.basename(f)): FIOR |= par
    else: TCE |= par
UFS_TCE = {u for u, _, _ in TCE}
# pagamentos que a própria prefeitura declarou no Relatório de Gestão da emenda (CNPJ completo do recebedor)
REL = set()
try:
    RG = pd.read_csv("site_dados/pix_relatorios_pagamentos.csv.gz", sep=";", dtype=str, usecols=["uf", "ente", "cnpj"])
    RG["mun"] = RG.ente.map(lambda s: norm(re.sub(r"^(MUNIC[IÍ]PIO|PREFEITURA MUNICIPAL) D[EOA]S? ", "", str(s), flags=re.I)))
    REL = set(zip(RG.uf.str.upper(), RG.mun, RG.cnpj.map(dig).str.zfill(14)))
    print("pagamentos do relatório de gestão:", len(REL), flush=True)
except Exception as e:
    print("sem relatório de gestão", e)
OBRAS = set()
try:
    SI = pd.read_csv("site_dados/siconfi_pix_mun.csv.gz", sep=";", dtype={"natureza": str})
    SI["mun_n"] = SI.mun.map(norm); SI["ob"] = SI.pago.where(SI.natureza.fillna("").str.startswith("4490"), 0)
    G = SI.groupby(["uf", "mun_n"])[["ob", "pago"]].sum()
    OBRAS = set(G[G.ob >= 0.6 * G.pago].index)  # prefeituras que gastam 60%+ da emenda PIX em obras
except Exception as e:
    print("sem siconfi", e)
# região imediata do IBGE (cidades vizinhas que formam uma mesma região)
REG = {}
def municipios_ibge():
    # a API do IBGE falha de vez em quando: guarda cópia no repositório; sem nenhuma das duas, para (não publica número degradado)
    cache = "site_dados/ibge_municipios.json.gz"
    for t in range(5):
        try:
            x = requests.get("https://servicodados.ibge.gov.br/api/v1/localidades/municipios", headers=UA, timeout=120).json()
            assert len(x) > 5000
            with gzip.open(cache, "wt") as fh: json.dump(x, fh)
            return x
        except Exception as e:
            print("IBGE tentativa", t + 1, e, flush=True); time.sleep(20)
    with gzip.open(cache, "rt") as fh: return json.load(fh)

try:
    for m in municipios_ibge():
        ri = m.get("regiao-imediata") or {}
        uf = (((ri.get("regiao-intermediaria") or {}).get("UF")) or {}).get("sigla")
        if uf and ri.get("id"): REG[(uf, norm(m["nome"]))] = ri["id"]
    print("municípios com região:", len(REG), flush=True)
except Exception as e:
    raise SystemExit(f"sem IBGE (API e cópia): {e}")

# razão social das candidatas (só para comparar com listas de fornecedores por nome; não vai para nenhum arquivo público)
import hashlib
def normn(x): return re.sub(r"\s+", " ", re.sub(r"[^A-Z0-9 ]", " ", unicodedata.normalize("NFKD", str(x)).encode("ascii", "ignore").decode().upper())).strip()
def chave(x): return hashlib.sha1(re.sub(r"\b(LTDA|ME|EPP|EIRELI|S A|SA|MEI)\b", "", normn(x)).replace(" ", "").encode()).hexdigest()[:16]
CHV = {}
try:
    FS = pd.concat([pd.read_csv(f, sep=";", dtype=str) for f in glob.glob("site_dados/fornecedores_scpi*.csv.gz")])
    if len(FS) and base:
        bases = set(C.cnpj.str[:8])
        from concurrent.futures import ThreadPoolExecutor as TPE
        def emp(a):
            try: z = baixa(a)
            except BaseException as e: print("sem razão social de", a, flush=True); return {}
            o = {}
            for ch in pd.read_csv(z.open(z.namelist()[0]), sep=";", header=None, dtype=str, encoding="latin-1", chunksize=2_000_000, usecols=[0, 1]):
                ch = ch[ch[0].isin(bases)]
                o.update({b: chave(n) for b, n in zip(ch[0], ch[1])})
            return o
        with TPE(4) as ex:
            for o in ex.map(emp, [x for x in sorted({h.rstrip("/").split("/")[-1] for h in lista(base) if re.search(r"Empresas\d+\.zip$", h)})]): CHV.update(o)
        FSET = set(zip(FS.uf, FS.mun, FS.chave))
        print("razões sociais:", len(CHV), "fornecedores SCPI:", len(FSET), flush=True)
    else: FSET = set()
except Exception as e:
    FSET = set(); print("sem fornecedores SCPI", e)
# credores-empresa que a própria prefeitura publica no portal de transparência
CRED = set()
try:
    CP = pd.read_csv("site_dados/credores_portais.csv.gz", sep=";", dtype=str)
    CRED = set(zip(CP.uf, CP.mun, CP.cnpj.str.zfill(14)))
    for fcs in [f for f in glob.glob("site_dados/credores_*.csv.gz") if "credores_portais" not in f]:
        CS = pd.read_csv(fcs, sep=";", dtype=str)
        if len(CS): CRED |= set(zip(CS.uf, CS.mun, CS.cnpj.str.zfill(14)))
    print("credores dos portais:", len(CRED), flush=True)
except Exception as e:
    print("sem credores dos portais", e)
CONHN = {}  # empresa -> prefeituras do país onde já recebe emenda PIX (Tribunal ou relatório)
for u, m, c in TCE | REL | FIOR: CONHN.setdefault(c, set()).add((u, m))
CONH = {}
for u, m, c in TCE | REL | FIOR: CONH.setdefault((u, c), set()).add(m)  # prefeituras do estado em que o Tribunal mostra a empresa recebendo emenda PIX
PV = {k: set(v.round().astype(int)) for k, v in E.groupby(["cnpj8", "uf", "mun"]).valor}
cand = E[["cnpj8", "uf", "mun"]].drop_duplicates().merge(C, on="cnpj8", how="left", suffixes=("", "_c"))
def escolhe(g, usa_tce=True):
    g = g.dropna(subset=["cnpj"])
    g = g.assign(mun=g["mun_e"], uf=g["uf_e"])
    if not len(g): return pd.Series({"cnpj": None, "como": "não achado", "n": 0})
    if usa_tce:
        t = g[[(u, m, c) in TCE for u, m, c in zip(g.uf, g.mun, g.cnpj)]]
        if len(t) == 1: return pd.Series({"cnpj": t.cnpj.iloc[0], "como": "confirmado pelo Tribunal de Contas", "n": len(g)})
        t = g[[(u, m, c) in REL for u, m, c in zip(g.uf, g.mun, g.cnpj)]]
        if len(t) == 1: return pd.Series({"cnpj": t.cnpj.iloc[0], "como": "confirmado pelo relatório de gestão da prefeitura", "n": len(g)})
        t = g[[(u, m, c) in FIOR for u, m, c in zip(g.uf, g.mun, g.cnpj)]]
        if len(t) == 1: return pd.Series({"cnpj": t.cnpj.iloc[0], "como": "confirmado pelo portal da prefeitura (fonte da emenda)", "n": len(g)})
    temc = pd.Series([(u, m, c) in PN for u, m, c in zip(g.uf, g.mun, g.cnpj)], index=g.index, dtype=bool)
    ativa = g.situacao == "02"
    pv = PV.get((g.cnpj8.iloc[0] if "cnpj8" in g else None, g.uf.iloc[0], g.mun.iloc[0]), set())
    valor = pd.Series([bool(VALC.get(c, set()) & pv) for c in g.cnpj], index=g.index, dtype=bool)
    obra_mun = (g.uf.iloc[0], g.mun.iloc[0]) in OBRAS
    constr = g.get("cnae", pd.Series("", index=g.index)).fillna("").str[:2].isin(["41", "42", "43", "71"]) & obra_mun
    cid = g.mun_c == g.mun
    est = g.uf_c == g.uf
    rg = REG.get((g.uf.iloc[0], g.mun.iloc[0]))
    viz = pd.Series([rg is not None and REG.get((u, m)) == rg for u, m in zip(g.uf_c, g.mun_c.fillna(""))], index=g.index, dtype=bool) & est
    cuf = pd.Series([(u, c) in PNUF for u, c in zip(g.uf, g.cnpj)], index=g.index, dtype=bool) & est
    # só conta OUTRA prefeitura (a própria já é a regra do Tribunal)
    conh = pd.Series([len(CONH.get((u, c), set()) - {m}) > 0 for u, m, c in zip(g.uf, g.mun, g.cnpj)], index=g.index, dtype=bool) & est
    # cada nível: regra principal e, se der mais de uma, desempate só dentro dela; nunca sobe de nível depois de um empate
    cbr = pd.Series([c in PNBR for c in g.cnpj], index=g.index, dtype=bool)
    conhn = pd.Series([len(CONHN.get(c, set()) - {(u, m)}) > 0 for u, m, c in zip(g.uf, g.mun, g.cnpj)], index=g.index, dtype=bool)  # só OUTRA prefeitura
    cred = pd.Series([(u, m, c) in CRED or (u, m, CHV.get(c[:8], "")) in FSET for u, m, c in zip(g.uf, g.mun, g.cnpj)], index=g.index, dtype=bool)
    for nome, f, desempates in [("credor da prefeitura no portal de transparência", cred, [("ativa", ativa), ("mesma cidade", cid)]),
                                 ("mesma cidade + contrato", cid & temc, [("ativa", ativa), ("já recebe emenda no estado", conh)]),
                                 ("contrato com a prefeitura", temc, [("ativa", ativa), ("já recebe emenda no estado", conh)]),
                                 ("mesma cidade", cid, [("pagamento com o mesmo valor de um contrato da empresa", valor), ("empresa ativa", ativa), ("com contrato no estado", cuf), ("já recebe emenda no estado", conh), ("construtora, em prefeitura que gasta a emenda em obras", constr)]),
                                 ("já recebe emenda de outra prefeitura do estado", conh, []),
                                 ("cidade vizinha (mesma região do IBGE) + contrato no estado", viz & cuf, [("empresa ativa", ativa)]),
                                 ("contrato com outra prefeitura do estado", cuf, [("empresa de cidade vizinha (mesma região do IBGE)", viz), ("pagamento com o mesmo valor de um contrato da empresa", valor), ("empresa ativa", ativa), ("construtora, em prefeitura que gasta a emenda em obras", constr)]),
                                 ("mesmo estado", est, [("já recebe emenda PIX em outra prefeitura do país", conhn), ("única com contrato com prefeitura no país", cbr), ("empresa de cidade vizinha (mesma região do IBGE)", viz), ("pagamento com o mesmo valor de um contrato da empresa", valor), ("empresa ativa", ativa), ("com contrato no estado", cuf), ("construtora, em prefeitura que gasta a emenda em obras", constr & ativa)])]:
        h = g[f]
        if len(h) == 1: return pd.Series({"cnpj": h.cnpj.iloc[0], "como": nome, "n": len(g)})
        if nome.startswith("credor") and len(h) > 1:
            hh = h[(temc | cid).loc[h.index]]  # entre os credores, o que tem contrato ou é da cidade
            if len(hh) == 1: return pd.Series({"cnpj": hh.cnpj.iloc[0], "como": nome + ", com contrato ou da cidade", "n": len(g)})
            continue  # vários credores: deixa as outras regras decidirem
        if len(h) > 1:
            for dn, df in desempates:
                hh = h[df.loc[h.index]]
                if len(hh) == 1: return pd.Series({"cnpj": hh.cnpj.iloc[0], "como": f"{nome}, {dn}", "n": len(g)})
            return pd.Series({"cnpj": None, "como": f"ambíguo ({nome})", "n": len(h), "candidatas": ",".join(sorted(h.cnpj)) if len(h) <= 5 else ""})
    h = g[conhn]
    if len(h) == 1: return pd.Series({"cnpj": h.cnpj.iloc[0], "como": "fora do estado, já recebe emenda PIX em outra prefeitura do país", "n": len(g)})
    h = g[cbr & ativa]
    if len(h) == 1: return pd.Series({"cnpj": h.cnpj.iloc[0], "como": "fora do estado, única ativa com contrato com prefeitura no país", "n": len(g)})
    if 2 <= len(h) <= 5: return pd.Series({"cnpj": None, "como": "ambíguo (fora do estado)", "n": len(h), "candidatas": ",".join(sorted(h.cnpj))})
    return pd.Series({"cnpj": None, "como": "fora do estado", "n": len(g)})
cand = cand.rename(columns={"uf": "uf_e", "mun": "mun_e"})
def rodada():
    linhas, teste = [], []
    for (k8, uf, mun), g in cand.groupby(["cnpj8", "uf_e", "mun_e"], dropna=False):
        r = escolhe(g)
        ce = sorted(set(g[g.uf_c == uf].cnpj)) or sorted(set(g.cnpj))
        linhas.append({"cnpj8": k8, "uf": uf, "mun": mun, **r.to_dict(), "cands_estado": ",".join(ce) if len(ce) <= 10 else ""})
        if r["como"].startswith("confirmado"):
            s2 = escolhe(g, usa_tce=False)
            teste.append({"cnpj8": k8, "uf": uf, "mun": mun, "como_sem": s2["como"], "acertou": s2["cnpj"] == r["cnpj"], "decidiu": pd.notna(s2["cnpj"])})
    return linhas, teste
linhas, teste = rodada()
# 2ª rodada: empresas identificadas com confiança alta (regras de 99–100% de acerto) em qualquer estado também contam como "já recebe emenda"
ALTA = {"contrato com a prefeitura", "mesma cidade + contrato"}
for l in linhas:
    if l["cnpj"] and l["como"] in ALTA: CONH.setdefault((l["uf"], l["cnpj"]), set()).add(l["mun"])
linhas, teste = rodada()
R = pd.DataFrame(linhas); TT = pd.DataFrame(teste)
# regra só vale se, no teste contra os Tribunais, acertou 80% ou mais com pelo menos 20 casos; senão vira 'ambíguo'
ACC = TT[TT.decidiu].groupby("como_sem").acertou.agg(["mean", "size"]) if len(TT) else pd.DataFrame(columns=["mean", "size"])
def conf(como):
    if como.startswith("confirmado"): return "confirmado"
    if como not in ACC.index or ACC.loc[como, "size"] < 20 or ACC.loc[como, "mean"] < 0.8: return None
    return "alta" if ACC.loc[como, "mean"] >= 0.95 else "média"
R["confianca"] = [conf(c) if pd.notna(k) else None for c, k in zip(R.como, R.cnpj)]
baixa = R.cnpj.notna() & R.confianca.isna()
R.loc[baixa, "como"] = "ambíguo (regra com acerto abaixo de 80%: " + R.loc[baixa, "como"] + ")"
R.loc[baixa, "cnpj"] = None
if "candidatas" not in R: R["candidatas"] = ""
R["candidatas"] = R.candidatas.fillna("")
# sem empresa única: o site mostra TODAS as empresas que batem com o trecho do CNPJ (até 10), sem destacar nenhuma
sem = R.cnpj.isna() & (R.candidatas == "") & (R.cands_estado.fillna("") != "")
R.loc[sem, "candidatas"] = R.loc[sem, "cands_estado"]
R = R.drop(columns=["cands_estado"])
E = E.merge(R, on=["cnpj8", "uf", "mun"], how="left")
E["tce"] = [(u, m, c) in TCE for u, m, c in zip(E.uf, E.mun, E.cnpj.fillna(""))]
E["relatorio"] = [(u, m, c) in REL for u, m, c in zip(E.uf, E.mun, E.cnpj.fillna(""))]
E["status"] = E.apply(lambda r: "confirmado pelo Tribunal de Contas" if r.tce else ("confirmado pelo relatório de gestão da prefeitura" if r.relatorio else ("provável" if pd.notna(r.cnpj) else r.como)), axis=1)
PROP.groupby(["uf", "ente", "ano"]).valor.agg(["count", "sum"]).reset_index().to_csv("site_dados/pix_saida_conta_propria.csv.gz", sep=";", index=False, compression="gzip")
# pergunta para a Etapa 2: emenda PIX com pagamentos a empresa, mas sem Relatório de Gestão enviado pela prefeitura
try:
    RGP = set(pd.read_csv("site_dados/pix_relatorios_pagamentos.csv.gz", sep=";", dtype=str, usecols=["plano"]).plano)
    # conta compartilhada: o pagamento só fica "sem relatório" se NENHUMA das emendas da conta tiver relatório
    _sem = E[[not (set(str(x).split(",")) & RGP) for x in E.planos_conta]].copy()
    _sem["compartilhado"] = _sem.planos_conta.astype(str).str.contains(",")
    SR = _sem.groupby(["ente_cnpj", "uf", "ente", "planos_conta", "compartilhado"], dropna=False).agg(pagamentos=("valor", "size"), valor_pago=("valor", "sum"), valor_sem_empresa_identificada=("valor", lambda x: x[E.loc[x.index, "cnpj"].isna()].sum())).reset_index()
    SR.sort_values("valor_pago", ascending=False).to_csv("site_dados/pix_sem_relatorio_gestao.csv.gz", sep=";", index=False, compression="gzip")
    print("contas/conjuntos de emendas sem relatório:", len(SR), "R$", round(SR.valor_pago.sum()/1e9, 2), "bi", flush=True)
except Exception as e:
    print("sem lista de planos sem relatório", e)
# o que ainda não tem empresa única, cidade por cidade, com o motivo (vira pergunta da Etapa 2)
try:
    _rg = set(pd.read_csv("site_dados/pix_relatorios_pagamentos.csv.gz", sep=";", dtype=str, usecols=["plano"]).plano)
    _cid_portal = {(u, m) for u, m, _ in CRED} | {(u, m) for u, m, _ in FSET}
    _cid_dou = set(zip(DO.uf, DO.mun.map(norm))) if len(DO) else set()
    _cid_pncp = set(zip(pn.uf, pn.municipio.map(norm)))
    S = E[E.cnpj.isna()].copy()
    S["tem_relatorio"] = [bool(set(str(x).split(",")) & _rg) for x in S.planos_conta]
    G = S.groupby(["uf", "mun"]).agg(valor_sem_empresa=("valor", "sum"), pagamentos=("valor", "size"),
                                        planos_sem_relatorio=("plano", lambda x: x[~S.loc[x.index, "tem_relatorio"]].nunique()),
                                        com_candidatas=("candidatas", lambda x: (x.fillna("") != "").sum())).reset_index()
    def motivo(r):
        k = (r.uf, r.mun); falta = []
        if r.planos_sem_relatorio: falta.append("Relatório de Gestão da emenda não encontrado no Transferegov")
        if k not in _cid_portal: falta.append("lista de fornecedores do portal da prefeitura ainda não lida pelo sistema")
        if k not in _cid_dou and k not in _cid_pncp: falta.append("nenhum contrato encontrado no DOU nem no PNCP")
        return "; ".join(falta) or "várias empresas possíveis com o mesmo trecho de CNPJ"
    G["motivo"] = G.apply(motivo, axis=1)
    G.sort_values("valor_sem_empresa", ascending=False).to_csv("site_dados/pix_sem_empresa_por_cidade.csv.gz", sep=";", index=False, compression="gzip")
except Exception as e:
    print("sem lista por cidade", e)
E.drop(columns=["cnpj8"]).to_csv("site_dados/pix_extratos_empresas.csv.gz", sep=";", index=False, compression="gzip")
v = E.valor.sum()
out = ["# Quem recebeu a emenda PIX — extrato público × Receita × PNCP × Tribunais de Contas × Relatórios de Gestão\n",
       f"Saídas para outra conta da própria prefeitura (perda de rastro, vira pergunta): {len(PROP):,} · R$ {PROP.valor.sum()/1e9:,.2f} bi em {PROP.ente.nunique():,} entes",
       f"Impostos, INSS e contas de consumo (à parte): {len(TRB):,} · R$ {TRB.valor.sum()/1e6:,.1f} mi",
       f"Pagamentos a empresas (extrato): {len(E):,} · R$ {v/1e9:,.2f} bi",
       "\n## Identificação\n" + E.groupby("como").valor.agg(["count", "sum"]).assign(pct=lambda d: (d["sum"] / v * 100).round(1)).sort_values("sum", ascending=False).to_string(),
       f"\nIdentificados (uma única empresa): R$ {E[E.cnpj.notna()].valor.sum()/1e9:,.2f} bi ({E[E.cnpj.notna()].valor.sum()/v:.0%})",
       f"Sem empresa única, mas com até 10 candidatas (o site mostra todas, sem destacar nenhuma): R$ {E[E.cnpj.isna() & (E.candidatas.fillna('') != '')].valor.sum()/1e9:,.2f} bi",
       "Por confiança: " + ", ".join(f"{k}: R$ {x/1e9:,.2f} bi ({x/v:.0%})" for k, x in E.groupby("confianca").valor.sum().items())]
if len(TT):
    d = TT[TT.decidiu]
    out.append(f"\n## Teste de acerto (onde o Tribunal ou o relatório de gestão sabe a resposta, o método SEM eles escolheu a mesma empresa?)\nCasos com resposta do Tribunal: {len(TT):,} · o método sem Tribunal decidiu em {len(d):,} · acertou {d.acertou.mean():.0%}")
    out.append("Acerto por regra: " + ", ".join(f"{k}: {v:.0%} ({n})" for (k, v), n in zip(d.groupby('como_sem').acertou.mean().items(), d.groupby('como_sem').size())))
out.append("\n## Por estado (identificados / total, R$ mi)\n" + E.assign(idv=E.valor.where(E.cnpj.notna(), 0)).groupby("uf")[["idv", "valor"]].sum().div(1e6).round(1).to_string())
open("relatorios/identifica_extratos.md", "w").write("\n".join(out) + "\n"); print("\n".join(out))
