import requests, io, zipfile
UA = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"}
out = ["# ES — empenhos dos municípios (TCE-ES)\n"]
p = requests.get("https://dados.es.gov.br/api/3/action/package_show", params={"id": "tcees-empenho"}, headers=UA, timeout=120).json()["result"]
for r in p["resources"]:
    out.append(f"- {r.get('name')} · {r.get('format')} · {r.get('url')}")
alvo = [r for r in p["resources"] if "2025" in (r.get("name") or "") + (r.get("url") or "")][:1]
for r in alvo:
    b = requests.get(r["url"], headers=UA, timeout=600).content
    out.append(f"\n## amostra {r['name']} ({len(b):,} bytes)")
    if b[:2] == b"PK":
        z = zipfile.ZipFile(io.BytesIO(b)); n = z.namelist()[0]; b = z.read(n)[:3000]; out.append(f"zip: {z.namelist()[:5]}")
    out.append("```\n" + b[:2500].decode("utf-8", "replace") + "\n```")
open("relatorios/es_empenhos_sonda.md", "w").write("\n".join(out) + "\n")
