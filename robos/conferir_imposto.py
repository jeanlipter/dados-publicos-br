"""Parte 1.1: o imposto arrecadado (Receita Federal) conferido com o Resultado do Tesouro Nacional (RTN).
As duas fontes medem coisas um pouco diferentes (a Receita mostra o que entrou; o Tesouro mostra a receita do governo central,
com outras receitas e descontos). Por isso a conferência mostra a diferença mês a mês e explica de onde ela vem, sem forçar o fechamento."""
import io, os, re, requests
import pandas as pd
UA = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"}
os.makedirs("relatorios", exist_ok=True)
out = ["# Parte 1.1 — imposto arrecadado x Tesouro\n"]

# Receita Federal
f = "dados/arrecadacao_estado.csv.gz"
if not os.path.exists(f):
    r = requests.get("https://www.gov.br/receitafederal/dados/arrecadacao-estado.csv", headers=UA, timeout=300)
    pd.read_csv(io.BytesIO(r.content), sep=";", dtype=str, encoding="latin-1").to_csv(f, index=False, compression="gzip", sep=";")
rf = pd.read_csv(f, sep=";", dtype=str)
ano_c = next(c for c in rf.columns if re.fullmatch(r"ano", c, re.I)); mes_c = next(c for c in rf.columns if re.fullmatch(r"m.s", c, re.I))
vals = [c for c in rf.columns if c not in (ano_c, mes_c) and not re.fullmatch(r"uf", c, re.I)]
num = rf[vals].apply(lambda s: pd.to_numeric(s.astype(str).str.replace(".", "", regex=False).str.replace(",", ".", regex=False), errors="coerce")).fillna(0)
rf["total"] = num.sum(axis=1)
meses = {m: i for i, m in enumerate(["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"], 1)}
rf["m"] = rf[mes_c].astype(str).str.lower().map(lambda x: meses.get(x, pd.to_numeric(x, errors="coerce")))
rec = rf[rf[ano_c].isin(["2024", "2025", "2026"])].groupby([rf[ano_c], "m"]).total.sum()
out.append(f"Receita Federal — colunas de imposto somadas: {len(vals)} · UFs: {rf[next(c for c in rf.columns if re.fullmatch(r'uf', c, re.I))].nunique()}")
out.append("\nArrecadação por ano (Receita Federal, soma das colunas de impostos e contribuições):\n\n" + rec.groupby(level=0).sum().to_frame("R$").to_markdown(floatfmt=",.2f"))

# Tesouro (RTN) — série histórica mensal, via catálogo de dados do Tesouro Transparente
try:
    pk = requests.get("https://www.tesourotransparente.gov.br/ckan/api/3/action/package_show",
                      params={"id": "ab56485b-9c40-4efb-8563-9ce3e1973c4b"}, headers=UA, timeout=120).json()["result"]
    res = [x for x in pk["resources"] if str(x.get("url", "")).lower().endswith((".xlsx", ".xls"))]
    out.append("\nArquivos do Tesouro encontrados: " + "; ".join(x["name"] for x in res))
    x = next((x for x in res if re.search(r"s.rie.*hist|serie", x["name"], re.I)), res[0])
    xl = pd.ExcelFile(io.BytesIO(requests.get(x["url"], headers=UA, timeout=300).content))
    out.append(f"Usando: {x['name']} · abas: {', '.join(xl.sheet_names[:15])}")
    aba = next((s for s in xl.sheet_names if re.search(r"1\.1|mensal|tabela", s, re.I)), xl.sheet_names[0])
    t = xl.parse(aba, header=None)
    # acha a linha de datas e as linhas de receita
    hdr = next(i for i in range(min(15, len(t))) if t.iloc[i].astype(str).str.contains(r"20\d\d|jan", case=False, regex=True).sum() > 12)
    datas = pd.to_datetime(t.iloc[hdr, 1:], errors="coerce")
    linhas = {}
    for i in range(hdr + 1, min(hdr + 60, len(t))):
        nome = str(t.iloc[i, 0]).strip()
        if re.search(r"receita total|receita administrada|incentivos fiscais|arrecada..o l.quida para o rgps|receitas n.o administradas", nome, re.I):
            linhas[nome] = pd.to_numeric(t.iloc[i, 1:], errors="coerce").values
    tes = pd.DataFrame(linhas, index=datas).dropna(how="all")
    tes = tes[tes.index.year >= 2024]
    out.append(f"\nAba usada: {aba} · linhas: {', '.join(linhas)}")
    adm = next((c for c in tes.columns if re.search(r"administrada", c, re.I)), None)
    rgps = next((c for c in tes.columns if re.search(r"rgps", c, re.I)), None)
    if adm:
        comp = pd.DataFrame({"tesouro_adm_rfb_mi": tes[adm], "tesouro_rgps_mi": tes[rgps] if rgps else 0})
        comp["ano"], comp["m"] = comp.index.year.astype(str), comp.index.month
        comp = comp.set_index(["ano", "m"])
        comp["receita_federal_mi"] = rec / 1e6
        comp["diferenca_mi"] = comp.receita_federal_mi - comp.tesouro_adm_rfb_mi - comp.tesouro_rgps_mi
        comp["diferenca_%"] = 100 * comp.diferenca_mi / comp.receita_federal_mi
        out.append("\nMês a mês, em R$ milhões (Tesouro: receita administrada pela Receita + previdência):\n\n" + comp.dropna(subset=["receita_federal_mi"]).to_markdown(floatfmt=",.1f"))
        out.append("\nComo ler: as duas fontes não são iguais por definição. O Tesouro registra pelo dia em que o dinheiro chega à conta única "
                   "e trata algumas receitas de outro jeito (ex.: parcelamentos, restituições). Diferença pequena e estável = as fontes conversam. "
                   "Mês com diferença fora do padrão = item para explicar.")
except Exception as e:
    out.append(f"\nNão consegui ler a série do Tesouro: {type(e).__name__}: {e}")
open("relatorios/imposto.md", "w").write("\n".join(out) + "\n")
print("\n".join(out)[:8000])
