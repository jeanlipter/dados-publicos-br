# Sonda (só estrutura): Transparência Oficial BA (Varzedo) — menu de despesas/pagamentos, se mostra CNPJ, fonte, exportação, captcha.
import subprocess, sys, re
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "playwright"], check=True)
subprocess.run([sys.executable, "-m", "playwright", "install", "--with-deps", "chromium"], check=True, capture_output=True)
from playwright.sync_api import sync_playwright
CN = re.compile(r"\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}")
with sync_playwright() as pw:
    br = pw.chromium.launch(); pg = br.new_page(); pg.set_default_timeout(40000)
    pg.goto("https://pmvarzedo.transparenciaoficialba.com.br/", wait_until="domcontentloaded"); pg.wait_for_timeout(3000)
    L = sorted(set(((a.inner_text() or "").strip()[:30], (a.get_attribute("href") or "")[:90]) for a in pg.locator("a").all()[:600] if re.search(r"despes|pagament|credor|fornec|empenh", (a.inner_text() or "") + (a.get_attribute("href") or ""), re.I)))
    print("links:", L[:25])
    for tx, h in L[:6]:
        if not h or h.startswith(("#", "javascript")): continue
        try:
            u = h if h.startswith("http") else "https://pmvarzedo.transparenciaoficialba.com.br/" + h.lstrip("/")
            pg.goto(u, wait_until="domcontentloaded"); pg.wait_for_timeout(3500)
            t = pg.inner_text("body")
            print(" ->", tx, pg.url[:110], "cnpjs", len(CN.findall(t)), "captcha", "captcha" in pg.content().lower(), "th", [x.strip() for x in pg.locator("th").all_inner_texts()][:12], "fonte", bool(re.search(r"fonte", t, re.I)), "export", bool(re.search(r"\b(csv|xls|excel|json)\b", t, re.I)))
        except Exception as e:
            print(" ->", tx, "erro", type(e).__name__)
    br.close()
