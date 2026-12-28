# Município Online (municipioonline.com.br): aba "Pagamentos" do portal da prefeitura, lida num navegador.
# Guarda SÓ o CNPJ (14 dígitos) dos credores-empresa pagos em 2023–2026. Nada de nome, nada de CPF.
import subprocess, sys, re, unicodedata, time, os
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "playwright"], check=True)
subprocess.run([sys.executable, "-m", "playwright", "install", "--with-deps", "chromium"], check=True, capture_output=True)
import pandas as pd, requests, urllib3
from playwright.sync_api import sync_playwright
urllib3.disable_warnings()
H = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia publica)"}
def slug(n): return re.sub(r"[^a-z]", "", unicodedata.normalize("NFKD", str(n)).encode("ascii", "ignore").decode().lower())
G = pd.read_csv("site_dados/pix_sem_empresa_por_cidade.csv.gz", sep=";")
G = G[~G.mun.str.startswith("ESTADO")].sort_values("valor_sem_empresa", ascending=False)
ALVO = []
for r in G.itertuples():
    u = "https://www.municipioonline.com.br/%s/prefeitura/%s/cidadao/despesa" % (r.uf.lower(), slug(r.mun))
    try:
        x = requests.get(u, headers=H, timeout=30, verify=False)
        if x.ok and "btnFiltrarPagamentos" in x.text: ALVO.append((r.uf, r.mun, u))
    except Exception: pass
print("prefeituras Município Online:", len(ALVO), flush=True)
pd.DataFrame(ALVO, columns=["uf", "mun", "url"]).to_csv("site_dados/mol_prefeituras.csv.gz", sep=";", index=False, compression="gzip")
CN = re.compile(r"\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}")
OUT = set()
T_INI = time.time()
def periodo(pg, ini, fim):
    pg.fill("#body_txtDtInicioPagamentos, input[name$='txtDtInicioPagamentos']", ini)
    pg.fill("#body_txtDtFimPagamentos, input[name$='txtDtFimPagamentos']", fim)
    pg.evaluate("document.getElementById('btnFiltrarPagamentos').click()")
    pg.wait_for_load_state("networkidle"); pg.wait_for_timeout(2500)
with sync_playwright() as pw:
    br = pw.chromium.launch()
    for uf, mun, u in ALVO:
        if time.time() - T_INI > 115 * 60: print('tempo esgotado; resto fica para a próxima rodada', flush=True); break
        n0 = len(OUT); t0 = time.time()
        try:
            pg = br.new_page(); pg.set_default_timeout(90000)
            pg.goto(u, wait_until="networkidle")
            pg.locator("a:text-is('Pagamentos')").first.click(); pg.wait_for_timeout(3000)
            for ano in (2023, 2024, 2025, 2026):
                for m in range(1, 13):
                    if time.time() - t0 > 900 or time.time() - T_INI > 125 * 60: break
                    fim_dia = 28 if m == 2 else (30 if m in (4, 6, 9, 11) else 31)
                    try: periodo(pg, "01/%02d/%d" % (m, ano), "%02d/%02d/%d" % (fim_dia, m, ano))
                    except Exception: continue
                    for _ in range(300):  # páginas da tabela
                        tb = [t for t in pg.locator("table").all() if "CPF/CNPJ Credor" in (t.inner_text()[:400] or "")]
                        if not tb: break
                        for c in CN.findall(tb[0].inner_text()):
                            OUT.add((uf, mun, ano, re.sub(r"\D", "", c)))
                        nx = pg.locator("a.paginate_button.next:not(.disabled), li.next:not(.disabled) a, a:text-is('Próximo'), a:text-is('›')")
                        if nx.count() == 0: break
                        try:
                            nx.first.click(); pg.wait_for_load_state("networkidle"); pg.wait_for_timeout(800)
                        except Exception: break
            pg.close()
        except Exception as e:
            print("erro", uf, mun, type(e).__name__, flush=True)
        print("ok", uf, mun, "cnpjs", len(OUT) - n0, flush=True)
    br.close()
D = pd.DataFrame(sorted(OUT), columns=["uf", "mun", "ano", "cnpj"])
D["portal"] = "municipioonline"
D.to_csv("site_dados/credores_mol.csv.gz", sep=";", index=False, compression="gzip")
open("relatorios/credores_mol.md", "w").write("# Município Online\n\nPrefeituras: %d · CNPJs distintos: %d\n" % (D.mun.nunique(), D.cnpj.nunique()))
print("fim", D.mun.nunique(), D.cnpj.nunique())
