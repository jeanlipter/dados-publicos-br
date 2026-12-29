# Coletor genérico num navegador: páginas públicas de contratos/liquidações/credores de portais de prefeituras que mostram CNPJ completo.
# Percorre as páginas da tabela e guarda SÓ CNPJs de 14 dígitos por prefeitura (nada de nome, nada de CPF).
# Inclui todas as prefeituras do MA sem empresa no modelo transparencia.<cidade>.ma.gov.br/acessoInformacao/contratos/contratos.
import subprocess, sys, re, time, unicodedata
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "playwright"], check=True)
subprocess.run([sys.executable, "-m", "playwright", "install", "--with-deps", "chromium"], check=True, capture_output=True)
import pandas as pd
from playwright.sync_api import sync_playwright
def slug(n): return re.sub(r"[^a-z]", "", unicodedata.normalize("NFKD", str(n)).encode("ascii", "ignore").decode().lower())
L = [("MA", "FERNANDO FALCAO", "http://transparencia.fernandofalcao.ma.gov.br/acessoInformacao/contratos/contratos"),
     ("MA", "BREJO", "http://transparencia.brejo.ma.gov.br/acessoInformacao/contratos/contratos"),
     ("MS", "LADARIO", "https://web.qualitysistemas.com.br/contratos_e_convenios/municipio_de_ladario"),
     ("GO", "TROMBAS", "https://trombas.megasofttransparencia.com.br/receitas-e-despesas/liquidacao"),
     ("PR", "NOVA OLIMPIA", "https://novaolimpia.eloweb.net/portaltransparencia/1/liquidacoes/pagas"),
     ("BA", "LENCOIS", "https://transparencia.fatorsistemas.com.br/dados/despesa.php?id=pm_lencois")]
G = pd.read_csv("site_dados/pix_sem_empresa_por_cidade.csv.gz", sep=";")
for r in G[(G.uf == "MA") & ~G.mun.str.startswith("ESTADO")].sort_values("valor_sem_empresa", ascending=False).itertuples():
    u = "http://transparencia.%s.ma.gov.br/acessoInformacao/contratos/contratos" % slug(r.mun)
    if r.mun not in ("FERNANDO FALCAO", "BREJO"): L.append(("MA", r.mun, u))
CN = re.compile(r"\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}")
OUT = set(); T0 = time.time(); res = []
with sync_playwright() as pw:
    br = pw.chromium.launch()
    for uf, mun, u in L:
        if time.time() - T0 > 125 * 60: break
        n0 = len(OUT); t0 = time.time(); pags = 0
        try:
            pg = br.new_page(); pg.set_default_timeout(30000)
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
D.to_csv("site_dados/credores_nav.csv.gz", sep=";", index=False, compression="gzip")
R = pd.DataFrame(res, columns=["uf", "mun", "cnpjs", "paginas"])
open("relatorios/credores_nav.md", "w").write("# Coletor genérico (navegador)\n\nPrefeituras com CNPJ: %d · CNPJs: %d\n\n%s\n" % ((R.cnpjs > 0).sum(), D.cnpj.nunique(), R.to_string(index=False)))
print("fim", (R.cnpjs > 0).sum(), D.cnpj.nunique())
