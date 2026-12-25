# Sonda 2 dos tribunais de contas dos estados que faltam (a partir do Brasil): páginas de dados abertos e links de despesa/empenho
import requests, re, urllib3
urllib3.disable_warnings()
S = requests.Session(); S.headers["User-Agent"] = "Mozilla/5.0"
URLS = {"BA": ["https://www.tcm.ba.gov.br/dados-abertos/", "https://www.tcm.ba.gov.br/portal-da-cidadania/", "https://dadosabertos.tcm.ba.gov.br/"],
 "PA": ["https://www.tcm.pa.gov.br/dados-abertos", "https://dadosabertos.tcm.pa.gov.br/", "https://www.tcm.pa.gov.br/portal-dos-jurisdicionados"],
 "PI": ["https://www.tce.pi.gov.br/dados-abertos/", "https://dadosabertos.tce.pi.gov.br/", "https://sistemas.tce.pi.gov.br/"],
 "SE": ["https://www.tce.se.gov.br/dados-abertos", "https://dadosabertos.tce.se.gov.br/", "https://www.tce.se.gov.br/"],
 "AL": ["https://dadosabertos.tceal.tc.br/", "https://www.tceal.tc.br/dados-abertos", "https://www.tceal.tc.br/"],
 "MT": ["https://dadosabertos.tce.mt.gov.br/", "https://www.tce.mt.gov.br/dados-abertos", "https://radar.tce.mt.gov.br/"],
 "RO": ["https://dadosabertos.tce.ro.gov.br/", "https://www.tcero.tc.br/dados-abertos/", "https://transparencia.tcero.tc.br/"],
 "AC": ["https://www.tce.ac.gov.br/dados-abertos", "https://dadosabertos.tce.ac.gov.br/"],
 "RR": ["https://www.tcerr.tc.br/dados-abertos", "https://dadosabertos.tcerr.tc.br/"],
 "SC": ["https://www.tcesc.tc.br/dados-abertos", "https://dadosabertos.tce.sc.gov.br/"]}
out = ["# Sonda 2 TCEs (Brasil)\n"]
for uf, us in URLS.items():
    for u in us:
        try:
            r = S.get(u, timeout=60, verify=True)
            ok = "ssl ok"
        except requests.exceptions.SSLError:
            try: r = S.get(u, timeout=60, verify=False); ok = "SSL INVÁLIDO"
            except Exception as e: out.append(f"## {uf} {u} → ERRO {type(e).__name__}"); continue
        except Exception as e:
            out.append(f"## {uf} {u} → ERRO {type(e).__name__}"); continue
        links = sorted(set(re.findall(r'href="([^"#]{4,220})"', r.text)))
        k = [l for l in links if re.search(r"empenh|despes|pagament|credor|fornecedor|csv|zip|json|api|dados", l, re.I)]
        out.append(f"## {uf} {u} → {r.status_code} {len(r.text):,} {ok} final={r.url}\n" + "\n".join("- " + l for l in k[:30]))
open("relatorios/sondar_tces2.md", "w").write("\n".join(out))
