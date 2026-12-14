"""CE: empenhos e pagamentos de todas as prefeituras do Ceará pela API de dados abertos do TCE-CE (SIM)."""
import os, re, time, json, requests
import pandas as pd
from concurrent.futures import ThreadPoolExecutor
UA = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"}
B = "https://api-dados-abertos.tce.ce.gov.br/sim"
ANO = int(os.environ["ANO"]); PARTE = int(os.environ.get("PARTE", 0)); NPARTES = int(os.environ.get("NPARTES", 1))
INICIO = time.time(); ORC = float(os.environ.get("MINUTOS", 240)) * 60
os.makedirs("site_dados/ce", exist_ok=True); os.makedirs("relatorios", exist_ok=True)
out = [f"# CE — prefeituras {ANO} (API do TCE-CE)\n", f"Fonte: {B}/ (notas_empenhos e notas_pagamentos)\n"]
def pede(p, **kw):
    for espera in (0, 10, 30):
        time.sleep(espera)
        try:
            r = requests.get(B + p, params=kw, headers=UA, timeout=150)
            if r.status_code == 200: return r.json()["elements"]
            erro = f"HTTP {r.status_code} {r.text[:200]}"
        except Exception as e:
            erro = f"{type(e).__name__}"
    raise RuntimeError(f"{p} {kw}: {erro}")
def tudo(p, **kw):
    lin, i = [], 0
    while True:
        e = pede(p, **kw, **{"$count": 1000, "$start_index": i})
        lin += e
        if len(e) < 1000: return lin
        i += 1000
muns = pede("/municipios", **{"$count": 1000})
MUNS = {m["codigo_municipio"]: m["nome_municipio"] for m in muns if m.get("codigo_municipio_ibge")}
MUNS = {k: v for i, (k, v) in enumerate(sorted(MUNS.items())) if i % NPARTES == PARTE}
out.append(f"Municípios: {len(MUNS)}")
falhas = []
def baixa(args):
    p, cod, mes = args
    if time.time() - INICIO > (ORC * 0.55 if p == "/notas_empenhos" else ORC):
        falhas.append(f"sem tempo {p} {cod} {mes}"); return []
    try:
        return tudo(p, codigo_municipio=cod, exercicio_orcamento=ANO * 100, data_referencia_doc=ANO * 100 + mes)
    except Exception as e:
        falhas.append(str(e)[:200]); return []
ult = 12 if ANO < 2026 else 12
tarefas = [(cod, m) for cod in MUNS for m in range(1, ult + 1)]
res = {}
for p in ["/notas_empenhos", "/notas_pagamentos"]:
    ORC_P = ORC * (0.55 if p == "/notas_empenhos" else 1.0)
    with ThreadPoolExecutor(16) as ex:
        lin = [x for l in ex.map(baixa, [(p, c, m) for c, m in tarefas]) for x in l]
    res[p] = pd.DataFrame(lin)
    out.append(f"\n## {p}: {len(lin):,} linhas · campos: {list(res[p].columns)[:60]}")
out.append(f"\nFalhas de consulta: {len(falhas)} (sem tempo: {sum(1 for f in falhas if f.startswith('sem tempo'))}) {falhas[:5]}")
emp, pag = res["/notas_empenhos"], res["/notas_pagamentos"]
if len(emp):
    emp["valor_empenhado"] = pd.to_numeric(emp["valor_empenhado"], errors="coerce").fillna(0)
    doc = emp["numero_documento_negociante"].astype(str).str.replace(r"\D", "", regex=True)
    pf = doc.str.len() <= 11
    emp["credor_id"] = doc.where(~pf, "CPF oculto"); emp["credor"] = emp["nome_negociante"].where(~pf, "Pessoa física")
    emp["municipio"] = emp["codigo_municipio"].map(MUNS)
    chave = ["codigo_municipio", "codigo_orgao", "codigo_unidade_orcamentaria", "numero_empenho"]
    for c in chave: emp[c] = emp[c].astype(str).str.strip()
    if len(pag):
        vcols = [c for c in pag.columns if c.startswith("valor")]
        out.append(f"Colunas de valor dos pagamentos: {vcols}")
        vp = next((c for c in vcols if re.search(r"pag", c)), vcols[0] if vcols else None)
        pag["pago"] = pd.to_numeric(pag[vp], errors="coerce").fillna(0) if vp else 0
        for c in chave:
            if c in pag.columns: pag[c] = pag[c].astype(str).str.strip()
        ch = [c for c in chave if c in pag.columns]
        pg = pag.groupby(ch, dropna=False)["pago"].sum().reset_index()
        e1 = emp.drop_duplicates(chave)[chave + ["municipio", "credor_id", "credor", "codigo_fonte", "codigo_funcao"]]
        pj = pg.merge(e1, on=ch, how="left")
        out.append(f"Pagamentos: R$ {pag['pago'].sum():,.2f} · ligados a um empenho: R$ {pj.loc[pj.credor_id.notna(), 'pago'].sum():,.2f}")
    else:
        pj = pd.DataFrame()
    keys = ["municipio", "credor_id", "credor", "codigo_fonte", "codigo_funcao"]
    ge = emp.fillna({k: "(não informado)" for k in keys}).groupby(keys)["valor_empenhado"].sum().reset_index()
    if len(pj):
        gp = pj.fillna({k: "(não informado)" for k in keys}).groupby(keys)["pago"].sum().reset_index()
        g = ge.merge(gp, on=keys, how="outer").fillna({"valor_empenhado": 0, "pago": 0})
    else:
        g = ge.assign(pago=0.0)
    g = g.rename(columns={"valor_empenhado": "empenhado"})
    g.to_csv(f"site_dados/ce/pagamentos_{ANO}_p{PARTE}.csv.gz", sep=";", index=False)
    out.append(f"\nCidades: {g.municipio.nunique()} · empenhado R$ {g.empenhado.sum():,.2f} (total bruto R$ {emp.valor_empenhado.sum():,.2f}) · pago R$ {g.pago.sum():,.2f}")
    out.append(f"Conferência empenhado: diferença R$ {g.empenhado.sum() - emp.valor_empenhado.sum():,.2f}")
    f = g.groupby("codigo_fonte")[["empenhado", "pago"]].sum().sort_values("empenhado", ascending=False)
    out.append("\nFontes (top 25):\n" + f.head(25).to_markdown(floatfmt=",.2f"))
    out.append("\nFontes com 706/710: \n" + f[f.index.astype(str).str.contains(r"706|710")].to_markdown(floatfmt=",.2f"))
open(f"relatorios/ce_{ANO}_p{PARTE}.md", "w").write("\n".join(out) + "\n")
print("\n".join(out)[:5000])
