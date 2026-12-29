# Sonda 2 (só estrutura) num navegador: portal Fator Sistemas (Lençóis-BA) — a tabela de despesas carregada pela própria página:
# quantas linhas, se o credor vem com CNPJ, se o filtro de fonte tem 706, e se aparece desafio de captcha ao filtrar.
import subprocess, sys, re
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "playwright"], check=True)
subprocess.run([sys.executable, "-m", "playwright", "install", "--with-deps", "chromium"], check=True, capture_output=True)
from playwright.sync_api import sync_playwright
CN = re.compile(r"\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}")
with sync_playwright() as pw:
    br = pw.chromium.launch(); pg = br.new_page(); pg.set_default_timeout(60000)
    pg.goto("https://transparencia.fatorsistemas.com.br/dados/despesa.php?id=pm_lencois", wait_until="networkidle"); pg.wait_for_timeout(4000)
    print("captcha visivel:", pg.locator("iframe[src*='recaptcha'][title*='desafio'], iframe[title*='challenge'], .g-recaptcha:visible").count())
    print("recaptcha tipo:", re.findall(r"recaptcha/api\.js\?render=[^\"'&]+|recaptcha/api\.js", pg.content())[:3])
    linhas = pg.locator("table tbody tr").count(); t = pg.inner_text("body")
    print("linhas:", linhas, "cnpjs:", len(CN.findall(t)), "mascarados:", len(re.findall(r"\*{2,}|\d{3}\.\*{3}", t)))
    print("datas:", [s.get_attribute("name") for s in pg.locator("input").all() if re.search(r"data|ano|exerc", s.get_attribute("name") or "", re.I)])
    fontes = [o for o in pg.locator("select[name=fonte] option").all_inner_texts() if re.search(r"706|especial", o, re.I)]
    print("fontes 706:", fontes[:6])
    print("botoes:", [ (b.inner_text() or b.get_attribute("value") or "")[:25] for b in pg.locator("button, input[type=submit], input[type=button]").all()][:15])
    v = [o.get_attribute("value") for o in pg.locator("select[name=fonte] option").all() if "Transfer" in (o.inner_text() or "") and "Especial" in (o.inner_text() or "")]
    reqs = []
    pg.on("response", lambda r: reqs.append("%s %s" % (r.status, r.url[:120])) if r.request.resource_type in ("xhr", "fetch") else None)
    if v:
        t0 = pg.locator("button:text-is(\"BUSCA\"), a:text-is(\"BUSCA\"), button:has-text(\"BUSCA\")"); [x.click() for x in t0.all() if x.is_visible() and (x.inner_text() or "").strip() == "BUSCA"][:1]; pg.wait_for_timeout(1500); pg.select_option("select[name=fonte]", v[0]); b = pg.locator("button:has-text(\"BUSCAR\"), input[value=\"BUSCAR\"]"); print("botoes buscar:", b.count(), [x.is_visible() for x in b.all()]); [x.click() for x in b.all() if x.is_visible()][:1]; pg.wait_for_timeout(8000)
        t = pg.inner_text("body")
        print("apos buscar: linhas", pg.locator("table tbody tr").count(), "cnpjs", len(CN.findall(t)), "desafio", pg.locator("iframe[title*='desafio'], iframe[title*='challenge']").count(), "xhr", reqs[-5:])
        print("amostra credor (só formato):", [re.sub(r"[A-Za-zÀ-ú]", "x", c)[:40] for c in pg.locator("table tbody tr td:nth-child(4)").all_inner_texts()[:4]]); print("credor exemplo tem digitos:", bool(re.search(r"\d{2}\.\d{3}\.\d{3}", " ".join(pg.locator("table tbody tr td:nth-child(4)").all_inner_texts()[:5]))))
    br.close()
