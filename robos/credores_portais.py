# Credores (só EMPRESAS, CNPJ) que cada prefeitura publica no próprio Portal da Transparência — plataforma APPM (Piauí e outras).
# Página pública /<cidade>/credores/?ano=AAAA&page=N. CPF de pessoa física é descartado na hora, nunca guardado.
import requests, re, os, time, unicodedata, urllib3
import pandas as pd
from urllib.parse import urlparse
from concurrent.futures import ThreadPoolExecutor
urllib3.disable_warnings()
H = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia publica)"}
def norm(s): return re.sub(r"\s+", " ", unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().upper().replace("-", " ").replace("'", " ")).strip()
P = pd.read_csv("site_dados/portais_prefeituras_13uf.csv.gz", sep=";", dtype=str)
P = P[P.entidade.fillna("").str.contains("Prefeitura", case=False)]
P = P.sort_values("entidade", key=lambda s: ~s.str.contains("Alagoinha"))
# soma as prefeituras de qualquer estado em que o site aponta para um portal com a estrutura APPM (/cidade/credores, /empenho...)
try:
    D = pd.read_csv("site_dados/plataformas_prefeituras_sem_empresa.csv.gz", sep=";", dtype=str)
    D = D[D.plataforma == "appm"]
    P = pd.concat([P, pd.DataFrame({"uf": D.uf, "entidade": "Prefeitura Municipal de " + D.mun.str.title(), "url_final": D.endereco, "url": D.endereco})], ignore_index=True)
except Exception as e:
    print("sem lista de plataformas", e)
ANOS = range(2020, 2027)
def base(r):
    u = r.url_final if isinstance(r.url_final, str) and r.url_final.startswith("http") else r.url
    if not isinstance(u, str): return None
    p = urlparse(u); seg = [s for s in p.path.split("/") if s]
    return f"{p.scheme}://{p.netloc}/{seg[0]}" if seg else None
def coleta(r):
    b = base(r)
    if not b: return []
    s = requests.Session(); s.headers.update(H); out = set()
    try:
        for t in range(4):  # portal APPM às vezes responde 403 por excesso de acessos: espera e tenta de novo
            x = s.get(f"{b}/credores/", timeout=40, verify=False)
            if x.status_code != 403: break
            time.sleep(30 * (t + 1))
        if x.status_code != 200 or "dados_rel_cpfCnpjCredor" not in x.text:
            DBG.append(f"{b} {x.status_code} {'credor' in x.text.lower()}"); return []
    except Exception as e:
        DBG.append(f"{b} erro {type(e).__name__}"); return []
    for ano in ANOS:
        for pg in range(1, 400):
            try: t = s.get(f"{b}/credores", params={"offset": 100, "ano": ano, "page": pg}, timeout=60, verify=False).text
            except Exception: break
            v = [re.sub(r"\D", "", (re.search(r'value=["\']([^"\']*)', tag) or [None, ""])[1]) for tag in re.findall(r"<input[^>]*dados_rel_cpfCnpjCredor[^>]*>", t)]
            if not v: break
            novos = {c for c in v if len(c) == 14}  # só CNPJ
            antes = len(out); out |= {(ano, c) for c in novos}
            if len(v) < 100 or (len(out) == antes and pg > 1): break
    mun = norm(re.sub(r"^Prefeitura Municipal d[eoa]s? ", "", r.entidade, flags=re.I))
    print("ok", r.uf, mun, len(out), flush=True)
    return [{"uf": r.uf, "mun": mun, "ano": a, "cnpj": c, "portal": b} for a, c in out]
DBG = []
L = []
with ThreadPoolExecutor(4) as ex:
    for res in ex.map(coleta, [r for _, r in P.iterrows()]): L += res
D = pd.DataFrame(L)
if len(D): D.to_csv("site_dados/credores_portais.csv.gz", sep=";", index=False, compression="gzip")
rel = [f"# Credores-empresa publicados nos portais das prefeituras (plataforma APPM)\n", f"Prefeituras com portal lido: {D.mun.nunique() if len(D) else 0} · CNPJs distintos: {D.cnpj.nunique() if len(D) else 0}"]
if len(D): rel.append(D.groupby("uf").mun.nunique().to_string())
rel.append("\n## Não lidos (amostra)\n" + "\n".join(DBG[:40]))
open("relatorios/credores_portais.md", "w").write("\n".join(rel)); print("\n".join(rel))
