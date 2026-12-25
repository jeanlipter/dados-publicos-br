# Sonda Radar da Transparência (Atricon): como a página pública lista os portais de cada órgão
import requests, re
S = requests.Session(); S.headers["User-Agent"] = "Mozilla/5.0"
out = ["# Radar da Transparência\n"]
for u in ["https://radardatransparencia.atricon.org.br/", "https://radardatransparencia.atricon.org.br/radar-da-transparencia-publica.html",
          "https://radardatransparencia.atricon.org.br/panel.html"]:
    try:
        r = S.get(u, timeout=90); t = r.text
        links = sorted(set(re.findall(r'(?:href|src)="([^"#]{3,220})"', t)))
        out.append(f"## {u} → {r.status_code} {len(t):,}\n" + "\n".join("- " + l for l in links)[:4000])
        out.append("caminhos citados: " + ", ".join(sorted(set(re.findall(r"""['"](/?api/[\w/\-\.]{2,80}|[\w\-/]{2,60}\.json)['"]""", t))))[:1500])
    except Exception as e:
        out.append(f"## {u} → ERRO {str(e)[:150]}")
open("relatorios/sondar_radar.md", "w").write("\n".join(out))
