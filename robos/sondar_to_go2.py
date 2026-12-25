# Sonda 3 TO: portal do cidadão do TCE-TO (novo domínio tceto.tc.br) — páginas e links públicos
import requests, re
from urllib.parse import urljoin
S = requests.Session(); S.headers["User-Agent"] = "Mozilla/5.0"
out = ["# Sonda 3 TO — portaldocidadao.tceto.tc.br\n"]
vistos, fila = set(), ["https://portaldocidadao.tceto.tc.br/", "https://observatoriocidadao.tceto.tc.br/"]
while fila and len(vistos) < 25:
    u = fila.pop(0)
    if u in vistos: continue
    vistos.add(u)
    try:
        r = S.get(u, timeout=60); t = r.text
    except Exception as e:
        out.append(f"## {u} → ERRO {str(e)[:150]}"); continue
    links = sorted(set(urljoin(r.url, l) for l in re.findall(r'(?:href|action)="([^"#]{2,250})"', t)))
    out.append(f"## {u} → {r.status_code} {len(t):,}\n" + "\n".join("- " + l for l in links if "tceto" in l and not re.search(r"\.(css|js|png|jpg|svg|ico|woff2?)(\?|$)", l))[:3000])
    for l in links:
        if re.match(r"https://(portaldocidadao|observatoriocidadao)\.tceto\.tc\.br/", l) and not re.search(r"\.(css|js|png|jpg|svg|ico|woff2?|pdf)(\?|$)", l):
            fila.append(l)
open("relatorios/sondar_to3.md", "w").write("\n".join(out))
