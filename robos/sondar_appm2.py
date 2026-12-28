# Sonda (só estrutura): prefeituras marcadas "appm" no mapa — que caminho de credores/despesas responde e com que formato.
import re, requests, urllib3
import pandas as pd
from urllib.parse import urlparse
urllib3.disable_warnings()
H = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia publica)"}
D = pd.read_csv("site_dados/plataformas_prefeituras_sem_empresa.csv.gz", sep=";", dtype=str)
D = D[D.plataforma == "appm"]
D["host"] = D.endereco.map(lambda u: urlparse(u).netloc)
D["tipo"] = D.endereco.map(lambda u: "cidadao" if "/cidadao/" in u else ("acessoinfo" if "acessoainformacao" in u else "outro"))
out = ["# Sonda APPM2", "", D.tipo.value_counts().to_string(), ""]
amostra = pd.concat([D[D.tipo == t].head(4) for t in D.tipo.unique()])
for r in amostra.itertuples():
    p = urlparse(r.endereco); seg = [s for s in p.path.split("/") if s]
    raiz = "%s://%s" % (p.scheme, p.netloc)
    cands = [r.endereco, raiz + "/credores/", raiz + "/" + (seg[0] if seg else "") + "/credores/",
             raiz + "/cidadao/transparencia/credores", raiz + "/transparencia/credores", raiz + "/cidadao/transparencia/despesas"]
    for c in cands:
        try:
            x = requests.get(c, headers=H, timeout=30, verify=False)
            t = x.text
            api = sorted(set(re.findall(r"(/api/[A-Za-z0-9_/\-]{3,60})", t)))[:6]
            out.append("%s %s | %s | len=%d cpfCnpjCredor=%s cnpj=%d form=%d api=%s xls=%s" % (
                r.uf, r.mun, c.replace(raiz, ""), len(t), "dados_rel_cpfCnpjCredor" in t, t.lower().count("cnpj"),
                t.lower().count("<form"), api, bool(re.search(r"\.(xls|csv|json)", t, re.I))) + " st=%d" % x.status_code)
        except Exception as e:
            out.append("%s %s | %s | erro %s" % (r.uf, r.mun, c.replace(raiz, ""), type(e).__name__))
open("relatorios/sondar_appm2.md", "w").write("\n".join(out))
print("\n".join(out))
