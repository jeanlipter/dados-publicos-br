# Sonda com navegador automático: o que a página pública de detalhe de uma emenda PIX do MA mostra (títulos, colunas, nº de CNPJs).
import subprocess, sys
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "playwright"], check=True)
subprocess.run([sys.executable, "-m", "playwright", "install", "--with-deps", "chromium"], check=True, capture_output=True)
import re
from playwright.sync_api import sync_playwright
out = []
with sync_playwright() as pw:
    br = pw.chromium.launch(); pg = br.new_page(ignore_https_errors=True)
    pg.goto("https://www.transparencia.ma.gov.br/app/v2/emendasfederais/pesquisar?ano=2024&tipo=all&autor=all&limite=10", wait_until="networkidle")
    pg.locator("a", has_text="Detalhes").first.click(); pg.wait_for_timeout(6000)
    for f in [pg] + [fr for fr in pg.frames]:
        try:
            t = f.inner_text("body")
            out.append("url %s · %d chars · CNPJs %d" % (f.url.split("?")[0], len(t), len(re.findall(r"[0-9]{2}[.][0-9]{3}[.][0-9]{3}/[0-9]{4}-[0-9]{2}", t))))
        except Exception as e: out.append("erro %s" % e)
    ths = pg.locator("th").all_inner_texts()[:40]; out.append("colunas: %s" % [x.strip() for x in ths])
    br.close()
open("relatorios/sondar_ma_emendas4.md", "w").write("\n".join(out)); print("\n".join(out))
