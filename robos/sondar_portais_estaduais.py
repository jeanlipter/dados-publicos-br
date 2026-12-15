import requests
UA = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"}
PORTAIS = {"BA": "https://dados.ba.gov.br", "GO": "https://dadosabertos.go.gov.br", "AL": "https://dados.al.gov.br", "SC": "https://dados.sc.gov.br",
           "PA": "https://dados.pa.gov.br", "MT": "https://dados.mt.gov.br", "SE": "https://dados.se.gov.br", "PI": "https://dados.pi.gov.br",
           "RN": "https://dados.rn.gov.br", "RO": "https://dados.ro.gov.br", "TO": "https://dados.to.gov.br", "AC": "https://dados.ac.gov.br",
           "MA": "https://dados.ma.gov.br", "AP": "https://dados.ap.gov.br", "RR": "https://dados.rr.gov.br", "MG": "https://dados.mg.gov.br", "RS": "https://dados.rs.gov.br"}
out = ["# Portais de dados abertos dos estados — emendas parlamentares estaduais\n"]
for uf, b in PORTAIS.items():
    for q in ["emendas parlamentares", "emenda"]:
        try:
            r = requests.get(f"{b}/api/3/action/package_search", params={"q": q, "rows": 8}, headers=UA, timeout=60); js = r.json()["result"]
            out.append(f"\n## {uf} {b} · “{q}” → {js['count']}")
            for p in js["results"]:
                out.append(f"- **{p['name']}** — {p.get('title')}")
                for rs in p.get("resources", [])[:4]: out.append(f"  - {rs.get('name')} · {rs.get('format')} · {rs.get('url')}")
            break
        except Exception as e:
            out.append(f"\n## {uf} {b} · {q} ERRO {type(e).__name__}")
open("relatorios/portais_estaduais.md", "w").write("\n".join(out))
