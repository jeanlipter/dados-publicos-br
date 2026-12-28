# Fornecedores pagos por prefeituras com portal SCPI (<cidade>.scpiweb.com.br), página pública "Despesas por Fornecedor",
# baixados pelo botão público "Exportar JSON" num navegador automático (o mesmo clique que qualquer pessoa faz).
# Para não publicar nome de pessoa física, guarda só a IMPRESSÃO (sha1) do nome normalizado.
import subprocess, sys
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "playwright"], check=True)
subprocess.run([sys.executable, "-m", "playwright", "install", "--with-deps", "chromium"], check=True, capture_output=True)
import re, json, hashlib, unicodedata, os
import pandas as pd
from playwright.sync_api import sync_playwright
def norm(s): return re.sub(r"\s+", " ", re.sub(r"[^A-Z0-9 ]", " ", unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().upper())).strip()
def chave(s): return hashlib.sha1(re.sub(r"\b(LTDA|ME|EPP|EIRELI|S A|SA|MEI)\b", "", norm(s)).replace(" ", "").encode()).hexdigest()[:16]
E = pd.read_csv("site_dados/pix_extratos_empresas.csv.gz", sep=";", dtype=str, usecols=["uf", "mun"]).drop_duplicates()
SUF = os.environ.get("SUF", "")
UFS = os.environ.get("UFS", "AP,RR,TO,MA,PI,AM,PA,AC,RO").split(",")
E = E[E.uf.isin(UFS)]
E = E.sort_values("uf", key=lambda s: s != "RR")
DBG0 = [f"municípios a testar: {len(E)}"]
DBG, L, CN = [], [], []
with sync_playwright() as pw:
    br = pw.chromium.launch()
    ctx = br.new_context(accept_downloads=True, ignore_https_errors=True, user_agent="Mozilla/5.0 (pesquisa transparencia publica)")
    pg = ctx.new_page(); pg.set_default_timeout(30000)
    for _, r in E.iterrows():
        slug = norm(r.mun).lower().replace(" ", "")
        b = f"https://{slug}.scpiweb.com.br/transparencia"
        try:
            pg.wait_for_timeout(500)
            resp = pg.goto(f"{b}/", wait_until="domcontentloaded", timeout=20000)
            if not resp or resp.status != 200 or "SCPI" not in pg.title():
                if slug in ("altoalegre", "pacaraima", "bonfim"): DBG.append(f"{slug}: status {resp.status if resp else None} título {pg.title()[:40]}")
                continue
        except Exception as e:
            if slug in ("altoalegre", "pacaraima", "bonfim"): DBG.append(f"{slug}: erro abrir {type(e).__name__} {str(e)[:120]}")
            continue
        n0 = len(L)
        for ano in range(2020, 2027):
            try:
                pg.goto(f"{b}/", wait_until="networkidle")
                pg.locator("#cmbExercicio_B-1").click()
                pg.locator(f"#cmbExercicio_DDD_L td:text-is('{ano}')").first.click(timeout=15000)
                pg.wait_for_load_state("networkidle"); pg.wait_for_timeout(1500)
                # entra pelo menu público "Despesas por Fornecedor" (a página abre dentro de um quadro, já no modo fornecedor)
                pg.locator("a", has_text="Despesas por Fornecedor").first.evaluate("e => e.click()")
                fr = pg.frame_locator("#frmPaginaAspx")
                try: fr.locator("[id*=DXDataRow]").first.wait_for(timeout=120000)
                except Exception: DBG.append(f"{slug} {ano}: tabela sem linhas na tela"); continue
                with pg.expect_download(timeout=120000) as d:
                    fr.locator("[id*=btnExportarJSON]").first.click(timeout=120000)
                f = d.value.path()
                txt = open(f, "rb").read().decode("utf-8-sig", "replace")
                j = json.loads(txt)
                def acha(o, prof=0):
                    if isinstance(o, list) and o and isinstance(o[0], dict): return o
                    if prof < 4 and isinstance(o, dict):
                        for v in o.values():
                            r_ = acha(v, prof + 1)
                            if r_: return r_
                    if prof < 4 and isinstance(o, list):
                        for v in o[:3]:
                            r_ = acha(v, prof + 1)
                            if r_: return r_
                    return []
                rows = acha(j)
                if not rows:
                    est = type(j).__name__ + (":" + ",".join(list(j)[:8]) if isinstance(j, dict) else f":{len(j)}")
                    DBG.append(f"{slug} {ano}: json sem linhas · estrutura {est} · {len(txt)} bytes"); continue
                k = next((c for c in rows[0] if re.search(r"descri|fornec|nome|credor", c, re.I)), None)
                anos_ok = sum(1 for x in rows if x.get(k))
                kd = next((c for c in rows[0] if re.search(r"insmf|cnpj|cpf|documento", c, re.I)), None)
                for x in rows:
                    doc = re.sub(r"\D", "", str(x.get(kd) or "")) if kd else ""
                    if len(doc) == 14: CN.append({"uf": r.uf, "mun": r.mun, "ano": ano, "cnpj": doc})  # só empresa; CPF descartado
                    if x.get(k): L.append({"uf": r.uf, "mun": r.mun, "ano": ano, "chave": chave(x[k])})
                DBG.append(f"{slug} {ano}: {anos_ok} fornecedores · campos {list(rows[0])[:5]}")
            except Exception as e:
                DBG.append(f"{slug} {ano}: erro {type(e).__name__} {str(e)[:80]}")
        print("ok", r.uf, r.mun, len(L) - n0, flush=True)
    br.close()
D = pd.DataFrame(L).drop_duplicates() if L else pd.DataFrame(columns=["uf", "mun", "ano", "chave"])
_cn = pd.DataFrame(CN, columns=["uf", "mun", "ano", "cnpj"])
if os.path.exists(f"site_dados/credores_scpi{SUF}.csv.gz"): _cn = pd.concat([pd.read_csv(f"site_dados/credores_scpi{SUF}.csv.gz", sep=";", dtype=str), _cn])  # soma com o que já foi coletado
_cn.drop_duplicates().to_csv(f"site_dados/credores_scpi{SUF}.csv.gz", sep=";", index=False, compression="gzip")
if os.path.exists(f"site_dados/fornecedores_scpi{SUF}.csv.gz"): D = pd.concat([pd.read_csv(f"site_dados/fornecedores_scpi{SUF}.csv.gz", sep=";", dtype=str), D]).drop_duplicates()
D.to_csv(f"site_dados/fornecedores_scpi{SUF}.csv.gz", sep=";", index=False, compression="gzip")
rel = ["# Fornecedores das prefeituras com portal SCPI (só impressão do nome)\n", f"Prefeituras: {D.groupby(['uf','mun']).ngroups if len(D) else 0} · registros {len(D)} · CNPJs de empresa: {len({c['cnpj'] for c in CN})}", D.groupby("uf").mun.nunique().to_string() if len(D) else "", "\n## Diagnóstico\n" + "\n".join(DBG0 + DBG[:80])]
open(f"relatorios/fornecedores_scpi{SUF}.md", "w").write("\n".join(rel)); print("\n".join(rel))
