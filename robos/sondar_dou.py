# Sonda: onde estão os arquivos mensais abertos do DOU (seção 3) para baixar sem cadastro.
import requests, re
H = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"}
out = []
for u in ["https://www.in.gov.br/acesso-a-informacao/dados-abertos/base-de-dados", "https://www.in.gov.br/dados-abertos", "https://www.in.gov.br/acesso-a-informacao/dados-abertos/base-de-dados?ano=2024&mes=Janeiro"]:
    try:
        r = requests.get(u, headers=H, timeout=60)
        z = sorted(set(re.findall(r'href="([^"]+\.zip[^"]*)"', r.text)))
        out.append(f"## {u} {r.status_code} {len(r.text)} bytes · zips {len(z)}\n" + "\n".join(z[:20]) + "\n" + "\n".join(sorted(set(re.findall(r'href="([^"]*(?:base-de-dados|dados-abertos)[^"]*)"', r.text)))[:20]))
    except Exception as e:
        out.append(f"## {u} erro {e}")
open("relatorios/sondar_dou.md", "w").write("\n\n".join(out)); print("\n\n".join(out))
