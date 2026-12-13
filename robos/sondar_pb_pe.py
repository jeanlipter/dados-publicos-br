import re, requests
from urllib.parse import urljoin
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131 Safari/537.36"}
out = ["# TCE-PB e TCE-PE — sonda\n"]
u = "https://dados-abertos.tce.pb.gov.br/"
h = requests.get(u, headers=UA, timeout=60).text
for s in re.findall(r'<script[^>]+src="([^"]+)"', h):
    js = requests.get(urljoin(u, s), headers=UA, timeout=60).text
    achados = sorted(set(m for m in re.findall(r'["\'`]((?:https?://|/)[^"\'`\s]{3,200})["\'`]', js) if re.search(r"api|download|\.zip|\.csv|dados|sagres", m, re.I)))
    out.append(f"\n## PB script {s}\n" + "\n".join(f"- {a}" for a in achados[:80]))
for i in [16, 24, 25]:
    r = requests.get(f"https://sistemas.tce.pe.gov.br/DadosAbertos/Exemplo!detalhar?dadosAbertos.id={i}", headers=UA, timeout=60)
    txt = re.sub(r"<[^>]+>", " ", r.text); txt = re.sub(r"\s+", " ", txt)
    out.append(f"\n## PE método {i}: {r.status_code}\n" + txt[:2500])
    out += [f"- {l}" for l in sorted(set(re.findall(r'(https?://sistemas\.tce\.pe\.gov\.br/DadosAbertos/[^"\'\s<]+)', r.text)))[:20]]
open("relatorios/pb_pe_sonda.md", "w").write("\n".join(out) + "\n")
print("\n".join(out)[:9000])
