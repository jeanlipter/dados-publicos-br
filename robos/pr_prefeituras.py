"""PR: gastos das 399 prefeituras (e câmaras, autarquias) pelo Download de Dados do TCE-PR (PIT / SIM-AM).
Pagamento → empenho (quem recebeu). Estornos de pagamento são descontados. Nada é descartado."""
import os, io, re, zipfile, requests, collections
import xml.etree.ElementTree as ET
import pandas as pd
UA = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"}
ANOS = (os.environ.get("ANOS") or "2025 2024 2023 2026").split()
os.makedirs("site_dados/pr", exist_ok=True); os.makedirs("relatorios", exist_ok=True)
out = ["# PR — gastos das prefeituras (TCE-PR, Portal Informação para Todos)\n", "Fonte: https://pit.tce.pr.gov.br/Dados/DadosConsulta/Consolidado\n",
       "Regra: valor pago = pagamentos (vlOperacao) − estornos de pagamento. Pagamento ligado ao empenho para saber quem recebeu.\n"]
def num(x):
    try: return round(float(x), 2)
    except Exception: return 0.0
def linhas(zi, sufixo, tag):
    nome = next((n for n in zi.namelist() if n.endswith(sufixo)), None)
    if not nome: return
    dados = zi.read(nome)
    # alguns arquivos trazem caracteres de controle escritos como &#x1; — inválidos em XML; removidos sem perder o registro
    dados = re.sub(rb"&#(?:x0*(?:[0-8bBcCeEfF]|1[0-9a-fA-F])|0*(?:[0-8]|1[1-2]|1[4-9]|2[0-9]|3[01]));", b"", dados)
    for _, el in ET.iterparse(io.BytesIO(dados)):
        if el.tag == tag:
            yield el.attrib
        el.clear()
for ano in ANOS:
    f = f"/tmp/pr{ano}.zip"
    try:
        with requests.get(f"https://pit.tce.pr.gov.br/Arquivos/{ano}_PIT_TodosArquivos.zip", headers=UA, stream=True, timeout=3600) as r:
            r.raise_for_status()
            with open(f, "wb") as w:
                for c in r.iter_content(1 << 22): w.write(c)
        z = zipfile.ZipFile(f)
    except Exception as e:
        out.append(f"\n## {ano}: FALHA ao baixar {e}"); continue
    desp = [n for n in z.namelist() if n.endswith("_Despesa.zip")]
    agg = collections.defaultdict(lambda: [0.0, 0.0])  # chave → [empenhado, pago]
    tot = {"emp": 0.0, "pag": 0.0, "est": 0.0, "sem_emp": 0.0}
    nlin, falhas, cidades = 0, [], set()
    for n in desp:
        try:
            zi = zipfile.ZipFile(io.BytesIO(z.read(n)))
            emp = {}
            for a in linhas(zi, "_Empenho.xml", "Empenho"):
                doc = re.sub(r"\D", "", a.get("nrDocCredor", "")); tipo = a.get("sgDocCredor", "").strip().upper()
                pf = tipo == "CPF" or len(doc) == 11 or "*" in a.get("nrDocCredor", "")
                k = (a.get("cdIBGE", ""), a.get("nmMunicipio", ""), a.get("nmEntidade", ""),
                     "CPF oculto" if pf else (doc or "(não informado)"), "Pessoa física" if pf else (a.get("nmCredor", "") or "(não informado)").strip(),
                     " ".join(str(v) for kk, v in a.items() if re.search(r"fonte", kk, re.I))[:120] or "(não informado)")
                emp[a.get("idEmpenho")] = k
                v = num(a.get("vlEmpenho")); agg[k][0] += v; tot["emp"] += v; nlin += 1; cidades.add(k[0])
            mun = n.split("_")[1]
            def chave(ide):
                return emp.get(ide) or (mun, "", "(empenho de ano anterior)", "(empenho de ano anterior)", "(empenho de ano anterior)", "(empenho de ano anterior)")
            for a in linhas(zi, "_EmpenhoLiquidacao.xml", "EmpenhoLiquidacao"):
                tot["liq"] = tot.get("liq", 0.0) + num(a.get("vlLiquidacaoLiquido"))
            for a in linhas(zi, "_EmpenhoPagamento.xml", "EmpenhoPagamento"):
                tot["pag_bruto_campo"] = tot.get("pag_bruto_campo", 0.0) + num(a.get("vlPagamentoBruto"))
                tot["n_pag"] = tot.get("n_pag", 0) + 1
                v = num(a.get("vlOperacao")); k = chave(a.get("idEmpenho"))
                if a.get("idEmpenho") not in emp: tot["sem_emp"] += v
                agg[k][1] += v; tot["pag"] += v
            for a in linhas(zi, "_EmpenhoPagamentoEstorno.xml", "EmpenhoPagamentoEstorno"):
                v = num(a.get("vlEstorno")); k = chave(a.get("idEmpenho"))
                agg[k][1] -= v; tot["est"] += v
        except Exception as e:
            falhas.append(f"{n}: {type(e).__name__} {str(e)[:100]}")
    g = pd.DataFrame([(*k, v[0], v[1]) for k, v in agg.items()], columns=["ibge", "municipio", "entidade", "credor_id", "credor", "fonte", "empenhado", "pago"])
    g.to_csv(f"site_dados/pr/pagamentos_{ano}.csv.gz", index=False, sep=";", compression="gzip")
    pago = round(tot["pag"] - tot["est"], 2)
    g["pago"] = g.pago.round(2); g["empenhado"] = g.empenhado.round(2)
    out.append(f"\n## {ano}\nArquivos de cidade: {len(desp)} · cidades com empenho: {len(cidades)} · empenhos: {nlin:,} · credores: {g.credor_id.nunique():,}")
    out.append(f"Empenhado R$ {tot['emp']:,.2f} · pagamentos R$ {tot['pag']:,.2f} − estornos R$ {tot['est']:,.2f} = pago R$ {pago:,.2f}")
    out.append(f"Liquidado (líquido) R$ {tot.get('liq',0):,.2f} · pagamentos: {tot.get('n_pag',0):,} registros · campo vlPagamentoBruto numérico soma R$ {tot.get('pag_bruto_campo',0):,.2f}")
    out.append(f"Pagos de empenhos de anos anteriores (restos a pagar): R$ {tot['sem_emp']:,.2f}")
    out.append(f"Conferência resumo = total (pago): diferença R$ {abs(g.pago.sum() - pago):,.2f} · (empenhado): R$ {abs(g.empenhado.sum() - tot['emp']):,.2f}")
    if falhas: out.append("Falhas: " + "; ".join(falhas[:20]))
    top = g[~g.credor_id.isin(["CPF oculto", "(empenho de ano anterior)"])].groupby(["credor_id", "credor"]).pago.sum().sort_values(ascending=False).head(8)
    out.append("\nQuem mais recebeu:\n\n" + top.to_frame().to_markdown(floatfmt=",.2f"))
    out.append("Fontes de recurso mais pagas:\n\n" + g.groupby("fonte").pago.sum().sort_values(ascending=False).head(12).to_frame().to_markdown(floatfmt=",.2f"))
    os.remove(f)
    open("relatorios/pr_prefeituras.md", "w").write("\n".join(out) + "\n")
print("\n".join(out))
