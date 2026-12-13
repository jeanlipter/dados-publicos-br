"""Sonda portais de dados abertos dos Tribunais de Contas (gastos das prefeituras)."""
import requests, re
UA = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"}
C = {
 "RN": ["https://dadosabertos.tce.rn.gov.br/", "https://apidadosabertos.tce.rn.gov.br/"],
 "PI": ["https://dadosabertos.tce.pi.gov.br/", "https://sistemas.tce.pi.gov.br/dadosabertos/"],
 "AL": ["https://dadosabertos.tceal.tc.br/", "https://sistemas.tceal.tc.br/dadosabertos/"],
 "SE": ["https://www.tce.se.gov.br/dadosabertos", "https://dadosabertos.tce.se.gov.br/"],
 "MT": ["https://dadosabertos.tce.mt.gov.br/", "https://www.tce.mt.gov.br/dados-abertos"],
 "PR": ["https://servicos.tce.pr.gov.br/TCEPR/Tribunal/Relacon/Dados/", "https://www1.tce.pr.gov.br/conteudo/dados-abertos"],
 "SC": ["https://dadosabertos.tce.sc.gov.br/", "https://servicos.tce.sc.gov.br/dadosabertos/"],
 "GO": ["https://dadosabertos.tcmgo.tc.br/", "https://www.tcmgo.tc.br/dadosabertos/"],
 "BA": ["https://www.tcm.ba.gov.br/dados-abertos/", "https://dadosabertos.tcm.ba.gov.br/"],
 "PA": ["https://www.tcm.pa.gov.br/dados-abertos", "https://dadosabertos.tcm.pa.gov.br/"],
 "RO": ["https://dadosabertos.tce.ro.gov.br/", "https://www.tce.ro.gov.br/dados-abertos/"],
 "TO": ["https://dadosabertos.tceto.tc.br/", "https://www.tceto.tc.br/dados-abertos/"],
 "AC": ["https://dadosabertos.tce.ac.gov.br/", "https://www.tce.ac.gov.br/dados-abertos/"],
 "AM": ["https://dadosabertos.tce.am.gov.br/", "https://www2.tce.am.gov.br/dados-abertos/"],
 "AP": ["https://dadosabertos.tce.ap.gov.br/", "https://www.tce.ap.gov.br/dados-abertos"],
 "RR": ["https://dadosabertos.tcerr.tc.br/", "https://www.tcerr.tc.br/dados-abertos"],
 "MA": ["https://dadosabertos.tcema.tc.br/", "https://www.tcema.tc.br/dados-abertos"],
 "RJ": ["https://dados.tcerj.tc.br/", "https://www.tcerj.tc.br/portalnovo/dados-abertos"],
 "CE": ["https://api-dados-abertos.tce.ce.gov.br/", "https://dadosabertos.tce.ce.gov.br/"],
 "MG": ["https://dadosabertos.tce.mg.gov.br/"],
 "SP-capital": ["https://api.prefeitura.sp.gov.br/", "https://orcamento.sf.prefeitura.sp.gov.br/orcamento/uploads/"],
}
out = ["# Sondagem dos Tribunais de Contas (gastos das prefeituras)\n"]
for uf, urls in C.items():
    for u in urls:
        try:
            r = requests.get(u, headers=UA, timeout=40, allow_redirects=True)
            t = r.text
            links = sorted(set(re.findall(r'href=["\']([^"\']*(?:\.zip|\.csv|\.json|api|dados|download|despes|empenh)[^"\']*)["\']', t, re.I)))[:25]
            titulo = (re.search(r"<title>(.*?)</title>", t, re.S | re.I) or [None, ""])[1].strip()[:80]
            out.append(f"\n## {uf} — {u}\nstatus {r.status_code} · final {r.url} · {len(t):,} bytes · título: {titulo}\n" + "\n".join("- " + l for l in links))
        except Exception as e:
            out.append(f"\n## {uf} — {u}\nERRO {type(e).__name__}: {str(e)[:150]}")
open("relatorios/tces_br_sonda.md", "w").write("\n".join(out) + "\n")
print("\n".join(out)[:3000])
