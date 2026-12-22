"""AP: pagamentos das prefeituras que usam o portal Fiorilli (SCPI), pela area oficial de dados abertos JSON
(uso livre, sem cadastro). Liga fonte do dinheiro (FONTE_STN 1.706 = emenda PIX da Uniao) ao fornecedor (CNPJ).
Guarda so empresas (CNPJ); pessoa fisica nunca e gravada."""
import re, time, json, requests, unicodedata
import pandas as pd
H = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia publica)"}
CIDADES = {"AMAPA": "amapa", "SERRA DO NAVIO": "serradonavio"}
def dig(s): return re.sub(r"\D", "", str(s or ""))
def num(s):
    s = str(s or "0").strip()
    if "," in s: s = s.replace(".", "").replace(",", ".")
    try: return float(s)
    except ValueError: return 0.0
CONS = "True"
def pega(base, ano, mes, emp, mes_fim=None):
    global CONS
    mes_fim = mes_fim or mes
    u = (f"{base}/VersaoJson/Despesas/?ConectarExercicio={ano}&Listagem=DespesasGerais&DiaInicioPeriodo=01&MesInicialPeriodo={mes:02d}"
         f"&DiaFinalPeriodo=31&MesFinalPeriodo={mes_fim:02d}&Ano={ano}&Empresa={emp}&MostrarFornecedor=True&MostraDadosConsolidado={CONS}"
         f"&UFParaFiltroCOVID=&MostrarCNPJFornecedor=True&ApenasIDEmpenho=False")
    for t in (0, 10, 30):
        time.sleep(t)
        try:
            r = requests.get(u, headers=H, timeout=900)
            if r.ok and r.text.strip()[:1] == "[": return r.json()
        except Exception: pass
    return None
out = ["# Amapá — prefeituras no portal Fiorilli (dados abertos JSON)\n"]
pares, fontes, chaves = [], [], set()
for cid, slug in CIDADES.items():
    base = f"http://contabil.siafic{slug}.net/transparencia"
    emp = None
    for cons in ("True", "False"):
        CONS = cons
        for e in ("2", "1", "3", "4"):  # acha o codigo da entidade que responde
            j = pega(base, 2025, 1, e)
            if j is not None: emp = e; break
        if emp: break
    if emp is None:
        out.append(f"\n{cid}: portal não respondeu aos dados abertos"); print(out[-1], flush=True); continue
    linhas = []
    for ano in (2023, 2024, 2025, 2026):
        j = pega(base, ano, 1, emp, 12)  # o ano inteiro numa consulta: valores do periodo, sem repetir empenho mes a mes
        if j:
            for x in j:
                chaves.update(x.keys())
                linhas.append({"ano": ano, "fonte": str(x.get("FONTE_STN", "")), "fonte_desc": x.get("FONCODIGODESC", ""),
                               "doc": dig(x.get("CPFFORMATADO") or x.get("CNPJFORNECEDOR") or x.get("CNPJ") or ""), "emp": f'{x.get("EMPRESA")}-{x.get("CODIGO")}-{x.get("TPEM")}',
                               "nome": x.get("NOMEFOR", ""), "pago": num(x.get("PAGO") or x.get("VALORPAGO") or 0),
                               "empenhado": num(x.get("EMPENHADO") or x.get("VALOREMPENHADO") or 0)})
    d = pd.DataFrame(linhas)
    if not d.empty: d = d.drop_duplicates(["ano", "emp", "fonte"])
    if d.empty:
        out.append(f"\n{cid}: sem registros"); continue
    fontes.append(d.groupby(["ano", "fonte", "fonte_desc"]).agg(pago=("pago", "sum"), empenhado=("empenhado", "sum")).reset_index().assign(mun=cid))
    pix = d[d.fonte.str.replace(".", "", regex=False).str.startswith("1706")]
    pj = pix[pix.doc.str.len() > 11]
    pares.append(pj.groupby(["ano", "doc", "nome"]).pago.sum().reset_index().rename(columns={"doc": "cnpj", "nome": "empresa"}).assign(mun=cid))
    out.append(f"\n{cid} (entidade {emp}): {len(d):,} registros; pago total R$ {d.pago.sum():,.2f}; emenda PIX (1.706) pago R$ {pix.pago.sum():,.2f}, empenhado R$ {pix.empenhado.sum():,.2f}")
    print(out[-1], flush=True)
out.append("\nCampos vistos: " + ", ".join(sorted(chaves)))
if fontes:
    pd.concat(fontes).to_csv("site_dados/ap_fiorilli2_fontes.csv.gz", sep=";", index=False, compression="gzip")
if pares:
    p = pd.concat(pares); p = p[p.pago > 0][["ano", "mun", "cnpj", "empresa", "pago"]]
    p.to_csv("site_dados/ap_fiorilli2_pix_pares.csv.gz", sep=";", index=False, compression="gzip")
    out.append("\n## Emenda PIX paga a empresas\n\n" + p.groupby(["mun", "ano"]).pago.sum().reset_index().to_markdown(index=False, floatfmt=",.2f"))
open("relatorios/fiorilli_ap2.md", "w").write("\n".join(out) + "\n")
print("\n".join(out)[-5000:])
