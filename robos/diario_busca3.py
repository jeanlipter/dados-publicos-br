import re, requests, html, json, subprocess, tempfile
from urllib.parse import urljoin
from concurrent.futures import ThreadPoolExecutor
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36"}
S = requests.Session(); S.headers.update(UA)
out = ["# Busca 3 — Câmara de Macedônia (legislação) e busca do Diário Oficial\n"]
def salva(): open("relatorios/diarias_lei_busca3.md", "w").write("\n".join(out)[:500000])
B = "https://www.camaramacedonia.sp.gov.br"
# 1) Câmara: todas as normas
def det(i):
    try:
        r = S.get(f"{B}/legislacao/detalhe/{i}/", timeout=60, allow_redirects=True)
        if r.status_code != 200: return None
        t = html.unescape(re.sub(r"<[^>]+>", " ", r.text)); t = re.sub(r"\s+", " ", t)
        tit = re.search(r"<title>(.*?)</title>", r.text, re.S); tit = html.unescape(tit.group(1)).strip() if tit else ""
        pdfs = [urljoin(r.url, html.unescape(p)) for p in re.findall(r'href="([^"]+\.pdf[^"]*)"', r.text, re.I)]
        return (i, r.url, tit, t, pdfs)
    except Exception: return None
with ThreadPoolExecutor(12) as ex: normas = [x for x in ex.map(det, range(1, 600)) if x]
out.append(f"Normas lidas na Câmara: {len(normas)}")
hit = [n for n in normas if re.search(r"di[áa]ria", n[3], re.I)]
out.append(f"Normas que falam de diária: {len(hit)}")
for i, u, tit, t, pdfs in hit:
    m = re.search(r"di[áa]ria", t, re.I)
    out.append(f"\n## {tit} — {u}\n{t[max(0, m.start()-800): m.start()+2500]}\nPDFs: {pdfs[:3]}")
    for p in pdfs[:2]:
        try:
            rr = S.get(p, timeout=120)
            with tempfile.NamedTemporaryFile(suffix=".pdf") as f:
                f.write(rr.content); f.flush()
                tx = subprocess.run(["pdftotext", "-layout", f.name, "-"], capture_output=True, text=True, timeout=120).stdout
            out.append("```\n" + re.sub(r"\d{3}\.\d{3}\.\d{3}-\d{2}", "[CPF oculto]", tx[:8000]) + "\n```")
        except Exception as e: out.append(f"pdf erro {e}")
salva()
# lista de títulos (para conferir o que existe)
out.append("\n## Todos os títulos\n" + "\n".join(f"- {n[0]}: {n[2][:150]}" for n in normas))
salva()
# 2) Diário Transparente: achar o endpoint do loadSitePublish
r = S.get("https://diariotransparente.com.br/publicacoes", timeout=60)
js = re.findall(r'<script[^>]*src="([^"]+)"', r.text)
achou = []
for s in js + ["inline"]:
    try:
        tx = r.text if s == "inline" else S.get(urljoin(r.url, s), timeout=60).text
        for m in re.finditer(r"loadSitePublish|ajax|fetch\(|\$\.(get|post)|url\s*:", tx):
            achou.append(f"{s}: ...{tx[max(0, m.start()-200): m.start()+500]}...")
    except Exception: pass
out.append("\n## JS do Diário Transparente\n```\n" + "\n----\n".join(achou[:15])[:12000] + "\n```")
salva()
