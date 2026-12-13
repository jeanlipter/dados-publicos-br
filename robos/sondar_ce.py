import re, requests
from urllib.parse import urljoin
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131 Safari/537.36"}
u = "https://transparencia.ce.gov.br/portal-da-transparencia/despesas/emendas-parlamentares"
out = ["# CE — sonda\n"]
h = requests.get(u, headers=UA, timeout=60).text
scripts = re.findall(r'<script[^>]+src="([^"]+)"', h)
out.append("scripts: " + ", ".join(scripts))
achados = set()
for s in scripts:
    try:
        js = requests.get(urljoin(u, s), headers=UA, timeout=60).text
        for m in re.findall(r'["\'`]((?:https?://|/)[^"\'`\s]{3,200})["\'`]', js):
            if re.search(r"emenda|api|json|csv|download|graphql", m, re.I): achados.add(m)
    except Exception as e:
        out.append(f"{s}: {e}")
out.append("\n".join(f"- {a}" for a in sorted(achados)[:120]))
for t in ["https://transparencia.ce.gov.br/api/v1/emendas-parlamentares", "https://api-dados-abertos.cearatransparente.ce.gov.br/transparencia/emendas_parlamentares",
          "https://cearatransparente.ce.gov.br/portal-da-transparencia/despesas/emendas-parlamentares.json"]:
    try:
        r = requests.get(t, headers=UA, timeout=30); out.append(f"- teste {t}: {r.status_code} {r.headers.get('content-type')} {r.text[:200]!r}")
    except Exception as e:
        out.append(f"- teste {t}: {e}")
open("relatorios/ce_sonda.md", "w").write("\n".join(out) + "\n")
print("\n".join(out)[:6000])
