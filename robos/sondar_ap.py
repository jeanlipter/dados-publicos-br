"""AP: acha o portal da transparencia de cada uma das 16 prefeituras do Amapa (so le as paginas iniciais)."""
import re, requests, time
from urllib.parse import urljoin
CIDADES = ["amapa", "calcoene", "cutias", "ferreiragomes", "itaubal", "laranjaldojari", "macapa", "mazagao", "oiapoque",
           "pedrabranca", "portogrande", "pracuuba", "santana", "serradonavio", "tartarugalzinho", "vitoriadojari"]
H = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia publica)"}
out = ["# Amapá — portais de transparência das prefeituras\n", "| Cidade | Site | Portal da transparência encontrado |", "|---|---|---|"]
for c in CIDADES:
    achou, site = [], "—"
    for base in (f"https://{c}.ap.gov.br/", f"https://www.{c}.ap.gov.br/", f"http://{c}.ap.gov.br/"):
        try:
            r = requests.get(base, headers=H, timeout=25)
            if r.status_code >= 400: continue
            site = r.url
            for href in re.findall(r'href="([^"#]+)"', r.text):
                if re.search(r"governotransparente|transpar|portaldatransparencia|cr2|aspec|siaf|e-?gov|betha|ipm|fiorilli|elotech", href, re.I):
                    achou.append(urljoin(base, href))
            break
        except Exception:
            continue
    gt = sorted({a for a in achou if "governotransparente" in a})
    outros = sorted(set(achou) - set(gt))
    out.append(f"| {c} | {site} | {' · '.join(gt[:2]) or ' · '.join(outros[:3]) or 'não achado'} |")
    print(out[-1], flush=True); time.sleep(1)
open("relatorios/sondar_ap.md", "w").write("\n".join(out) + "\n")
