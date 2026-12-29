# Pagamentos baixados à mão (com captcha resolvido por pessoa) na Consulta de Despesas do TCM-BA, em JSON.
# Os arquivos brutos ficam FORA do repositório (têm nomes de pessoas). Aqui só entra a chave (hash) do nome do credor,
# no mesmo formato dos fornecedores SCPI, e um resumo da fonte 1706 (emenda PIX) por cidade.
import json, glob, hashlib, re, sys, unicodedata, os
import pandas as pd
def normn(x): return re.sub(r"\s+", " ", re.sub(r"[^A-Z0-9 ]", " ", unicodedata.normalize("NFKD", str(x)).encode("ascii", "ignore").decode().upper())).strip()
def chave(x): return hashlib.sha1(re.sub(r"\b(LTDA|ME|EPP|EIRELI|S A|SA|MEI)\b", "", normn(x)).replace(" ", "").encode()).hexdigest()[:16]
pasta = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/tcmba")
L, R = [], []
for f in glob.glob(os.path.join(pasta, "*.json")):
    d = json.load(open(f, encoding="utf-8-sig"))
    for r in d:
        mun = normn(r.get("municipio")); ano = str(r.get("data", ""))[:4]
        L.append(("BA", mun, ano, chave(r.get("credor"))))
        if str(r.get("cd_Fonte", "")).endswith("706"):
            R.append(("BA", mun, ano, float(r.get("valor") or 0)))
saida = "site_dados/fornecedores_scpi_tcmba.csv.gz"
D = pd.DataFrame(L, columns=["uf", "mun", "ano", "chave"]).drop_duplicates()
if os.path.exists(saida):
    D = pd.concat([pd.read_csv(saida, sep=";", dtype=str), D.astype(str)]).drop_duplicates()
D.to_csv(saida, sep=";", index=False, compression="gzip")
P = pd.DataFrame(R, columns=["uf", "mun", "ano", "valor"]).groupby(["uf", "mun", "ano"]).valor.agg(["count", "sum"]).reset_index()
print("cidades:", D.mun.nunique(), "chaves:", len(D)); print("fonte 1706 (emenda PIX):"); print(P.to_string(index=False))
