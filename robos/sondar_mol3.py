# Sonda 3 (só estrutura): aba "Pagamentos" do Município Online num navegador — cabeçalhos, nº de linhas, se aparece CNPJ.
import subprocess, sys, re
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "playwright"], check=True)
subprocess.run([sys.executable, "-m", "playwright", "install", "--with-deps", "chromium"], check=True, capture_output=True)
from playwright.sync_api import sync_playwright
u = "https://www.municipioonline.com.br/ba/prefeitura/satirodias/cidadao/despesa"
with sync_playwright() as pw:
    br = pw.chromium.launch(); pg = br.new_page(); pg.set_default_timeout(90000)
    pg.goto(u, wait_until="networkidle")
    print("abas:", [x.strip() for x in pg.locator("a[data-toggle=tab], .nav-tabs a, a[href^='#']").all_inner_texts() if x.strip()][:30])
    print("anos opções:", pg.locator("select[name$='ddlAnoPagamentos'] option").all_inner_texts())
    reqs = []
    pg.on("request", lambda r: reqs.append(r.method + " " + r.url.split("?")[0]) if r.resource_type in ("xhr", "fetch", "document") else None)
    pg.locator("a:text-is('Pagamentos')").first.click(); pg.wait_for_timeout(5000)
    op = pg.locator("select[name$='ddlAnoPagamentos'] option").all_inner_texts()
    print("anos apos aba:", op)
    anos = [o for o in op if re.match(r"20\d\d", o.strip())]
    if anos:
        pg.select_option("select[name$='ddlAnoPagamentos']", label=anos[0]); pg.wait_for_timeout(3000)
    pg.evaluate("document.getElementById('btnFiltrarPagamentos') && document.getElementById('btnFiltrarPagamentos').click()")
    pg.wait_for_timeout(15000)
    print("requisicoes:", sorted(set(reqs))[:20])
    for tb in pg.locator("table").all()[:12]:
        try:
            hs = [h.strip() for h in tb.locator("th").all_inner_texts()][:15]
            n = tb.locator("tbody tr").count()
            txt = tb.inner_text()[:200000]
            print("tabela th=%s linhas=%d cnpj_mascara=%d cnpj_parcial=%d" % (hs, n, len(re.findall(r"\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}", txt)), len(re.findall(r"\*{2,}|\.\d{3}\.\d{3}/", txt))))
        except Exception as e:
            print("tabela erro", type(e).__name__)
    br.close()
