# Sonda (só estrutura): diário oficial da FAMEM (MA) e diários de associações de municípios (PI, BA, AL, TO) — há lista pública de edições em PDF?
import re, requests, urllib3
from urllib.parse import urljoin
urllib3.disable_warnings()
H = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia publica)"}
for u in ("https://www.famem.org.br/", "https://www.famem.org.br/diario-oficial", "https://www.diariooficial.famem.org.br/",
          "https://www.diarioficialdosmunicipios.org/", "https://www.diariomunicipal.com.br/famem/", "https://www.diariomunicipal.com.br/appm/",
          "https://www.diariomunicipal.com.br/ama/", "https://www.diariomunicipal.com.br/atm/", "https://doem.org.br/ba/", "https://www.diariooficialdosmunicipios.org/"):
    try:
        r = requests.get(u, headers=H, timeout=40, verify=False); t = r.text
        lk = sorted(set(urljoin(r.url, h) for h in re.findall(r'href="([^"#]+)"', t) if re.search(r"diario|edic|pdf|pesquis|busca|ato", h, re.I)))[:20]
        print("==", u, "->", r.url, "st", r.status_code, "len", len(t), "captcha", bool(re.search(r"captcha", t, re.I)))
        print("   links:", lk)
    except Exception as e:
        print("==", u, "erro", type(e).__name__)
