import re, requests, html, subprocess, tempfile
from urllib.parse import urljoin
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36", "X-Requested-With": "XMLHttpRequest"}
S = requests.Session(); S.headers.update(UA)
S.get("https://diariotransparente.com.br/publicacoes", timeout=60)
out = ["# Busca no Diário Oficial (endpoint /publicacoes/buscar)\n"]
def salva(): open("relatorios/diarias_lei_busca4.md", "w").write("\n".join(out)[:500000])
links = {}
for sid, nome in [("8", "Macedônia"), ("2", "Fernandópolis")]:
    for kw in ["diárias", "diaria", "diária", "agentes políticos"]:
        for pg in range(1, 30):
            r = S.get("https://diariotransparente.com.br/publicacoes/buscar", params={"siteId": sid, "entityId": "", "publishDateIni": "", "publishDateEnd": "", "keyword": kw, "page": pg}, timeout=90)
            ls = sorted(set(re.findall(r'href="([^"]*/publicacoes/(?:download|visualizar)/[^"]+)"', r.text)))
            tit = [html.unescape(re.sub(r"<[^>]+>", " ", t)).strip()[:200] for t in re.findall(r"<h\d[^>]*>(.*?)</h\d>", r.text, re.S)]
            if pg == 1: out.append(f"\n## {nome} · “{kw}” → HTTP {r.status_code}, {len(ls)} links na pág. 1\n" + "\n".join("- " + t for t in tit[:20]))
            if not ls: break
            for l in ls: links[urljoin(r.url, html.unescape(l)).replace("/visualizar/", "/download/")] = nome
        salva()
out.append(f"\n## Total de edições para ler: {len(links)}")
REGRA = re.compile(r"(di[áa]rias?)", re.I)
for u, nome in list(links.items())[:500]:
    try:
        r = S.get(u, timeout=120)
        if not r.content.startswith(b"%PDF"): continue
        with tempfile.NamedTemporaryFile(suffix=".pdf") as f:
            f.write(r.content); f.flush()
            tx = subprocess.run(["pdftotext", "-layout", f.name, "-"], capture_output=True, text=True, timeout=120).stdout
        for m in re.finditer(r"(LEI|DECRETO|PORTARIA)[^\n]{0,60}\n?[^\n]{0,300}di[áa]ria", tx, re.I):
            tre = tx[max(0, m.start()-200): m.start()+6000]
            if re.search(r"prefeito|agente", tre, re.I):
                out.append(f"\n### {nome} — {u}\n```\n" + re.sub(r"\d{3}\.\d{3}\.\d{3}-\d{2}", "[CPF oculto]", tre) + "\n```")
        salva()
    except Exception as e: out.append(f"erro {u} {e}")
salva()
