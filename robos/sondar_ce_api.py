"""Lê a documentação das APIs de dados abertos que responderam ao GitHub (CE, SE, AM, PI, ES)."""
import requests, re, json
UA = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"}
out = ["# APIs de dados abertos dos Tribunais — rotas\n"]
def tenta(nome, urls):
    for u in urls:
        try:
            r = requests.get(u, headers=UA, timeout=60)
            ct = r.headers.get("content-type", "")
            out.append(f"\n## {nome} — {u} → {r.status_code} {ct} {len(r.content):,}")
            if "json" in ct or r.text.strip().startswith("{"):
                js = r.json()
                if isinstance(js, dict) and "paths" in js:
                    for p, ms in js["paths"].items():
                        for m, d in ms.items():
                            prm = [x.get("name") for x in d.get("parameters", []) if isinstance(x, dict)]
                            out.append(f"- {m.upper()} {p} · {prm}")
                else:
                    out.append("```\n" + json.dumps(js, ensure_ascii=False)[:2500] + "\n```")
            else:
                links = sorted(set(re.findall(r'href=["\']([^"\']+)["\']', r.text)))
                out.append("\n".join("- " + l for l in links if any(k in l.lower() for k in ["api", "json", "csv", "zip", "despes", "empenh", "pagament", "dados", "swagger", "sim/"]))[:3000])
        except Exception as e:
            out.append(f"\n## {nome} — {u}: ERRO {type(e).__name__} {str(e)[:150]}")
tenta("CE", ["https://api-dados-abertos.tce.ce.gov.br/", "https://api-dados-abertos.tce.ce.gov.br/sim/", "https://api-dados-abertos.tce.ce.gov.br/sim/swagger.json", "https://api-dados-abertos.tce.ce.gov.br/openapi.json", "https://api-dados-abertos.tce.ce.gov.br/docs"])
tenta("SE", ["https://www.tce.se.gov.br/visualizadorRelatorios/swagger/docs/v1"])
tenta("AM", ["https://econtasapi.tce.am.gov.br/v3/api-docs", "https://econtasapi.tce.am.gov.br/v2/api-docs"])
tenta("PI", ["https://www.tcepi.tc.br/portaldacidadania/dados-abertos"])
tenta("ES", ["https://www.tcees.tc.br/portal-da-transparencia/dados-abertos/"])
open("relatorios/apis_tces2.md", "w").write("\n".join(out) + "\n")
