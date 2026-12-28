# Sonda (só estrutura) num navegador: nos maiores entes sem empresa, entra no portal, clica em Despesa/Pagamento/Credor
# e anota se aparece tabela com CNPJ completo e se há botão de exportar. Não guarda nomes nem CPFs.
import subprocess, sys, re, time
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "playwright"], check=True)
subprocess.run([sys.executable, "-m", "playwright", "install", "--with-deps", "chromium"], check=True, capture_output=True)
import pandas as pd
from playwright.sync_api import sync_playwright
R = pd.read_csv("site_dados/top_entes_portais.csv.gz", sep=";").head(70)
R = R[R.home.fillna("SEM SITE") != "SEM SITE"]
CN = re.compile(r"\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}")
out = []
with sync_playwright() as pw:
    br = pw.chromium.launch()
    for r in R.itertuples():
        t0 = time.time(); best = (0, "", "")
        try:
            pg = br.new_page(); pg.set_default_timeout(40000)
            pg.goto(r.home, wait_until="domcontentloaded"); pg.wait_for_timeout(2500)
            fila = [pg.url]
            for a in pg.locator("a").all()[:400]:
                try:
                    tx = (a.inner_text() or "")[:60]; hr = a.get_attribute("href") or ""
                    if re.search(r"transpar", tx + hr, re.I) and hr.startswith("http"): fila.append(hr)
                except Exception: pass
            vistos = set()
            for u in fila[:4]:
                if u in vistos or time.time() - t0 > 150: continue
                vistos.add(u)
                try:
                    pg.goto(u, wait_until="domcontentloaded"); pg.wait_for_timeout(2500)
                except Exception: continue
                alvos = []
                for a in pg.locator("a").all()[:600]:
                    try:
                        tx = (a.inner_text() or "")[:60]; hr = a.get_attribute("href") or ""
                        if re.search(r"pagament|credor|fornecedor|despesa", tx, re.I) and hr and not hr.startswith(("javascript", "#", "mailto")):
                            alvos.append(pg.url if hr.startswith("#") else (hr if hr.startswith("http") else pg.url.split("/")[0] + "//" + pg.url.split("/")[2] + ("" if hr.startswith("/") else "/") + hr))
                    except Exception: pass
                for v in list(dict.fromkeys(alvos))[:6]:
                    if time.time() - t0 > 150: break
                    try:
                        pg.goto(v, wait_until="domcontentloaded"); pg.wait_for_timeout(3500)
                        txt = pg.inner_text("body")[:400000]
                        n = len(CN.findall(txt)); exp = bool(re.search(r"\b(csv|xlsx?|json|exportar)\b", txt, re.I))
                        if n > best[0] or (not best[1] and n == 0): best = (n, v[:160], "exporta" if exp else "")
                    except Exception: pass
            pg.close()
        except Exception as e:
            best = (0, "erro " + type(e).__name__, "")
        out.append({"uf": r.uf, "mun": r.mun, "mi": r.mi, "cnpjs": best[0], "pagina": best[1], "exporta": best[2]})
        print(r.uf, r.mun, r.mi, best, flush=True)
    br.close()
D = pd.DataFrame(out); D.to_csv("site_dados/top_entes_navegador.csv.gz", sep=";", index=False, compression="gzip")
open("relatorios/top_entes_navegador.md", "w").write(D.to_string(index=False))
