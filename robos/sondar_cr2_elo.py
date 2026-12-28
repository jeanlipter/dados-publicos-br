# Sonda (só estrutura): Cr2 (portalcr2.com.br) e Elotech (oxy) — há lista pública de despesas/credores com CNPJ?
import re, requests, urllib3
import pandas as pd
urllib3.disable_warnings()
H = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia publica)"}
D = pd.read_csv("site_dados/plataformas_prefeituras_sem_empresa.csv.gz", sep=";", dtype=str)
out = ["# Sonda Cr2 / Elotech", ""]
def ver(u):
    try:
        x = requests.get(u, headers=H, timeout=40, verify=False); t = x.text
        lk = sorted(set(h for h in re.findall(r'href="([^"]+)"', t) if re.search(r"despes|credor|fornec|empenh|pagament|dados", h, re.I)))[:12]
        api = sorted(set(re.findall(r'["\'](/?[A-Za-z0-9_\-/]*api[A-Za-z0-9_\-/]*)["\']', t)))[:8]
        out.append("%s st=%d len=%d cnpj=%d links=%s api=%s" % (u, x.status_code, len(t), t.lower().count("cnpj"), lk, api))
    except Exception as e:
        out.append("%s erro %s" % (u, type(e).__name__))
cr = D[D.plataforma == "cr2"].head(3)
for u in cr.endereco: ver(u)
for p in ("/despesas", "/despesa", "/credores", "/pagamentos", "/empenhos", "/dados-abertos"):
    ver("https://www.portalcr2.com.br" + p)
el = D[(D.plataforma == "elotech") & D.endereco.str.contains("portaltransparencia")].head(2)
for u in el.endereco:
    b = re.match(r"(https?://[^/]+)", u)[1]
    for p in ("/portaltransparencia/", "/portaltransparencia-api/", "/portaltransparencia-api/api/", "/portaltransparencia-api/swagger-ui.html",
              "/portaltransparencia-api/v2/api-docs", "/portaltransparencia-api/api/despesas/credores"):
        ver(b + p)
open("relatorios/sondar_cr2_elo.md", "w").write("\n".join(out)); print("\n".join(out))
