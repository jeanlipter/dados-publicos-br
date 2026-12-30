# Mural de Contratos do TCE-PI, via paginas publicas de transparenciapiaui.com.br (robots.txt libera /municipios/).
# Guarda somente municipio, CNPJ (pessoa juridica) e ano. Sem nomes e sem CPF.
import requests, re, time, html, unicodedata, pandas as pd
from concurrent.futures import ThreadPoolExecutor
H = {"User-Agent": "Mozilla/5.0 (dados publicos; cadeaemenda)"}
B = "https://transparenciapiaui.com.br"
erros = []
def pega(u):
    for i in range(3):
        try:
            x = requests.get(B + u, headers=H, timeout=60)
            if x.status_code == 200: return x.text
        except Exception: pass
        time.sleep(3 * (i + 1))
    erros.append(u); return ""
def norm(s): return re.sub(r"\s+", " ", unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().upper().replace("-", " ").replace("'", " ")).strip()
slugs = sorted(set(re.findall(r'href="/municipios/([^"/?]+)/', pega("/municipios/"))))
def cidade(s):
    achou, nome, p, ult = set(), "", 1, 1
    while p <= ult and p <= 300:
        t = pega(f"/municipios/{s}/contratos/?ano=&q=&pagina={p}")
        if not nome:
            m = re.search(r"Contratos \(TCE\)\s*[—–-]\s*([^<|]+)", html.unescape(t))
            if m: nome = norm(re.split(r"\s+[—–|]\s+", m[1])[0])
        for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", t, re.S):
            c = re.search(r"\b\d\d\.\d{3}\.\d{3}/\d{4}-\d\d\b", tr)
            if not c: continue
            a = re.search(r"\b(20[12]\d)\b", re.sub(r"<[^>]+>", " ", tr))
            achou.add((re.sub(r"\D", "", c[0]), a[1] if a else ""))
        ult = max([ult] + [int(n) for n in re.findall(r"pagina=(\d+)", t)])
        p += 1; time.sleep(0.2)
    return [("PI", nome, c, a) for c, a in achou if nome]
linhas, vazias = [], 0
with ThreadPoolExecutor(4) as ex:
    for r in ex.map(cidade, slugs):
        linhas += r; vazias += not r
df = pd.DataFrame(linhas, columns=["uf", "mun", "cnpj", "ano"])
df.to_csv("site_dados/pncp_vencedores_mural_pi.csv.gz", sep=";", index=False, compression="gzip")
open("relatorios/mural_pi.md", "w").write(f"# Mural de Contratos TCE-PI\nmunicipios={len(slugs)} sem_linhas={vazias} pares={len(df)} cnpjs={df.cnpj.nunique()} paginas_com_erro={len(erros)}\n")
