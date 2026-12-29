# Coletor genérico num navegador: páginas públicas de contratos/liquidações/credores de portais de prefeituras que mostram CNPJ completo.
# Percorre as páginas da tabela e guarda SÓ CNPJs de 14 dígitos por prefeitura (nada de nome, nada de CPF).
# Inclui todas as prefeituras do MA sem empresa no modelo transparencia.<cidade>.ma.gov.br/acessoInformacao/contratos/contratos.
import subprocess, sys, re, time, unicodedata
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "playwright"], check=True)
subprocess.run([sys.executable, "-m", "playwright", "install", "--with-deps", "chromium"], check=True, capture_output=True)
import pandas as pd
from playwright.sync_api import sync_playwright
def slug(n): return re.sub(r"[^a-z]", "", unicodedata.normalize("NFKD", str(n)).encode("ascii", "ignore").decode().lower())
L = [("AL", "MATRIZ DE CAMARAGIBE", "https://www.matrizdecamaragibe.al.gov.br/receitas-e-despesas"),
     ("AL", "SAO LUIS DO QUITUNDE", "https://www.saoluisdoquitunde.al.gov.br/receitas-e-despesas"),
     ("SE", "MALHADOR", "https://malhador.se.gov.br/informacao/externo/9/despesas-item-4-1-a-4-3"),
     ("SE", "MOITA BONITA", "https://moitabonita.se.gov.br/despesas"),
     ("PE", "BOM CONSELHO", "https://portaltransparencia.app.br/consultaDespesaConsolidada.aspx?p_i=51&p_t=0"),
     ("AL", "CANAPI", "https://portalpmcanapi.tcgestaopublica.com.br/OrcOrgao"),
     ("AL", "TANQUE D ARCA", "https://transparencia.tanquedarca.al.gov.br/despesas"),
     ("RR", "SAO LUIZ", "https://transparencia.saoluiz.rr.gov.br/categoria/5?sub=30"),
     ("TO", "LUZINOPOLIS", "https://www.luzinopolis.to.gov.br/embed-content/pagamentos")]
G = pd.read_csv("site_dados/pix_sem_empresa_por_cidade.csv.gz", sep=";")
G = G[~G.mun.str.startswith("ESTADO")].sort_values("valor_sem_empresa", ascending=False)
for r in G[G.uf.isin(["SE", "AL", "BA", "PI", "TO", "PE", "PB", "RN", "CE"])].itertuples():
    for u in ("https://%s.%s.gov.br/portaltransparencia/?servico=cidadao/despesa" % (slug(r.mun), r.uf.lower()),
              "http://transparencia.%s.%s.gov.br/acessoInformacao/contratos/contratos" % (slug(r.mun), r.uf.lower())):
        L.append((r.uf, r.mun, u))
CN = re.compile(r"\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}")
OUT = set(); T0 = time.time(); res = []
with sync_playwright() as pw:
    br = pw.chromium.launch()
    for uf, mun, u in L:
        if time.time() - T0 > 125 * 60: break
        n0 = len(OUT); t0 = time.time(); pags = 0
        try:
            pg = br.new_page(); pg.set_default_timeout(15000)
            pg.goto(u, wait_until="domcontentloaded"); pg.wait_for_timeout(3000)
            JS_LEN = "() => { try { $.fn.dataTable.tables().forEach(t => $(t).DataTable().page.len(1000).draw(false)); return 1 } catch(e) { return 0 } }"
            JS_NEXT = "() => { let m = 0; try { $.fn.dataTable.tables().forEach(t => { const d = $(t).DataTable(); const i = d.page.info(); if (i.page < i.pages - 1) { d.page('next').draw('page'); m = 1 } }) } catch(e) {} return m }"
            dt = pg.evaluate(JS_LEN); pg.wait_for_timeout(4000)
            for _ in range(400):
                if time.time() - t0 > 600: break
                pags += 1
                for c in CN.findall(pg.inner_text("body")):
                    OUT.add((uf, mun, re.sub(r"\D", "", c)))
                if dt:
                    if not pg.evaluate(JS_NEXT): break
                    pg.wait_for_timeout(2500); continue
                nx = pg.locator("a.paginate_button.next:not(.disabled), li.next:not(.disabled) a, a[rel=next], a:text-is('Próximo'), a:text-is('Próxima'), a:text-is('›'), a:text-is('»')")
                if nx.count() == 0: break
                antes = pg.inner_text("body")[:3000]
                try:
                    nx.first.click(); pg.wait_for_timeout(1500)
                except Exception: break
                if pg.inner_text("body")[:3000] == antes: break
            pg.close()
        except Exception as e:
            print("erro", uf, mun, type(e).__name__, flush=True)
        res.append((uf, mun, len(OUT) - n0, pags)); print("ok", uf, mun, "cnpjs", len(OUT) - n0, "paginas", pags, flush=True)
    br.close()
D = pd.DataFrame(sorted(OUT), columns=["uf", "mun", "cnpj"]); D["ano"] = ""; D["portal"] = "navegador"
D.to_csv("site_dados/credores_nav2.csv.gz", sep=";", index=False, compression="gzip")
R = pd.DataFrame(res, columns=["uf", "mun", "cnpjs", "paginas"])
open("relatorios/credores_nav2.md", "w").write("# Coletor genérico (navegador)\n\nPrefeituras com CNPJ: %d · CNPJs: %d\n\n%s\n" % ((R.cnpjs > 0).sum(), D.cnpj.nunique(), R.to_string(index=False)))
print("fim", (R.cnpjs > 0).sum(), D.cnpj.nunique())
