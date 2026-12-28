# Descobre, no site de cada prefeitura que ainda tem pagamento de emenda PIX sem empresa, qual sistema de portal ela usa
# (SCPI, APPM, Aspec, Fiorilli, Megasoft, Governa, Agili, Elotech, Betha, IPM...). Guarda só o endereço do portal.
import re, requests, unicodedata, urllib3, zipfile, os
import pandas as pd
from urllib.parse import urlparse
from concurrent.futures import ThreadPoolExecutor
urllib3.disable_warnings()
H = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia publica)"}
PLAT = {"scpi": r"scpiweb\.com\.br", "appm": r"/[a-z]+/(?:credores|empenho|despesas)/?$", "aspec": r"aspec|administracaotransparente",
        "fiorilli": r"versaojson|siafic|fiorilli|:80[0-9]{2}/transparencia", "megasoft": r"megasofttransparencia", "governa": r"governa|portaltransparencia\.gov\.br/?$",
        "agili": r"agilizabr|agili", "elotech": r"elotech|oxy\.elotech", "betha": r"betha", "ipm": r"atende\.net", "cr2": r"portalcr2",
        "sisvetor": r"sisvetor", "prodata": r"prodataweb", "gp": r"gp\.srv\.br", "7focus": r"7focus|portal-empenhos", "template": r"templatetecnologia"}


def slug(n):
    return re.sub(r"[^a-z]", "", unicodedata.normalize("NFKD", str(n)).encode("ascii", "ignore").decode().lower())


def norm(s):
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().upper()).strip()


G = pd.read_csv("site_dados/pix_sem_empresa_por_cidade.csv.gz", sep=";")
G = G[~G.mun.str.startswith("ESTADO")]
SITES = {}
try:
    z = zipfile.ZipFile(os.path.expanduser("~/pntp_2026.zip"))
    nm = [n for n in z.namelist() if "avalia" in n.lower() and n.lower().endswith((".xlsx", ".csv"))][0]
    A = pd.read_excel(z.open(nm)) if nm.endswith("xlsx") else pd.read_csv(z.open(nm), sep=None, engine="python")
    A.columns = [c.lower() for c in A.columns]
    A = A[A.esfera.astype(str).str.contains("unic", case=False) & A.poder.astype(str).str.contains("xecut", case=False)]
    for u, n, s in zip(A.uf, A.nome, A.site):
        SITES.setdefault((u, norm(re.sub(r"^(Prefeitura Municipal|Município) d[eoa]s? ", "", str(n), flags=re.I))), str(s))
except Exception as e:
    print("sem PNTP", e)


def olha(r):
    uf, mun = r.uf, r.mun
    cands = [SITES.get((uf, mun)), f"https://www.{slug(mun)}.{uf.lower()}.gov.br/", f"https://{slug(mun)}.{uf.lower()}.gov.br/"]
    achou = {}
    for c in [c for c in cands if c and c != "nan"]:
        try:
            x = requests.get(c if c.startswith("http") else "https://" + c, headers=H, timeout=25, verify=False)
        except Exception:
            continue
        links = re.findall(r'href="(https?://[^"]+|/[^"]+)"', x.text) + [x.url]
        for h in links:
            for p, rx in PLAT.items():
                if re.search(rx, h, re.I) and p not in achou:
                    u = h if h.startswith("http") else f"{urlparse(x.url).scheme}://{urlparse(x.url).netloc}{h}"
                    achou[p] = u.split("?")[0][:200]
        if achou:
            break
    return [{"uf": uf, "mun": mun, "valor_sem_empresa": r.valor_sem_empresa, "plataforma": p, "endereco": u} for p, u in achou.items()] or \
           [{"uf": uf, "mun": mun, "valor_sem_empresa": r.valor_sem_empresa, "plataforma": "nao_identificada", "endereco": ""}]


with ThreadPoolExecutor(24) as ex:
    L = [l for ls in ex.map(olha, [r for _, r in G.iterrows()]) for l in ls]
D = pd.DataFrame(L)
D.to_csv("site_dados/plataformas_prefeituras_sem_empresa.csv.gz", sep=";", index=False, compression="gzip")
R = D.groupby("plataforma").agg(prefeituras=("mun", "nunique"), valor=("valor_sem_empresa", "sum")).sort_values("valor", ascending=False)
R["valor"] = (R.valor / 1e6).round(1)
open("relatorios/plataformas_descobre.md", "w").write("# Sistemas de portal das prefeituras com emenda PIX ainda sem empresa (R$ mi)\n\n" + R.to_string())
print(R.to_string())
