import requests, re
UA = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"}
out = ["# TO e GO — sondagem\n"]
for nome, u in [("TO", "https://portaldocidadao.tce.to.gov.br/estadomunicipios/index"), ("TO2", "https://portaldocidadao.tce.to.gov.br/"),
                ("GO", "https://www.tcmgo.tc.br/pentaho/api/repos/cidadao/app/index.html"), ("GO2", "https://www.tcmgo.tc.br/site/portal-da-transparencia/dados-abertos/"),
                ("GO3", "https://www.tcmgo.tc.br/dadosabertos/"), ("SC", "https://servicos.tcesc.tc.br/endpoints-portal-transparencia/municipios.php")]:
    try:
        r = requests.get(u, headers=UA, timeout=90); t = r.text
        links = sorted(set(re.findall(r'(?:href|src|url)\s*[=:]\s*["\']([^"\']+)["\']', t)))
        out.append(f"\n## {nome} {u} → {r.status_code} {len(t):,}\n```\n{t[:600]}\n```\n" + "\n".join("- " + l for l in links if re.search(r"dado|abert|api|csv|zip|xls|json|despes|empenh|download|remessa|municip", l, re.I))[:3000])
    except Exception as e: out.append(f"\n## {nome} ERRO {type(e).__name__} {e}"[:300])
open("relatorios/to_go_sonda.md", "w").write("\n".join(out) + "\n")
