"""MG: descobre o que o portal de dados abertos do TCE-MG oferece (despesas das 853 prefeituras)."""
import re, requests
UA = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"}
out = ["# TCE-MG — dados abertos\n"]
for u in ["https://dadosabertos.tce.mg.gov.br/", "https://dadosabertos.tce.mg.gov.br/api/3/action/package_list"]:
    try:
        r = requests.get(u, headers=UA, timeout=60)
        out.append(f"\n## {u} -> {r.status_code} {r.headers.get('content-type')} {len(r.text)} chars")
        links = sorted(set(re.findall(r'href="([^"]+)"', r.text)))
        out.append("\n".join(f"- {l}" for l in links if re.search(r"despes|empenh|pagament|zip|csv|munic|ano|download|dataset|arquivo", l, re.I))[:6000])
        if "json" in (r.headers.get("content-type") or ""): out.append(r.text[:3000])
    except Exception as e:
        out.append(f"{u}: {e}")
open("relatorios/tce_mg_sonda.md", "w").write("\n".join(out) + "\n")
print("\n".join(out)[:6000])
