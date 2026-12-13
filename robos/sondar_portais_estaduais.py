"""Procura links de download (csv/json/xlsx/api) nas páginas de emendas estaduais de alguns estados."""
import re, requests
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131 Safari/537.36"}
PAG = {"GO": "https://transparencia.go.gov.br/emendas-parlamentares-de-goias/",
       "TO": "https://www.al.to.leg.br/transparencia",
       "DF": "https://www.cl.df.gov.br/web/portal-transparencia",
       "AC": "https://transparencia.ac.gov.br/conteudo/emendas-parlamentares-estaduais/",
       "SC": "https://www.sef.sc.gov.br/transparencias/emendas-parlamentares-estaduais",
       "BA": "https://www.transparencia.ba.gov.br/",
       "PR": "https://www.fazenda.pr.gov.br/Pagina/Consulta-de-Emendas-Parlamentares",
       "MT": "https://www.transparencia.mt.gov.br/",
       "CE": "https://transparencia.ce.gov.br/"}
out = ["# Portais estaduais — links de dados de emendas\n"]
for uf, u in PAG.items():
    try:
        r = requests.get(u, headers=UA, timeout=60)
        h = r.text
        links = sorted(set(re.findall(r'(?:href|src)="([^"]+)"', h)))
        bons = [l for l in links if re.search(r"emenda|\.csv|\.json|\.xlsx|api|dados|powerbi|download", l, re.I)]
        out.append(f"\n## {uf} — {u} → {r.status_code}, {len(h):,} caracteres")
        out += [f"- {l}" for l in bons[:40]]
    except Exception as e:
        out.append(f"\n## {uf}: {type(e).__name__}: {e}")
open("relatorios/portais_estaduais.md", "w").write("\n".join(out) + "\n")
print("\n".join(out)[:9000])
