"""Quem são as empresas que receberam dinheiro de emenda — dados abertos do CNPJ (Receita Federal): só dados da EMPRESA (situação, abertura, atividade, capital, porte). Sem sócios e sem pessoas físicas."""
import requests, re, zipfile, io, os, glob, sys
import pandas as pd
UA = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"}
ALVO = set()
for f in glob.glob("site_dados/*_pix_pares.csv.gz"):
    d = pd.read_csv(f, sep=";", dtype=str)
    ALVO |= {re.sub(r"\D", "", x).zfill(14) for x in d.cnpj.dropna() if len(re.sub(r"\D", "", x)) > 11}
RAIZ = {c[:8] for c in ALVO}
print("CNPJs alvo:", len(ALVO))
base = None
for u in ["https://arquivos.receitafederal.gov.br/dados/cnpj/dados_abertos_cnpj/", "https://dadosabertos.rfb.gov.br/CNPJ/dados_abertos_cnpj/"]:
    try:
        r = requests.get(u, headers=UA, timeout=120); meses = sorted(re.findall(r'href="(\d{4}-\d{2})/"', r.text))
        if meses: base = u + meses[-1] + "/"; break
    except Exception as e: print("falhou", u, e)
print("base:", base)
if not base: sys.exit(1)
lst = requests.get(base, headers=UA, timeout=120).text
arqs = sorted(set(re.findall(r'href="((?:Empresas|Estabelecimentos)\d+\.zip)"', lst)))
EMP, EST = [], []
for a in arqs:
    c = None
    for k in range(3):
        try: c = requests.get(base + a, headers=UA, timeout=3600).content; break
        except Exception as e: print("de novo", a, e)
    z = zipfile.ZipFile(io.BytesIO(c)); nome = z.namelist()[0]
    for ch in pd.read_csv(z.open(nome), sep=";", header=None, dtype=str, encoding="latin-1", chunksize=1_000_000):
        ch = ch[ch[0].isin(RAIZ)]
        if not len(ch): continue
        if a.startswith("Empresas"): EMP.append(ch.iloc[:, :7])
        else:
            ch = ch[(ch[0] + ch[1] + ch[2]).isin(ALVO)]
            EST.append(ch.iloc[:, [0, 1, 2, 4, 5, 6, 10, 11, 19, 20]])
    print("ok", a, flush=True)
os.makedirs("site_dados/empresas", exist_ok=True)
emp = pd.concat(EMP); emp.columns = ["raiz", "razao_social", "natureza", "qualif_resp", "capital", "porte", "ente"]
emp = emp.drop(columns=["qualif_resp"])
est = pd.concat(EST); est.columns = ["raiz", "ordem", "dv", "nome_fantasia", "situacao", "data_situacao", "data_abertura", "cnae", "uf", "municipio"]
est["cnpj"] = est.raiz + est.ordem + est.dv
# natureza 2135 = empresário individual (MEI/EI): o nome pode ser de uma pessoa — mantém o CNPJ, que é público, mas não guarda o nome fantasia
emp.to_csv("site_dados/empresas/empresas.csv.gz", sep=";", index=False); est.to_csv("site_dados/empresas/estabelecimentos.csv.gz", sep=";", index=False)
est["abertura"] = pd.to_datetime(est.data_abertura, format="%Y%m%d", errors="coerce")
sit = est.situacao.map({"01": "nula", "02": "ativa", "03": "suspensa", "04": "inapta", "08": "baixada"}).value_counts().to_dict()
out = ["# Empresas que receberam dinheiro de emenda — Receita Federal (só dados da empresa)\n", f"CNPJs procurados: {len(ALVO):,} · achados: {len(est):,}", f"Situação cadastral hoje: {sit}",
       f"Abertas em 2023 ou depois: {(est.abertura >= '2023-01-01').sum():,}"]
open("relatorios/empresas_rfb.md", "w").write("\n".join(out) + "\n"); print("\n".join(out))
