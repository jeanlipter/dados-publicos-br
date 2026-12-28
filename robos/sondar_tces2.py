# Sonda 2 (só estrutura): API de dados abertos do TCE-RN, página de dados abertos do TCE-PI, Sagres do TCE-SE.
import re, requests, urllib3, json
from urllib.parse import urljoin
urllib3.disable_warnings()
H = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia publica)"}
def ver(u, pat=r"despes|empenh|pagament|liquid|credor|fornec|api|swagger|csv|json|download|dados"):
    try:
        r = requests.get(u, headers=H, timeout=45, verify=False); t = r.text
        lk = sorted(set(urljoin(r.url, h) for h in re.findall(r'(?:href|src)="([^"#]+)"', t) if re.search(pat, h, re.I)))[:25]
        print("%s st=%d len=%d ini=%s\n   links=%s" % (u, r.status_code, len(t), re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", t))[:300], lk))
        if t.strip().startswith("{") and "paths" in t:
            print("   PATHS:", [p for p in json.loads(t)["paths"]][:80])
    except Exception as e:
        print(u, "erro", type(e).__name__)
for u in ("https://apidadosabertos.tce.rn.gov.br/", "https://apidadosabertos.tce.rn.gov.br/swagger/v1/swagger.json", "https://apidadosabertos.tce.rn.gov.br/swagger",
          "https://apidadosabertos.tce.rn.gov.br/Help", "https://apidadosabertos.tce.rn.gov.br/api", "https://apidadosabertos.tce.rn.gov.br/swagger/index.html",
          "https://www.tcepi.tc.br/portaldacidadania/dados-abertos", "https://www.tcese.tc.br/sagres-producao/"):
    ver(u)
