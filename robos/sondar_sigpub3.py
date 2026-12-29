# Sonda 3 (só estrutura) num navegador: busca pública do SIGPub (AMA/AL) — que requisições a página faz e o que aparece de resultado.
import subprocess, sys, re
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "playwright"], check=True)
subprocess.run([sys.executable, "-m", "playwright", "install", "--with-deps", "chromium"], check=True, capture_output=True)
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    br = pw.chromium.launch(); pg = br.new_page(); pg.set_default_timeout(60000)
    reqs = []
    pg.on("request", lambda r: reqs.append(r.method + " " + r.url[:160]) if r.resource_type in ("xhr", "fetch", "document") else None)
    pg.goto("https://www.diariomunicipal.com.br/ama/pesquisar?busca_avancada%5Btitulo%5D=extrato+de+contrato&busca_avancada%5BdataInicio%5D=01%2F01%2F2024&busca_avancada%5BdataFim%5D=31%2F12%2F2024&busca_avancada%5Bpagina%5D=1", wait_until="networkidle")
    pg.wait_for_timeout(4000)
    t = pg.inner_text("body")
    print("requisicoes:", reqs[:15])
    print("cnpjs:", len(re.findall(r"\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}", t)), "len", len(t))
    print("trechos:", [l.strip()[:120] for l in t.split("\n") if re.search(r"extrato|resultado|encontrad|munic", l, re.I)][:15])
    print("links resultado:", [ (a.get_attribute("href") or "")[:150] for a in pg.locator("a").all() if re.search(r"materia|codigo|publicacao|pdf|visualiz", a.get_attribute("href") or "", re.I)][:10])
    br.close()
