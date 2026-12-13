"""Procura dados abertos de gastos municipais nos Tribunais ainda não testados (SE, AL, PI, MA, TO, ES, GO, CE, AM, MS, SC)."""
import requests, re
UA = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"}
C = {
 "SE": ["https://www.tce.se.gov.br/", "https://dados.tce.se.gov.br/", "https://transparencia.tce.se.gov.br/"],
 "AL": ["https://www.tceal.tc.br/", "https://dados.tceal.tc.br/", "https://sistemas.tceal.tc.br/"],
 "PI": ["https://www.tcepi.tc.br/", "https://dados.tcepi.tc.br/", "https://sistemas.tcepi.tc.br/"],
 "MA": ["https://tce-api.apps.tcema.tc.br/swagger-ui/index.html", "https://www.tcema.tc.br/"],
 "TO": ["https://www.tceto.tc.br/", "https://dados.tceto.tc.br/"],
 "ES": ["https://dados.es.gov.br/organization/tribunal-de-contas-do-estado-do-espirito-santo-tce-es", "https://www.tcees.tc.br/"],
 "GO": ["https://www.tcmgo.tc.br/", "https://ws.tcm.go.gov.br/"],
 "CE": ["https://www.tce.ce.gov.br/", "https://api-dados-abertos.tce.ce.gov.br/"],
 "AM": ["https://www2.tce.am.gov.br/", "https://transparencia.tce.am.gov.br/"],
 "MS": ["https://www.tce.ms.gov.br/", "https://dados.tce.ms.gov.br/"],
}
out = ["# Tribunais ainda não testados — o que se alcança a partir do GitHub\n"]
for uf, urls in C.items():
    for u in urls:
        try:
            r = requests.get(u, headers=UA, timeout=40)
            t = r.text
            links = sorted(set(re.findall(r'href=["\']([^"\']*(?:dados|abert|api|download|despes|empenh|swagger|\.zip|\.csv)[^"\']*)["\']', t, re.I)))[:30]
            out.append(f"\n## {uf} — {u}\nstatus {r.status_code} · {len(t):,} bytes\n" + "\n".join("- " + l for l in links))
        except Exception as e:
            out.append(f"\n## {uf} — {u}\nERRO {type(e).__name__}: {str(e)[:120]}")
open("relatorios/tces_restantes.md", "w").write("\n".join(out) + "\n")
