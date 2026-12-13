"""SP: procura (1) gastos da capital paulista e (2) execução do orçamento do Estado em dados abertos."""
import requests
UA = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"}
out = ["# SP — fontes extras\n"]
for base, qs in [("http://dados.prefeitura.sp.gov.br", ["empenho", "despesa", "execução orçamentária", "emenda"]),
                 ("https://dadosabertos.sp.gov.br", ["despesa", "empenho", "execução orçamentária", "transferências municípios", "convênios municípios"])]:
    out.append(f"\n## {base}")
    for q in qs:
        try:
            js = requests.get(base + "/api/3/action/package_search", params={"q": q, "rows": 10}, headers=UA, timeout=60).json()["result"]
            out.append(f"\n### busca '{q}': {js['count']} conjuntos")
            for p in js["results"]:
                rs = p.get("resources", [])
                fm = sorted({(r.get("format") or "?").upper() for r in rs})
                ex = next((r.get("url") for r in rs if r.get("url")), "")
                out.append(f"- {p['title']} · {len(rs)} arquivos ({', '.join(fm)}) · {base}/dataset/{p['name']} · ex.: {ex[:150]}")
        except Exception as e:
            out.append(f"- '{q}': erro {e}")
open("relatorios/sp_fontes_extra.md", "w").write("\n".join(out) + "\n")
print("\n".join(out))
