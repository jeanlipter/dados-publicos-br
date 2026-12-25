# Sonda 4 BA: só a descrição pública da API do TCM-BA (SIGA) na página de dados abertos — nenhuma rota é chamada
import requests, re, html
t = requests.get("https://www.tcm.ba.gov.br/dados-abertos/", timeout=90, headers={"User-Agent": "Mozilla/5.0"}).text
txt = html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", re.sub(r"<script.*?</script>|<style.*?</style>", " ", t, flags=re.S))))
i = txt.find("URL Básica")
rotas = sorted(set(re.findall(r"(/ws\w+\.rule)", t)))
open("relatorios/sondar_ba2.md", "w").write("# TCM-BA API SIGA (descrição da página)\n\n" + txt[i:i+12000] + "\n\n## rotas citadas\n" + "\n".join("- " + r for r in rotas))
