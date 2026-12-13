"""DF: procura o autor (deputado distrital) de cada emenda nos conjuntos de leis orçamentárias da CLDF."""
import json, requests
UA = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"}
out = ["# DF — autores das emendas\n"]
for pid in ["leis-orcamentarias", "creditos-adicionais"]:
    try:
        res = requests.get("https://dados.cl.df.gov.br/api/3/action/package_search", params={"q": "Orçamentárias" if pid.startswith("leis") else "Créditos", "rows": 5}, headers=UA, timeout=60).json()["result"]["results"]
        for p in res:
            out.append(f"\n## {p['title']}")
            for r in p["resources"]:
                out.append(f"- {r.get('name')} · {r.get('format')} · {r['url']}")
            for r in p["resources"][:40]:
                if "emenda" in (r.get("name", "") + r["url"]).lower() and r["url"].lower().endswith(".json"):
                    js = requests.get(r["url"], headers=UA, timeout=120).json()
                    amostra = js[:2] if isinstance(js, list) else (next((v[:2] for v in js.values() if isinstance(v, list)), js) if isinstance(js, dict) else js)
                    out.append(f"\nAmostra de {r.get('name')}:\n```json\n{json.dumps(amostra, ensure_ascii=False, indent=1)[:2500]}\n```")
                    break
    except Exception as e:
        out.append(f"\n{pid}: {type(e).__name__}: {e}")
open("relatorios/df_autores.md", "w").write("\n".join(out) + "\n")
print("\n".join(out)[:7000])
