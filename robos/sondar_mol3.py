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
    try:
        pg.locator("text=Pagamentos").first.click(); pg.wait_for_timeout(3000)
    except Exception as e:
        print("clique Pagamentos falhou", type(e).__name__)
    reqs = []
    pg.on("request", lambda r: reqs.append(r.method + " " + r.url.split("?")[0]) if r.resource_type in ("xhr", "fetch", "document") else None)
    btns = pg.locator("input[type=submit], button, a.btn").all()
    nomes = []
    for b in btns:
        try:
            v = (b.get_attribute("id") or "") + "|" + (b.get_attribute("value") or b.inner_text() or "")[:20]
            nomes.append(v)
        except Exception: pass
    print("botoes:", [n for n in nomes if re.search(r"Pagament|Filtr", n, re.I)][:15])
    for b in btns:
        try:
            if re.search(r"Pagamento", b.get_attribute("id") or "") and re.search(r"Filtr", b.get_attribute("id") or ""):
                b.click(); pg.wait_for_timeout(8000); break
        except Exception: pass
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
