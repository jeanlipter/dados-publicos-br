# Prefeituras dos 13 estados com portal Fiorilli: acha o endereço dos dados abertos JSON (VersaoJson) e testa se responde
import requests, re, json
import pandas as pd
from urllib.parse import urlsplit
from concurrent.futures import ThreadPoolExecutor
H = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia publica)"}
P = pd.read_csv("site_dados/portais_prefeituras_13uf.csv.gz", sep=";")
F = P[P.fornecedor.fillna("").str.contains("Fiorilli")].copy()
def q(base, emp):
    return (f"{base}/VersaoJson/Despesas/?ConectarExercicio=2025&Listagem=DespesasGerais&DiaInicioPeriodo=01&MesInicialPeriodo=01"
            f"&DiaFinalPeriodo=31&MesFinalPeriodo=01&Ano=2025&Empresa={emp}&MostrarFornecedor=True&MostraDadosConsolidado=True"
            f"&UFParaFiltroCOVID=&MostrarCNPJFornecedor=True&ApenasIDEmpenho=False")
def bases(u):
    s = urlsplit(str(u)); raiz = f"{s.scheme}://{s.netloc}"
    c = []
    m = re.search(r"(?i)^(.*?/transparencia)", str(u))
    if m: c.append(m.group(1))
    try:
        t = requests.get(u, headers=H, timeout=40).text
        for l in re.findall(r'(?i)(https?://[^"\'\s<>]+?/transparencia)\b', t): c.append(l)
        for l in re.findall(r'(?i)href="(/[^"]*?transparencia)\b', t): c.append(raiz + l)
    except Exception:
        pass
    c += [raiz + "/transparencia", raiz + ":8079/transparencia", raiz.replace("https://", "http://") + ":8079/transparencia", raiz + "/Transparencia"]
    vistos = []
    for x in c:
        if x not in vistos: vistos.append(x)
    return vistos[:8]
def testa(row):
    for b in bases(row.url_final):
        for emp in ("2", "1"):
            try:
                r = requests.get(q(b, emp), headers=H, timeout=90)
                if r.ok and r.text.strip()[:1] == "[":
                    j = r.json()
                    return {"uf": row.uf, "entidade": row.entidade, "base": b, "emp": emp, "reg_jan25": len(j),
                            "pix_jan25": sum(1 for y in j if str(y.get("FONTE_STN", "")).replace(".", "").startswith("1706"))}
            except Exception:
                pass
    return {"uf": row.uf, "entidade": row.entidade, "base": None, "emp": None, "reg_jan25": 0, "pix_jan25": 0}
with ThreadPoolExecutor(16) as ex:
    R = pd.DataFrame(list(ex.map(testa, [r for r in F.itertuples()])))
R.to_csv("site_dados/fiorilli_bases_13uf.csv.gz", sep=";", index=False, compression="gzip")
ok = R[R.base.notna()]
rel = [f"# Fiorilli — dados abertos JSON nas prefeituras dos 13 estados\n", f"Portais Fiorilli: {len(R)} · com JSON aberto: {len(ok)} · com emenda PIX em jan/25: {(ok.pix_jan25 > 0).sum()}\n",
       "Por estado: " + ", ".join(f"{k} {v}" for k, v in ok.uf.value_counts().items()),
       "\n## Exemplos\n" + "\n".join(f"- {r.uf} {r.entidade}: {r.base} (entidade {r.emp}, {r.reg_jan25} registros em jan/25)" for r in ok.head(25).itertuples())]
open("relatorios/fiorilli_brasil.md", "w").write("\n".join(rel))
