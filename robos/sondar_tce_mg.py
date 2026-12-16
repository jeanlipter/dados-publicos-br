"""MG: descobre o que o portal de dados abertos do TCE-MG oferece (despesas das 853 prefeituras)."""
import os, re, sys, json, requests
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cadeia_ssl import pacote_para
UA = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"}
H = "dadosabertos.tce.mg.gov.br"
V = pacote_para(H)
out = ["# TCE-MG — dados abertos\n"]
for u in [f"https://{H}/", f"https://{H}/api/3/action/package_list", f"https://{H}/api/3/action/package_search?rows=50"]:
    try:
        r = requests.get(u, headers=UA, timeout=60, verify=V)
        out.append(f"\n## {u} -> {r.status_code} {r.headers.get('content-type')} {len(r.text)} chars")
        if "json" in (r.headers.get("content-type") or ""):
            j = r.json().get("result")
            if isinstance(j, dict) and "results" in j:
                for p in j["results"]:
                    out.append(f"- **{p['name']}**: {p.get('title')} — {len(p.get('resources', []))} arquivos")
                    for res in p.get("resources", [])[:6]:
                        out.append(f"  - {res.get('name')} | {res.get('format')} | {res.get('url')}")
            else:
                out.append(json.dumps(j, ensure_ascii=False)[:3000])
        else:
            links = sorted(set(re.findall(r'href="([^"]+)"', r.text)))
            out.append("\n".join(f"- {l}" for l in links)[:4000])
    except Exception as e:
        out.append(f"{u}: {e}")
open("relatorios/tce_mg_sonda.md", "w").write("\n".join(out) + "\n")
print("\n".join(out)[:6000])
