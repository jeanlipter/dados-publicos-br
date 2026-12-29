# Sonda (só estrutura) num navegador: Cotia (Sisvetor) e Jundiá (JC Softwares) — que páginas públicas de despesa/credor mostram CNPJ.
import subprocess, sys, re
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "playwright"], check=True)
subprocess.run([sys.executable, "-m", "playwright", "install", "--with-deps", "chromium"], check=True, capture_output=True)
from playwright.sync_api import sync_playwright
CN = re.compile(r"\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}")
U = ["https://cotia.sisvetor.com.br/ords/cotia/f?p=1839:18", "https://www.jundia.al.gov.br/", "https://www.jcsoftwares.online/"]
with sync_playwright() as pw:
    br = pw.chromium.launch(); pg = br.new_page(); pg.set_default_timeout(40000)
    for u in U:
        try:
            pg.goto(u, wait_until="networkidle"); pg.wait_for_timeout(2500)
            links = []
            for a in pg.locator("a").all()[:800]:
                try:
                    tx = (a.inner_text() or "").strip()[:50]; hr = a.get_attribute("href") or ""
                    if re.search(r"despes|pagament|credor|fornecedor|contrat|empenh|transpar", tx + " " + hr, re.I): links.append((tx, hr[:150]))
                except Exception: pass
            print("==", u, "->", pg.url[:120], "cnpjs", len(CN.findall(pg.inner_text("body"))))
            print("  links:", links[:30])
            vis = 0
            for tx, hr in links:
                if vis >= 8 or not re.search(r"pagament|credor|fornecedor|contrat|despes", tx, re.I): continue
                try:
                    if hr.startswith("javascript"): continue
                    pg2 = br.new_page(); pg2.set_default_timeout(30000)
                    pg2.goto(hr if hr.startswith("http") else pg.url.split("/")[0] + "//" + pg.url.split("/")[2] + ("" if hr.startswith("/") else "/") + hr, wait_until="networkidle"); pg2.wait_for_timeout(2500)
                    t = pg2.inner_text("body")
                    print("   ->", tx, pg2.url[:140], "cnpjs", len(CN.findall(t)), "th", [h.strip() for h in pg2.locator("th").all_inner_texts()][:12])
                    pg2.close(); vis += 1
                except Exception as e:
                    print("   ->", tx, "erro", type(e).__name__)
        except Exception as e:
            print("==", u, "erro", type(e).__name__)
    br.close()
