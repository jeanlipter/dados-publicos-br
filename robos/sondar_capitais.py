import requests, json, re
UA = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"}
out = ["# Capitais SP e RJ — fontes de gastos\n"]
for base in ["https://dados.prefeitura.sp.gov.br", "https://www.data.rio"]:
    for q in ["empenho", "execucao orcamentaria", "despesa", "pagamento"]:
        try:
            r = requests.get(f"{base}/api/3/action/package_search", params={"q": q, "rows": 15}, headers=UA, timeout=90)
            js = r.json()["result"]
            out.append(f"\n## {base} · “{q}” → {js['count']} conjuntos")
            for p in js["results"]:
                out.append(f"- **{p['name']}** — {p.get('title')} ({len(p.get('resources', []))} arquivos)")
                for rs in p.get("resources", [])[:6]:
                    out.append(f"  - {rs.get('name')} · {rs.get('format')} · {rs.get('url')}")
        except Exception as e:
            out.append(f"\n## {base} · {q} ERRO {type(e).__name__} {str(e)[:150]}")
for u in ["https://contasrio.rio.rj.gov.br/ContasRio/", "https://www.rio.rj.gov.br/web/contasrio/dados-abertos", "https://orcamento.sf.prefeitura.sp.gov.br/orcamento/uploads/", "https://transparencia.prefeitura.sp.gov.br/"]:
    try:
        r = requests.get(u, headers=UA, timeout=90)
        links = sorted(set(re.findall(r'href="([^"]+)"', r.text)))
        out.append(f"\n## {u} → {r.status_code}\n" + "\n".join("- " + l for l in links if re.search(r"dado|abert|csv|zip|xls|despes|empenh|download|execu", l, re.I))[:2500])
    except Exception as e: out.append(f"\n## {u} ERRO {type(e).__name__}")
open("relatorios/sonda_capitais.md", "w").write("\n".join(out))
