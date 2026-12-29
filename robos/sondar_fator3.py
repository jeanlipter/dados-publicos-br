# Sonda 3 (só estrutura): o que está visível no portal Fator (Lençóis) para abrir o filtro; e o menu de despesas da Transparência Oficial BA (Varzedo).
import subprocess, sys, re
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "playwright"], check=True)
subprocess.run([sys.executable, "-m", "playwright", "install", "--with-deps", "chromium"], check=True, capture_output=True)
from playwright.sync_api import sync_playwright
CN = re.compile(r"\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}")
with sync_playwright() as pw:
    br = pw.chromium.launch(); pg = br.new_page(viewport={"width": 1400, "height": 1000}); pg.set_default_timeout(45000)
    pg.goto("https://transparencia.fatorsistemas.com.br/dados/despesa.php?id=pm_lencois", wait_until="networkidle"); pg.wait_for_timeout(3000)
    vis = []
    for e in pg.locator("button, a, [role=button], .btn, [data-toggle], [data-bs-toggle]").all()[:300]:
        try:
            if e.is_visible():
                vis.append(((e.inner_text() or "").strip()[:25], (e.get_attribute("class") or "")[:40], e.get_attribute("data-target") or e.get_attribute("data-bs-target") or e.get_attribute("href") or ""))
        except Exception: pass
    print("visiveis:", [v for v in vis if v[0] or v[2]][:40])
    b = pg.locator("button:has-text('BUSCAR')").first
    print("BUSCAR pai:", b.evaluate("e => { let p = e; let out = []; for (let i = 0; i < 6 && p; i++) { out.push((p.tagName||'') + '#' + (p.id||'') + '.' + (p.className||'') + ' disp=' + getComputedStyle(p).display); p = p.parentElement } return out }"))
    pg.goto("https://pmvarzedo.transparenciaoficialba.com.br/", wait_until="networkidle"); pg.wait_for_timeout(2000)
    print("TOBA links:", sorted(set(((a.inner_text() or "").strip()[:30], (a.get_attribute("href") or "")[:80]) for a in pg.locator("a").all() if re.search(r"despes|pagament|credor|fornec|empenh", (a.inner_text() or "") + (a.get_attribute("href") or ""), re.I)))[:20])
    br.close()
