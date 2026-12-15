import requests, re, html, json
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120"}
out = ["# Garimpeiro — Goiás e Mato Grosso\n"]
for u in ["https://transparencia.go.gov.br/wp-content/uploads/sites/2/painel/emendasParlamentares.php", "https://transparencia.go.gov.br/api-de-dados-abertos/",
          "https://www.transparencia.mt.gov.br/downloads-de-bases", "https://sislog.go.gov.br/EmendasParlamentares/RelatorioIndicacaoAlteracao"]:
    try:
        r = requests.get(u, headers=UA, timeout=120); t = r.text
        links = sorted(set(html.unescape(l) for l in re.findall(r'(?:href|src|url|action)\s*[=:]\s*["\']([^"\']+)["\']', t)))
        ajax = re.findall(r'(?:ajax|fetch|\$\.get|\$\.post|url)\s*[:(]\s*["\']([^"\']+)["\']', t)
        out.append(f"\n## {u} → {r.status_code} {len(t):,}\nAJAX: {ajax[:15]}\n" + "\n".join("- " + l for l in links if re.search(r"emend|api|csv|xls|json|download|base|dados", l, re.I))[:3000])
        out.append("```\n" + re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", t))[:1500] + "\n```")
    except Exception as e: out.append(f"\n## {u} ERRO {type(e).__name__}")
open("relatorios/sonda_go_mt.md", "w").write("\n".join(out))
