# Sonda (só estrutura) num navegador: portais Fator Sistemas (BA) e Transparência Oficial BA — onde aparecem pagamentos com CNPJ, filtros, exportação.
import subprocess, sys, re
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "playwright"], check=True)
subprocess.run([sys.executable, "-m", "playwright", "install", "--with-deps", "chromium"], check=True, capture_output=True)
from playwright.sync_api import sync_playwright
CN = re.compile(r"\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}")
U = ["https://transparencia.fatorsistemas.com.br/dados/despesa.php?id=pm_lencois", "https://transparencia.fatorsistemas.com.br/?id=pm_lencois",
     "https://pmvarzedo.transparenciaoficialba.com.br/?ref=transparencia&pg=rd"]
with sync_playwright() as pw:
    br = pw.chromium.launch(); pg = br.new_page(); pg.set_default_timeout(45000)
    for u in U:
        try:
            reqs = []
            pg.on("response", lambda r: reqs.append("%s %s" % (r.status, r.url[:150])) if r.request.resource_type in ("xhr", "fetch") else None)
            pg.goto(u, wait_until="networkidle"); pg.wait_for_timeout(3000)
            t = pg.inner_text("body")
            print("==", u, "->", pg.url[:150], "cnpjs", len(CN.findall(t)), "captcha", "captcha" in pg.content().lower())
            print("  th:", [h.strip() for h in pg.locator("th").all_inner_texts()][:15])
            print("  selects:", [(s.get_attribute("name") or s.get_attribute("id"), len(s.locator("option").all())) for s in pg.locator("select").all()][:10])
            print("  links:", sorted(set((a.get_attribute("href") or "")[:120] for a in pg.locator("a").all() if re.search(r"pagament|credor|fornec|despes|empenh|export|csv|xls|json", (a.get_attribute("href") or "") + (a.inner_text() or ""), re.I)))[:25])
            print("  xhr:", reqs[-8:])
        except Exception as e:
            print("==", u, "erro", type(e).__name__)
    br.close()
