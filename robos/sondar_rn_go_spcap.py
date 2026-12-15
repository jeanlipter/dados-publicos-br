import requests, re, json
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120"}
out = ["# Sonda RN (API), GO (TCM-GO pentaho), capital SP (TCM-SP)\n"]
def g(u, **kw):
    try:
        r = requests.get(u, headers=UA, timeout=120, **kw); return r
    except Exception as e: out.append(f"{u} ERRO {type(e).__name__}"); return None
# RN swagger
for u in ["https://apidadosabertos.tce.rn.gov.br/swagger/docs/v1", "https://apidadosabertos.tce.rn.gov.br/swagger/ui/index"]:
    r = g(u)
    if r is not None:
        out.append(f"\n## {u} → {r.status_code} {len(r.content):,}")
        try:
            js = r.json()
            for p, ms in js.get("paths", {}).items():
                for m, d in ms.items(): out.append(f"- {m.upper()} {p} · {[x.get('name') for x in d.get('parameters', [])]}")
        except Exception: out.append(r.text[:800])
# GO pentaho
for u in ["https://www.tcmgo.tc.br/pentaho/api/repos/cidadao/app/index.html", "https://www.tcmgo.tc.br/site/", "https://www.tcmgo.tc.br/portalcidadao/"]:
    r = g(u)
    if r is not None:
        out.append(f"\n## {u} → {r.status_code} {len(r.content):,}\n```\n{r.text[:1500]}\n```")
        js = re.findall(r'(?:src|href)="([^"]+\.js[^"]*)"', r.text)
        out.append("JS: " + ", ".join(js[:20]))
# TCM-SP (capital)
for u in ["https://iris.tcm.sp.gov.br/Iris/148870", "https://www.tcm.sp.gov.br/", "https://dados.prefeitura.sp.gov.br/dataset?q=empenho", "https://orcamento.sf.prefeitura.sp.gov.br/orcamento/execucao.php"]:
    r = g(u)
    if r is not None:
        links = sorted(set(re.findall(r'href="([^"]+)"', r.text)))
        out.append(f"\n## {u} → {r.status_code} {len(r.content):,}\n" + "\n".join("- " + l for l in links if re.search(r"empenh|despes|execu|dataset|csv|zip|api", l, re.I))[:3000])
open("relatorios/sonda_rn_go_spcap.md", "w").write("\n".join(out))
