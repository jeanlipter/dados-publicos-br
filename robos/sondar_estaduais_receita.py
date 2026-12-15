import requests, re, html
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120"}
out = ["# Garimpeiro (páginas de emendas estaduais) + Receita (endereço dos arquivos do CNPJ)\n"]
PAG = {"GO": "https://transparencia.go.gov.br/emendas-parlamentares-de-goias/", "AC": "https://transparencia.ac.gov.br/conteudo/emendas-parlamentares-estaduais/",
       "SC": "https://www.sef.sc.gov.br/transparencias/emendas-parlamentares-estaduais", "PR": "https://www.fazenda.pr.gov.br/Pagina/Consulta-de-Emendas-Parlamentares",
       "MT": "https://www.transparencia.mt.gov.br/emendas-parlamentares"}
for uf, u in PAG.items():
    try:
        r = requests.get(u, headers=UA, timeout=90); t = r.text
        links = sorted(set(html.unescape(l) for l in re.findall(r'(?:href|src|data-url|url)\s*[=:]\s*["\']([^"\']+)["\']', t)))
        bons = [l for l in links if re.search(r"\.csv|\.xlsx?|\.json|\.zip|api|dados|download|powerbi|lookerstudio|datastudio|emenda", l, re.I)]
        out.append(f"\n## {uf} {u} → {r.status_code} {len(t):,}\n" + "\n".join("- " + l for l in bons[:40]))
    except Exception as e: out.append(f"\n## {uf} ERRO {type(e).__name__}")
for u in ["https://arquivos.receitafederal.gov.br/dados/cnpj/dados_abertos_cnpj/", "https://arquivos.receitafederal.gov.br/dados/cnpj/", "https://arquivos.receitafederal.gov.br/index.php/s/gn672Ad4CF8N6TK?path=%2FDados%2FCadastros%2FCNPJ", "https://dados.gov.br/api/publico/conjuntos-dados/cadastro-nacional-da-pessoa-juridica---cnpj"]:
    try:
        r = requests.get(u, headers=UA, timeout=90)
        out.append(f"\n## {u} → {r.status_code} {len(r.content):,}\n```\n{r.text[:1500]}\n```")
    except Exception as e: out.append(f"\n## {u} ERRO {type(e).__name__}")
open("relatorios/sonda_estaduais_receita.md", "w").write("\n".join(out))
