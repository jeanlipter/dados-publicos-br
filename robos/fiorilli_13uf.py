# Coleta da emenda PIX (FONTE_STN 1.706) paga a empresas pelas prefeituras Fiorilli com dados abertos JSON nos 13 estados.
# Ano inteiro por consulta (sem repetir empenho), só CNPJ (pessoa física nunca é gravada).
import re, time, requests
import pandas as pd
from concurrent.futures import ThreadPoolExecutor
H = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia publica)"}
B = pd.read_csv("site_dados/fiorilli_bases_13uf.csv.gz", sep=";").dropna(subset=["base"])
def dig(s): return re.sub(r"\D", "", str(s or ""))
def num(s):
    s = str(s or "0").strip()
    if "," in s: s = s.replace(".", "").replace(",", ".")
    try: return float(s)
    except ValueError: return 0.0
def pega(base, ano, emp):
    u = (f"{base}/VersaoJson/Despesas/?ConectarExercicio={ano}&Listagem=DespesasGerais&DiaInicioPeriodo=01&MesInicialPeriodo=01"
         f"&DiaFinalPeriodo=31&MesFinalPeriodo=12&Ano={ano}&Empresa={emp}&MostrarFornecedor=True&MostraDadosConsolidado=True"
         f"&UFParaFiltroCOVID=&MostrarCNPJFornecedor=True&ApenasIDEmpenho=False")
    for t in (0, 15, 45):
        time.sleep(t)
        try:
            r = requests.get(u, headers=H, timeout=1200)
            if r.ok and r.text.strip()[:1] == "[": return r.json()
        except Exception: pass
    return None
def cidade(row):
    mun = re.sub(r"^Prefeitura Municipal de ", "", str(row.entidade))
    linhas, falhas = [], []
    for ano in (2023, 2024, 2025, 2026):
        j = pega(row.base, ano, str(int(row.emp)))
        if j is None: falhas.append(ano); continue
        for x in j:
            linhas.append({"uf": row.uf, "mun": mun, "ano": ano, "fonte": str(x.get("FONTE_STN", "")),
                           "doc": dig(x.get("CPFFORMATADO") or x.get("CNPJFORNECEDOR") or x.get("CNPJ") or ""),
                           "emp": f'{x.get("EMPRESA")}-{x.get("CODIGO")}-{x.get("TPEM")}', "nome": x.get("NOMEFOR", ""),
                           "pago": num(x.get("PAGO") or x.get("VALORPAGO") or 0)})
    return linhas, (mun, row.uf, falhas)
with ThreadPoolExecutor(8) as ex:
    res = list(ex.map(cidade, B.itertuples()))
D = pd.DataFrame([l for ls, _ in res for l in ls])
falhas = [f for _, f in res if f[2]]
D = D.drop_duplicates(["uf", "mun", "ano", "emp", "fonte"])
pix = D[D.fonte.str.replace(".", "", regex=False).str.startswith("1706")]
pj = pix[pix.doc.str.len() == 14]
P = pj.groupby(["uf", "ano", "mun", "doc", "nome"]).pago.sum().reset_index().rename(columns={"doc": "cnpj", "nome": "empresa"})
P = P[P.pago > 0]
P.to_csv("site_dados/fiorilli13_pix_pares.csv.gz", sep=";", index=False, compression="gzip")
rel = [f"# Emenda PIX nas prefeituras Fiorilli dos 13 estados\n", f"Prefeituras: {len(B)} · registros {len(D):,} · pago total R$ {D.pago.sum():,.2f}",
       f"Emenda PIX (1.706) paga: R$ {pix.pago.sum():,.2f} · a empresas R$ {pj.pago.sum():,.2f} · cidades com PIX {pix.mun.nunique()}",
       "\nPor estado: " + ", ".join(f"{k}: R$ {v/1e6:,.1f} mi" for k, v in pj.groupby('uf').pago.sum().items()),
       "Por ano: " + ", ".join(f"{k}: R$ {v/1e6:,.1f} mi" for k, v in pj.groupby('ano').pago.sum().items()),
       "\n## Cidades\n" + pj.groupby(["uf", "mun"]).pago.sum().sort_values(ascending=False).head(20).map(lambda x: f"R$ {x:,.0f}").to_string(),
       "\n## Empresas\n" + pj.groupby("nome").pago.sum().sort_values(ascending=False).head(15).map(lambda x: f"R$ {x:,.0f}").to_string(),
       "\n## Anos que não responderam\n" + "\n".join(f"- {m} ({u}): {a}" for m, u, a in falhas)]
open("relatorios/fiorilli_13uf.md", "w").write("\n".join(rel))
