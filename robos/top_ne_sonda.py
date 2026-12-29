# Os maiores entes sem empresa (50% do valor que falta): para cada um, acha o portal de transparência a partir do site oficial
# e anota o sistema e se as páginas de despesa/pagamento mostram CNPJ. Só estrutura: não guarda nomes nem CPFs.
import re, requests, urllib3, unicodedata, zipfile, os
import pandas as pd
from urllib.parse import urlparse, urljoin
from concurrent.futures import ThreadPoolExecutor
urllib3.disable_warnings()
H = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia publica)"}
N = 400
G = pd.read_csv("site_dados/pix_sem_empresa_por_cidade.csv.gz", sep=";"); G = G[G.uf.isin(["BA", "PI", "TO", "AL"])].sort_values("valor_sem_empresa", ascending=False).head(N)
def slug(n): return re.sub(r"[^a-z]", "", unicodedata.normalize("NFKD", str(n)).encode("ascii", "ignore").decode().lower())
def norm(s): return re.sub(r"\s+", " ", unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().upper()).strip()
SITES = {}
try:
    z = zipfile.ZipFile(os.path.expanduser("~/pntp_2026.zip"))
    nm = [n for n in z.namelist() if "avalia" in n.lower() and n.lower().endswith((".xlsx", ".csv"))][0]
    A = pd.read_excel(z.open(nm)) if nm.endswith("xlsx") else pd.read_csv(z.open(nm), sep=None, engine="python")
    A.columns = [c.lower() for c in A.columns]
    for u, n, s in zip(A.uf, A.nome, A.site):
        SITES.setdefault((u, norm(re.sub(r"^(Prefeitura Municipal|Município|Governo do Estado) d[eoa]s? ", "", str(n), flags=re.I))), str(s))
except Exception as e:
    print("sem PNTP", e)
SIST = {"fiorilli": r"fiorilli|versaojson|siafic", "betha": r"betha", "ipm": r"atende\.net", "governa": r"governancabrasil|governa\.", "cr2": r"portalcr2",
        "aspec": r"aspec|administracaotransparente", "agili": r"agili", "elotech": r"elotech", "scpi": r"scpi", "appm": r"/credores", "megasoft": r"megasoft",
        "conam": r"conam", "sonner": r"sonner", "tecnosweb": r"tecnos", "egov": r"egov", "assessorpublico": r"assessorpublico", "portalfacil": r"portalfacil",
        "municipalnet": r"municipalnet", "pronim": r"pronim|govbr", "sigep": r"sigep", "transparenciadigital": r"transparenciadigital"}
def get(u):
    try:
        r = requests.get(u, headers=H, timeout=30, verify=False, allow_redirects=True); return r.url, r.text
    except Exception as e:
        return u, ""
def um(r):
    mun = r.mun.replace("ESTADO D", "").strip()
    cands = [SITES.get((r.uf, r.mun)), "https://www.%s.%s.gov.br/" % (slug(r.mun), r.uf.lower()), "https://%s.%s.gov.br/" % (slug(r.mun), r.uf.lower())]
    home, t = "", ""
    for c in [c for c in cands if c and c != "nan"]:
        home, t = get(c if c.startswith("http") else "https://" + c)
        if t: break
    links = re.findall(r'href="([^"#]+)"', t)
    tr = [urljoin(home, h) for h in links if re.search(r"transpar|despes|pagament|credor|fornecedor", h, re.I)][:6]
    vistos, sist, cnpj_pag, ok = set(), set(), 0, 0
    for u in tr:
        fu, tt = get(u)
        if not tt: continue
        ok += 1
        alvo = (fu + " " + " ".join(re.findall(r'(?:href|src)="([^"]+)"', tt)[:400])).lower()
        for k, p in SIST.items():
            if re.search(p, alvo): sist.add(k)
        vistos.add(urlparse(fu).netloc)
        cnpj_pag = max(cnpj_pag, len(re.findall(r"\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}", tt)))
    return {"uf": r.uf, "mun": r.mun, "mi": round(r.valor_sem_empresa / 1e6, 1), "home": home if t else "SEM SITE", "paginas_ok": ok,
            "hosts": " ".join(sorted(vistos))[:200], "sistemas": " ".join(sorted(sist)), "cnpjs_na_pagina": cnpj_pag}
with ThreadPoolExecutor(12) as ex:
    R = pd.DataFrame(list(ex.map(um, G.itertuples())))
R.to_csv("site_dados/top_entes_portais_ne.csv.gz", sep=";", index=False, compression="gzip")
txt = "# Maiores entes sem empresa — portal e sistema\n\n" + R.to_string(index=False)
open("relatorios/top_entes_portais_ne.md", "w").write(txt); print(txt)
