# Sonda 4 (só estrutura) num navegador: preenche a busca pública do SIGPub (AMA/AL) como uma pessoa e vê de onde vêm os resultados.
import subprocess, sys, re
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "playwright"], check=True)
subprocess.run([sys.executable, "-m", "playwright", "install", "--with-deps", "chromium"], check=True, capture_output=True)
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    br = pw.chromium.launch(); pg = br.new_page(); pg.set_default_timeout(60000)
    reqs = []
    pg.on("response", lambda r: reqs.append("%s %s %s" % (r.request.method, r.status, r.url[:170])) if r.request.resource_type in ("xhr", "fetch", "document") and "google" not in r.url and "nr-data" not in r.url else None)
    pg.goto("https://www.diariomunicipal.com.br/ama/pesquisar", wait_until="networkidle")
    opts = pg.locator("select[name='busca_avancada[entidade]'] option").all()
    alvo = next((o.get_attribute("value") for o in opts if "Prefeitura" in (o.inner_text() or "")), None)
    pg.select_option("select[name='busca_avancada[entidade]']", alvo)
    pg.fill("input[name='busca_avancada[texto]']", "extrato de contrato")
    pg.fill("input[name='busca_avancada[dataInicio]']", "01/01/2024"); pg.fill("input[name='busca_avancada[dataFim]']", "31/12/2024")
    print("botoes:", [(b.get_attribute("type"), (b.inner_text() or b.get_attribute("value") or "")[:20]) for b in pg.locator("#form-busca button, #form-busca input[type=submit]").all()])
    pg.locator("input[name='busca_avancada[texto]']").press("Enter")
    pg.wait_for_load_state("networkidle"); pg.wait_for_timeout(5000)
    t = pg.inner_text("body")
    print("url:", pg.url[:250])
    print("respostas:", reqs[-12:])
    print("cnpjs:", len(re.findall(r"\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}", t)), "len", len(t))
    print("linhas:", [l.strip()[:110] for l in t.split("\n") if l.strip()][:45])
    print("links:", sorted(set((a.get_attribute("href") or "")[:160] for a in pg.locator("a").all() if re.search(r"materia|codigo|visualiz|pdf|voxtecnologia|/atos/", a.get_attribute("href") or "", re.I)))[:12])
    br.close()
