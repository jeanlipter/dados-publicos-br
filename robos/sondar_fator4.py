# Sonda 4 (só estrutura): no portal Fator (Lençóis), o botão CSV da própria página exporta quantas linhas, quais colunas e que período.
import subprocess, sys, re, io
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "playwright"], check=True)
subprocess.run([sys.executable, "-m", "playwright", "install", "--with-deps", "chromium"], check=True, capture_output=True)
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    br = pw.chromium.launch(); ctx = br.new_context(accept_downloads=True); pg = ctx.new_page(); pg.set_default_timeout(60000)
    pg.goto("https://transparencia.fatorsistemas.com.br/dados/despesa.php?id=pm_lencois", wait_until="networkidle"); pg.wait_for_timeout(3000)
    print("rodape tabela:", [t.strip()[:80] for t in pg.locator(".pagination-info, .dataTables_info, .page-list").all_inner_texts()][:3])
    with pg.expect_download(timeout=60000) as d:
        pg.locator("text=CSV").first.click()
    p = d.value.path(); txt = open(p, encoding="utf-8", errors="replace").read()
    linhas = txt.splitlines()
    print("csv linhas:", len(linhas), "cabecalho:", linhas[0][:300] if linhas else "")
    datas = re.findall(r"\b(\d{2}/\d{2}/(20\d{2}))\b", txt)
    print("anos no csv:", sorted(set(a for _, a in datas)), "cnpj completos:", len(re.findall(r"\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}", txt)))
    br.close()
