# Sonda (só estrutura): paginação e filtros da página de contratos do portal MA (transparencia.<cidade>.ma.gov.br).
import subprocess, sys, re
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "playwright"], check=True)
subprocess.run([sys.executable, "-m", "playwright", "install", "--with-deps", "chromium"], check=True, capture_output=True)
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    br = pw.chromium.launch(); pg = br.new_page(); pg.set_default_timeout(40000)
    for u in ("http://transparencia.brejo.ma.gov.br/acessoInformacao/contratos/contratos", "http://transparencia.brejo.ma.gov.br/acessoInformacao/despesa/pagamentos",
              "http://transparencia.brejo.ma.gov.br/acessoInformacao/despesa/credores", "http://transparencia.brejo.ma.gov.br/"):
        try:
            pg.goto(u, wait_until="networkidle"); pg.wait_for_timeout(2000)
            t = pg.inner_text("body")
            print("==", u, "cnpjs", len(re.findall(r"\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}", t)))
            print(" selects:", [(s.get_attribute("name"), len(s.locator("option").all())) for s in pg.locator("select").all()][:10])
            print(" paginacao:", [ (e.evaluate("e=>e.className"), (e.inner_text() or "")[:15]) for e in pg.locator("[class*=pagin] a, [class*=pagin] li, .pagination *").all()][:15])
            print(" links menu:", sorted(set(h for h in [a.get_attribute("href") or "" for a in pg.locator("a").all()[:500]] if re.search(r"acessoInformacao/(despesa|contrat|licita|credor|pagament)", h))) [:25])
            print(" tabelas:", [(tb.locator("th").all_inner_texts()[:10], tb.locator("tbody tr").count()) for tb in pg.locator("table").all()[:4]])
        except Exception as e:
            print("==", u, "erro", type(e).__name__)
    br.close()
