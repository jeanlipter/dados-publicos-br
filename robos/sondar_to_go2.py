# Sonda 2 TO/GO a partir do Brasil: endereços candidatos de dados abertos dos tribunais de contas
import requests, re
URLS = ["https://www.tce.to.gov.br/sistemas", "https://www.tce.to.gov.br/transparencia", "https://app.tce.to.gov.br/",
        "https://www.tceto.tc.br/", "https://dadosabertos.tce.to.gov.br/", "https://www.tce.to.gov.br/dados-abertos",
        "https://portaldocidadao.tce.to.gov.br/", "https://cidadao.tce.to.gov.br/",
        "https://ws.tcm.go.gov.br/", "https://www.tcmgo.tc.br/dadosabertos", "https://dados.tcmgo.tc.br/",
        "https://www.tcmgo.tc.br/site/dados-abertos/", "https://www.tcmgo.tc.br/pentaho/api/repos/cidadao/app/index.html",
        "https://www.tcmgo.tc.br/portalcidadao/", "https://www.tcmgo.tc.br/site/portal-do-cidadao/"]
out = ["# Sonda 2 TO/GO (Brasil)\n"]
for u in URLS:
    try:
        r = requests.get(u, timeout=60, headers={"User-Agent": "Mozilla/5.0"})
        links = sorted(set(re.findall(r'href="([^"#]{4,200})"', r.text)))
        k = [l for l in links if re.search(r"dado|abert|despes|empenh|api|cidad|transpar|download|csv|json", l, re.I)]
        out.append(f"## {u} → {r.status_code} {len(r.text):,} final={r.url}\n" + "\n".join("- " + l for l in k[:40]))
    except Exception as e:
        out.append(f"## {u} → ERRO {type(e).__name__}: {str(e)[:150]}")
open("relatorios/sondar_to_go2.md", "w").write("\n".join(out))
