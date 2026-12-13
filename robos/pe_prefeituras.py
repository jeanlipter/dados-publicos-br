"""PE: gastos de todas as prefeituras de Pernambuco pela API de dados abertos do TCE-PE (mês a mês)."""
import os, re, json, time, requests
import pandas as pd
UA = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"}
ANOS = (os.environ.get("ANOS") or "2026 2025 2024 2023").split()
os.makedirs("site_dados/pe", exist_ok=True); os.makedirs("relatorios", exist_ok=True)
out = ["# PE — gastos das prefeituras (API do TCE-PE)\n", "Fonte: https://sistemas.tce.pe.gov.br/DadosAbertos/DespesasMunicipais!json\n"]
from concurrent.futures import ThreadPoolExecutor
def pede(ano, mes, mun=None):
    p = {"ANOREFERENCIA": ano}
    if mes: p["MESREFERENCIA"] = mes
    if mun: p["CODIGO_MUNICIPIO"] = mun
    for espera in (0, 10, 30, 90):
        time.sleep(espera)
        try:
            r = requests.get("https://sistemas.tce.pe.gov.br/DadosAbertos/DespesasMunicipais!json", params=p, headers=UA, timeout=600)
            js = json.loads(r.content.decode("iso-8859-1"))["resposta"]
            return js
        except Exception as e:
            erro = e
    raise RuntimeError(f"{ano}-{mes}: {erro}")
# lista de municípios (códigos do TCE-PE)
mjs = json.loads(requests.get("https://sistemas.tce.pe.gov.br/DadosAbertos/Municipios!json", headers=UA, timeout=300).content.decode("iso-8859-1"))["resposta"]["conteudo"]
MUNS = sorted({str(m.get("CODIGO")).strip() for m in mjs if str(m.get("UNIDADEFEDERATIVA")).strip() == "PE" and re.match(r"^P\d+$", str(m.get("CODIGO")).strip())})
if len(MUNS) < 150: raise SystemExit(f"lista de cidades de PE estranha: {len(MUNS)} {MUNS[:5]} {mjs[:2]}")
out.append(f"Municípios na lista do TCE-PE: {len(MUNS)}")
def baixa_mun(ano, mun):
    """Ano inteiro de uma cidade; se bater no limite, mês a mês."""
    try:
        js = pede(ano, None, mun)
        if int(js.get("tamanhoResultado") or 0) < int(js.get("limiteResultado") or 100000):
            return [js], []
        res, cheio = [], []
        for mes in range(1, 13):
            j = pede(ano, mes, mun); res.append(j)
            if int(j.get("tamanhoResultado") or 0) >= int(j.get("limiteResultado") or 100000): cheio.append(f"{mun}/{mes}")
        return res, cheio
    except Exception as e:
        return [], [f"FALHA {mun}: {e}"]
for ano in ANOS:
    partes, n, tot, cheios, falhas = [], 0, {"emp": 0.0, "pago": 0.0}, [], []
    with ThreadPoolExecutor(6) as ex:
        resultados = list(ex.map(lambda m: baixa_mun(ano, m), MUNS))
    for lista, avisos in resultados:
      for a in avisos: (falhas if a.startswith("FALHA") else cheios).append(a)
      for js in lista:
        d = pd.DataFrame(js.get("conteudo") or [])
        if d.empty: continue
        n += len(d)
        for c in ["VALOREMPENHADO", "VALORPAGO"]:
            d[c] = pd.to_numeric(d.get(c), errors="coerce").fillna(0)
        tot["emp"] += d.VALOREMPENHADO.sum(); tot["pago"] += d.VALORPAGO.sum()
        doc = d.CPF_CNPJ.astype(str).str.replace(r"\D", "", regex=True)
        pf = (doc.str.len() == 11) | (d.get("TIPOCREDOR").astype(str) == "1")
        d.loc[pf, "CPF_CNPJ"] = "CPF oculto"; d.loc[pf, "FORNECEDOR"] = "Pessoa física"
        partes.append(d.groupby(["CODIGO_MUNICIPIO", "NOMEUNIDADEGESTORA", "CPF_CNPJ", "FORNECEDOR", "FONTERECURSO"], dropna=False)[["VALOREMPENHADO", "VALORPAGO"]].sum())
    if not partes:
        out.append(f"\n## {ano}: nada baixado · falhas: {falhas}"); continue
    g = pd.concat(partes).groupby(level=list(range(5)), dropna=False).sum().reset_index()
    g.to_csv(f"site_dados/pe/pagamentos_{ano}.csv.gz", index=False, sep=";", compression="gzip")
    out.append(f"\n## {ano}\nLinhas: {n:,} · cidades: {g.CODIGO_MUNICIPIO.nunique():,} · credores: {g.CPF_CNPJ.nunique():,} · empenhado R$ {tot['emp']:,.2f} · pago R$ {tot['pago']:,.2f}")
    out.append(f"Conferência — resumo = total: diferença R$ {abs(g.VALORPAGO.sum() - tot['pago']):,.2f}")
    if cheios: out.append(f"ATENÇÃO: meses que bateram no limite de 100 mil linhas da API (pode faltar dado): {cheios}")
    if falhas: out.append("Falhas: " + "; ".join(falhas))
    top = g[g.CPF_CNPJ != "CPF oculto"].groupby(["CPF_CNPJ", "FORNECEDOR"]).VALORPAGO.sum().sort_values(ascending=False).head(8)
    out.append("\nQuem mais recebeu:\n\n" + top.to_frame("pago").to_markdown(floatfmt=",.2f"))
open("relatorios/pe_prefeituras.md", "w").write("\n".join(out) + "\n")
print("\n".join(out)[:8000])
