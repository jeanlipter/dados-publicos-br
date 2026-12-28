# Sonda: endereços dos portais (cadastro PNTP/Atricon) das prefeituras com mais valor sem empresa, e que sistema usam (só estrutura).
import requests, re, urllib3, zipfile, os, io, unicodedata
import pandas as pd
urllib3.disable_warnings()
def norm(s): return re.sub(r"\s+", " ", unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().upper()).strip()
z = zipfile.ZipFile(os.path.expanduser("~/pntp_2026.zip"))
nm = [n for n in z.namelist() if "avalia" in n.lower() and n.lower().endswith((".xlsx", ".csv"))][0]
A = pd.read_excel(z.open(nm)) if nm.endswith("xlsx") else pd.read_csv(z.open(nm), sep=None, engine="python")
A.columns = [c.lower() for c in A.columns]
G = pd.read_csv("site_dados/pix_sem_empresa_por_cidade.csv.gz", sep=";").head(40)
s = requests.Session(); s.headers.update({"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"})
out = []
for _, g in G.iterrows():
    m = A[(A.uf == g.uf) & (A.nome.map(norm).str.contains(norm(g.mun), regex=False)) & (A.esfera.astype(str).str.contains("unic", case=False)) & (A.poder.astype(str).str.contains("xecut", case=False))]
    sites = sorted(set(m.site.dropna().astype(str)))[:2]
    for u in sites:
        try:
            r = s.get(u if u.startswith("http") else "https://" + u, timeout=30, verify=False); t = r.text.lower()
            forn = [f for f in ["fiorilli", "megasoft", "abase", "governa", "futura", "agili", "nucleo", "cr2", "aspec", "scpi", "betha", "ipm", "elotech", "equiplano", "govbr", "portalfacil", "assessorpublico", "template", "sonner", "jcsoftwares", "inova", "conam", "smarapd", "prodata", "publica"] if f in t]
            out.append("%s %s (R$ %.0f mi) → %s %s · sistemas: %s" % (g.uf, g.mun, g.valor_sem_empresa / 1e6, r.url.split("?")[0][:90], r.status_code, forn))
        except Exception as e:
            out.append("%s %s → %s erro %s" % (g.uf, g.mun, u, type(e).__name__))
    if not sites: out.append("%s %s (R$ %.0f mi) → sem site no PNTP" % (g.uf, g.mun, g.valor_sem_empresa / 1e6))
open("relatorios/sondar_lote6.md", "w").write("\n".join(out)); print("\n".join(out))
