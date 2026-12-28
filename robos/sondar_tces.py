# Sonda (só estrutura): páginas de dados abertos dos Tribunais de Contas dos estados que ainda faltam.
import re, requests, urllib3
from urllib.parse import urljoin
urllib3.disable_warnings()
H = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia publica)"}
T = {"GO-TCM": "https://www.tcmgo.tc.br/", "MT": "https://www.tce.mt.gov.br/", "TO": "https://www.tceto.tc.br/", "PI": "https://www.tcepi.tc.br/",
     "AL": "https://www.tceal.tc.br/", "BA-TCM": "https://www.tcm.ba.gov.br/", "RN": "https://www.tce.rn.gov.br/", "SC": "https://www.tcesc.tc.br/",
     "RO": "https://www.tce.ro.gov.br/", "PA-TCM": "https://www.tcm.pa.gov.br/", "SE": "https://www.tce.se.gov.br/", "MA": "https://www.tcema.tc.br/",
     "RR": "https://www.tcerr.tc.br/", "AC": "https://www.tce.ac.gov.br/", "MS": "https://www.tce.ms.gov.br/", "ES": "https://www.tcees.tc.br/"}
out = []
for k, u in T.items():
    try:
        r = requests.get(u, headers=H, timeout=40, verify=False); t = r.text
        lk = sorted(set(urljoin(r.url, h) for h in re.findall(r'href="([^"#]+)"', t)
                        if re.search(r"dados.?abertos|dadosabertos|/api|open.?data|despesa|sagres|sicap|aplic|radar|siga|painel|consulta", h, re.I)))[:15]
        out.append("%s %s st=%d -> %s" % (k, r.url, r.status_code, lk))
    except Exception as e:
        out.append("%s %s erro %s" % (k, u, type(e).__name__))
open("relatorios/sondar_tces.md", "w").write("\n".join(out)); print("\n".join(out))
