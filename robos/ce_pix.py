# Ceará — emenda PIX (fonte STN 706) e transferência especial estadual (710) pagas pelas prefeituras a empresas.
# Fonte: API aberta do TCE-CE (SIM). Retomável: guarda cada município/ano em ~/ce_cache. Para sozinho após ~5h10.
import requests, json, os, time, gzip, collections
from concurrent.futures import ThreadPoolExecutor, as_completed
import pandas as pd
B = "https://api-dados-abertos.tce.ce.gov.br/sim"
C = os.path.expanduser("~/ce_cache"); os.makedirs(C, exist_ok=True)
T0 = time.time(); LIM = 5 * 3600 + 600
S = requests.Session()
def pagina(path, **p):
    p.update({"$format": "json", "$count": 1000}); i = 0
    while True:
        p["$start_index"] = i
        for t in range(5):
            try:
                r = S.get(f"{B}/{path}", params=p, timeout=300)
                if r.status_code == 200: el = r.json().get("elements", []); break
                if r.status_code == 400: return
            except Exception:
                pass
            time.sleep(5 * (t + 1))
        else:
            raise RuntimeError(f"falhou {path} {p}")
        yield from el
        if len(el) < 1000: return
        i += len(el)
FONTES = ("706", "710")
def emp(mun, ano, mes):
    f = f"{C}/e2_{mun}_{ano}_{mes:02d}.json.gz"
    if os.path.exists(f): return
    if time.time() - T0 > LIM: return "tempo"
    rows = []
    for e in pagina("notas_empenhos", codigo_municipio=mun, exercicio_orcamento=f"{ano}00", data_referencia_doc=f"{ano}{mes:02d}"):
        cf = (e.get("codigo_fonte") or "").strip()
        if cf[:3] in FONTES:
            rows.append({k: e.get(k) for k in ["codigo_orgao", "codigo_unidade_orcamentaria", "data_emissao_empenho", "numero_empenho",
                "codigo_fonte", "valor_empenhado", "numero_documento_negociante", "codigo_tipo_negociante", "nome_negociante",
                "descricao_historico_empenho", "codigo_elemento_despesa", "tipo_processo_licitatorio", "estado_empenho"]})
    json.dump(rows, gzip.open(f, "wt"))
def pag(mun, ano, mes):
    f = f"{C}/p2_{mun}_{ano}_{mes:02d}.json.gz"
    if os.path.exists(f): return
    if time.time() - T0 > LIM: return "tempo"
    rows = [{k: e.get(k) for k in ["codigo_orgao", "codigo_unidade_orcamentaria", "data_emissao_empenho", "numero_empenho",
             "numero_nota_pagamento", "data_nota_pagamento", "valor_nota_pagamento", "estado_de_estornado"]}
            for e in pagina("notas_pagamentos", codigo_municipio=mun, exercicio_orcamento=f"{ano}00", data_referencia_doc=f"{ano}{mes:02d}")]
    json.dump(rows, gzip.open(f, "wt"))
muns = [m for m in pagina("municipios") if m["codigo_municipio"] != "001"]
nome = {m["codigo_municipio"]: m["nome_municipio"] for m in muns}
ANOS = [2023, 2024, 2025, 2026]
# sem data_referencia_doc a API devolve os registros sem valor e sem fonte: consulta mês a mês
MESES = [(a, ms) for a in ANOS[::-1] for ms in range(12, 0, -1) if (a, ms) <= (2026, 12)]
tarefas = [(fn, m, a, ms) for fn in (emp, pag) for a, ms in MESES for m in nome]
erros = []
with ThreadPoolExecutor(6) as ex:
    fut = {ex.submit(fn, m, a, ms): (fn.__name__, m, a, ms) for fn, m, a, ms in tarefas}
    for x in as_completed(fut):
        try: x.result()
        except Exception as e: erros.append(f"{fut[x]}: {str(e)[:150]}")
feitos_e = [(m, a, ms) for m in nome for a, ms in MESES if os.path.exists(f"{C}/e2_{m}_{a}_{ms:02d}.json.gz")]
feitos_p = [(m, a, ms) for m in nome for a, ms in MESES if os.path.exists(f"{C}/p2_{m}_{a}_{ms:02d}.json.gz")]
# junta
E = []
for m, a, ms in feitos_e:
    for r in json.load(gzip.open(f"{C}/e2_{m}_{a}_{ms:02d}.json.gz", "rt")): r["mun"] = m; r["ano_emp"] = a; E.append(r)
