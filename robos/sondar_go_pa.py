# Sonda (só estrutura): dados abertos do TCM-GO e do TCM-PA (domínio novo tcmpa.tc.br). Só páginas públicas e seus links.
import re, requests, urllib3
from urllib.parse import urljoin
urllib3.disable_warnings()
H = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia publica)"}
out = []
def ver(u):
    try:
        r = requests.get(u, headers=H, timeout=40, verify=False)
        t = r.text
        lk = sorted(set(urljoin(r.url, h) for h in re.findall(r'(?:href|src)="([^"#]+)"', t)
                        if re.search(r"dados.?abertos|dadosabertos|/api|swagger|empenho|pagamento|credor|despesa|\.csv|\.zip|webservice", h, re.I)))
        out.append("%s -> %s st=%d len=%d" % (u, r.url, r.status_code, len(t)))
        out.extend("    " + x for x in lk[:30])
        out.append("    texto: " + " ".join(re.sub(r"<(script|style).*?</\1>|<[^>]+>", " ", t, flags=re.S).split())[:2500])
        out.extend("    link " + urljoin(r.url, h) for h in re.findall(r'href="([^"#]+)"', t)[:40])
        return lk
    except Exception as e:
        out.append("%s erro %s" % (u, type(e).__name__)); return []
vistos = set()
for base in ["https://ws.tcm.go.gov.br/api/"]:
    for l in ver(base)[:10]:
        if l not in vistos and re.search(r"dados.?abertos|dadosabertos|swagger|webservice", l, re.I):
            vistos.add(l); ver(l)
open("relatorios/sondar_go_pa.md", "w").write("\n".join(out)); print("\n".join(out))
