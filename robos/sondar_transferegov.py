"""Descobre os endereços reais dos arquivos do Transferegov (a página monta a lista por script)."""
import re, json, requests
from urllib.parse import urljoin
UA = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"}
out = ["# Sonda Transferegov\n"]
base = "https://api-publica.transferegov.gestao.gov.br/"
achados = set()
for pagina in ["downloads", "", "discricionarias", "especiais", "fundoafundo"]:
    u = base + pagina
    try:
        r = requests.get(u, headers=UA, timeout=60)
        out.append(f"\n## {u} -> {r.status_code} {r.headers.get('content-type')} {len(r.text)} chars\n")
        html = r.text
        out.append("```\n" + html[:1500] + "\n```")
        scripts = re.findall(r'<script[^>]+src="([^"]+)"', html)
        for s in scripts:
            js = requests.get(urljoin(u, s), headers=UA, timeout=60).text
            for m in re.findall(r'["\'`]((?:https?://|/)[^"\'`\s]{3,200})["\'`]', js):
                if re.search(r"download|arquivo|csv|zip|api|transferegov|s3|bucket|storage", m, re.I):
                    achados.add(m)
    except Exception as e:
        out.append(f"\n{u}: {type(e).__name__}: {e}")
out.append("\n## Endereços achados nos scripts\n")
out += [f"- {a}" for a in sorted(achados)]
# tenta endpoints comuns de listagem
for c in ["downloads/arquivos", "api/downloads", "downloads/lista", "discricionarias/downloads", "arquivos", "downloads/files"]:
    try:
        r = requests.get(base + c, headers=UA, timeout=30)
        out.append(f"\n- teste {base + c}: {r.status_code} {r.headers.get('content-type')} :: {r.text[:300]!r}")
    except Exception as e:
        out.append(f"\n- teste {base + c}: {e}")
for a in sorted(achados):
    if a.startswith("http") and not re.search(r"\.(js|css|png|svg|woff)", a):
        try:
            r = requests.get(a, headers=UA, timeout=30)
            out.append(f"\n- GET {a}: {r.status_code} {r.headers.get('content-type')} :: {r.text[:400]!r}")
        except Exception as e:
            out.append(f"\n- GET {a}: {e}")
open("relatorios/transferegov_sonda.md", "w").write("\n".join(out) + "\n")
print("\n".join(out)[:8000])
