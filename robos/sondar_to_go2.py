# Sonda 5 TO: chamadas que a própria página estadomunicipios faz (trechos dos scripts embutidos no HTML) e um teste da primeira
import requests, re
S = requests.Session(); S.headers["User-Agent"] = "Mozilla/5.0"
r = S.get("https://portaldocidadao.tceto.tc.br/estadomunicipios/index", timeout=120); t = r.text
out = ["# Sonda 5 TO\n"]
inl = "\n".join(s for s in re.findall(r"<script(?![^>]*src)[^>]*>(.*?)</script>", t, re.S))
for m in re.finditer(r"(ajax|\$\.get|\$\.post|url\s*:|fetch\(|action)", inl):
    out.append("```\n" + inl[max(0, m.start()-200): m.start()+400] + "\n```")
opts = re.findall(r'<option[^>]*value="([^"]+)"[^>]*>([^<]{2,60})', t)
out.append("## opções (primeiras)\n" + "\n".join(f"- {v} = {n.strip()}" for v, n in opts[:15]) + f"\n(total {len(opts)})")
open("relatorios/sondar_to5.md", "w").write("\n".join(out[:40]))
