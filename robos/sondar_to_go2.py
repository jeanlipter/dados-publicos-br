# Sonda 4 TO: o que a página estadomunicipios do portal do cidadão do TCE-TO oferece (formulários, selects, endereços no próprio HTML)
import requests, re
r = requests.get("https://portaldocidadao.tceto.tc.br/estadomunicipios/index", timeout=120, headers={"User-Agent": "Mozilla/5.0"})
t = r.text
out = ["# Sonda 4 TO — estadomunicipios\n"]
out.append("## forms\n" + "\n".join(re.findall(r"<form[^>]*>", t)[:20]))
out.append("## selects\n" + "\n".join(re.findall(r"<select[^>]*>", t)[:20]))
out.append("## caminhos citados no HTML\n" + "\n".join(sorted(set(re.findall(r"""['"](/[a-zA-Z][\w/\-]{3,80})['"]""", t)))[:80]))
txt = re.sub(r"<script.*?</script>|<style.*?</style>", " ", t, flags=re.S)
txt = re.sub(r"<[^>]+>", " ", txt); txt = re.sub(r"\s+", " ", txt)
out.append("## texto (início)\n" + txt[:3000])
open("relatorios/sondar_to4.md", "w").write("\n".join(out))
