# Sonda 3 BA: texto e todos os links da página de dados abertos do TCM-BA
import requests, re
r = requests.get("https://www.tcm.ba.gov.br/dados-abertos/", timeout=90, headers={"User-Agent": "Mozilla/5.0"})
t = r.text
txt = re.sub(r"<script.*?</script>|<style.*?</style>", " ", t, flags=re.S); txt = re.sub(r"<[^>]+>", " ", txt); txt = re.sub(r"\s+", " ", txt)
i = txt.lower().find("dados abertos")
links = sorted(set(re.findall(r'href="([^"#]{4,220})"', t)))
open("relatorios/sondar_ba.md", "w").write("# TCM-BA dados abertos\n\n" + txt[i:i+5000] + "\n\n## links\n" + "\n".join("- " + l for l in links if "googleapis" not in l))
