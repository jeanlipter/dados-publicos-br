"""Descobre os endereços reais dos arquivos e da API do Transferegov."""
import re, json, requests
UA = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"}
base = "https://api-publica.transferegov.gestao.gov.br/"
out = ["# Sonda Transferegov\n"]
html = requests.get(base + "downloads", headers=UA, timeout=60).text
urls = sorted(set(re.findall(r'(?:https?:)?//[A-Za-z0-9.\-]+(?:/[^"\'`\s<>()\\]*)?', html)))
out.append("## URLs dentro da página de downloads\n")
out += [f"- {u}" for u in urls if not re.search(r"w3\.org|googletag|gstatic|fonts\.|youtube|schema\.org|jsdelivr", u)][:200]
for ctx in re.finditer(r"(fetch\(|axios|\.csv|\.zip|downloads?/)", html):
    out.append("  …" + html[max(0, ctx.start() - 150):ctx.start() + 200].replace("\n", " ") + "…")
    if len(out) > 400: break
for mod in ["discricionarias", "especiais", "fundoafundo", "parcerias"]:
    for cand in ["openapi.json", "docs/openapi.json", "api/openapi.json"]:
        r = requests.get(f"{base}{mod}/{cand}", headers=UA, timeout=60)
        if r.ok and r.text.lstrip().startswith("{"):
            spec = r.json()
            out.append(f"\n## {mod} ({cand}) — {spec.get('info',{}).get('title')}\n")
            for p, ops in spec.get("paths", {}).items():
                for m, op in ops.items():
                    params = ",".join(x.get("name","") for x in op.get("parameters", []))
                    out.append(f"- {m.upper()} {mod}{p} ({params}) — {op.get('summary','')}")
            break
    else:
        out.append(f"\n## {mod}: sem openapi")
open("relatorios/transferegov_sonda.md", "w").write("\n".join(out) + "\n")
print("\n".join(out)[:6000])