E = pd.DataFrame(E)
rel = [f"# Ceará — emenda PIX paga pelas prefeituras (TCE-CE SIM)\n",
       f"Municípios: {len(nome)} · empenhos baixados {len(feitos_e)}/{len(nome)*len(MESES)} · pagamentos {len(feitos_p)}/{len(nome)*len(MESES)} · erros {len(erros)}\n"]
if len(E):
    E["chave"] = E.mun + "|" + E.codigo_orgao.str.strip() + "|" + E.codigo_unidade_orcamentaria.str.strip() + "|" + E.data_emissao_empenho.str[:10] + "|" + E.numero_empenho.str.strip()
    E = E.drop_duplicates("chave"); E["fonte3"] = E.codigo_fonte.str.strip().str[:3]
    ks = set(E.chave); P = []; est = collections.Counter()
    for m, a, ms in feitos_p:
        for r in json.load(gzip.open(f"{C}/p2_{m}_{a}_{ms:02d}.json.gz", "rt")):
            k = m + "|" + (r["codigo_orgao"] or "").strip() + "|" + (r["codigo_unidade_orcamentaria"] or "").strip() + "|" + (r["data_emissao_empenho"] or "")[:10] + "|" + (r["numero_empenho"] or "").strip()
            if k in ks:
                est[r.get("estado_de_estornado")] += 1
                P.append({"chave": k, "ano": int((r.get("data_nota_pagamento") or str(a))[:4]), "v": float(r.get("valor_nota_pagamento") or 0), "est": r.get("estado_de_estornado")})
    P = pd.DataFrame(P)
    rel.append(f"Empenhos com fonte 706/710: {len(E):,} · R$ {E.valor_empenhado.astype(float).sum():,.2f} empenhado")
    rel.append(f"Estado de estorno nos pagamentos: {dict(est)}")
    if len(P):
        P = P.drop_duplicates()
        P = P[~P.est.fillna("N").astype(str).str.upper().isin(["S", "E", "1", "SIM"])]
        J = P.merge(E, on="chave")
        J["doc"] = J.numero_documento_negociante.fillna("").str.strip()
        pj = J[J.doc.str.fullmatch(r"\d{14}")]
        for f3, g in J.groupby("fonte3"):
            rel.append(f"\n## Fonte {f3} ({'emenda federal PIX' if f3=='706' else 'transferência especial estadual'})")
            rel.append(f"Pago: R$ {g.v.sum():,.2f} · a empresas R$ {pj[pj.fonte3==f3].v.sum():,.2f} · municípios {g.mun.nunique()}")
            rel.append("Por ano: " + ", ".join(f"{k}: R$ {v/1e6:,.1f} mi" for k, v in g.groupby('ano').v.sum().items()))
        out = pj.assign(mun_nome=pj.mun.map(nome), empresa=pj.nome_negociante.str.strip()).groupby(
            ["ano", "fonte3", "mun_nome", "doc", "empresa"]).v.sum().reset_index()
        out.to_csv("site_dados/ce_emendas_pares.csv.gz", sep=";", index=False, compression="gzip")
        f = out[out.fonte3 == "706"]
        pd.DataFrame({"ano": f.ano, "mun": f.mun_nome, "cnpj": f.doc, "empresa": f.empresa, "pago": f.v}).to_csv(
            "site_dados/ce_pix_pares.csv.gz", sep=";", index=False, compression="gzip")
        open("site_dados/ce_pix_pares.tce", "w").write("pares do CE vêm do TCE-CE (robos/ce_pix.py)\n")
        rel.append("\n## Empresas que mais receberam (706)\n" + f.groupby("empresa").v.sum().sort_values(ascending=False).head(15).map(lambda x: f"R$ {x:,.0f}").to_string())
        rel.append("\n## Municípios que mais pagaram (706)\n" + f.groupby("mun_nome").v.sum().sort_values(ascending=False).head(15).map(lambda x: f"R$ {x:,.0f}").to_string())
rel.append("\n## Erros\n" + "\n".join(erros[:30]))
open("relatorios/ce_pix.md", "w").write("\n".join(rel))
