"""Parte 1.8: contratos de prefeituras, estados e União publicados no PNCP (Portal Nacional de Contratações Públicas).
Baixa dia a dia, do mais recente para trás, até 01/01/2025. Guarda em que dia parou (relatorios/pncp_estado.json),
então cada rodada continua de onde a anterior parou. Os últimos 7 dias são baixados de novo toda vez (recebem correções).
Pessoa física (CPF) aparece só como "Pessoa física". Saída: site_dados/pncp/contratos_AAAAMM.csv.gz"""
import os, json, time, datetime, threading, requests
from concurrent.futures import ThreadPoolExecutor
import pandas as pd

UA = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)", "Accept": "application/json"}
B = "https://pncp.gov.br/api/consulta/v1/contratos"
INICIO = datetime.date(2023, 1, 1)  # janela do sistema: 2023 a 2026 (decisão de 13/12/2026)
LIMITE_MIN = float(os.environ.get("PNCP_MINUTOS", "70"))
os.makedirs("site_dados/pncp", exist_ok=True); os.makedirs("relatorios", exist_ok=True)
LOTE = os.environ.get("LOTE", "")  # ex.: 2023-01-01:2023-06-30 → robô paralelo só daquele período
EST = f"relatorios/pncp_estado_{LOTE.replace(':', '_')}.json" if LOTE else "relatorios/pncp_estado.json"
est = json.load(open(EST)) if os.path.exists(EST) else {"feitos": {}}
import glob as _g
ja = {}
for _f in _g.glob("relatorios/pncp_estado*.json"):
    ja.update(json.load(open(_f)).get("feitos", {}))
t0 = time.time()

def pagina(dia, p):
    for espera in (0, 5, 20, 60):
        time.sleep(espera)
        try:
            r = requests.get(B, params=dict(dataInicial=dia, dataFinal=dia, pagina=p, tamanhoPagina=500), headers=UA, timeout=120)
            if r.status_code == 204: return {"data": [], "totalPaginas": 0, "totalRegistros": 0}
            if r.ok: return r.json()
        except Exception:
            pass
    raise RuntimeError(f"PNCP não respondeu: {dia} página {p}")

def linha(x):
    o, u = x.get("orgaoEntidade") or {}, x.get("unidadeOrgao") or {}
    pf = x.get("tipoPessoa") == "PF"
    ep = x.get("emendaParlamentar")
    return {"controle": x.get("numeroControlePNCP"), "compra": x.get("numeroControlePncpCompra"), "assinatura": x.get("dataAssinatura"),
            "publicacao": (x.get("dataPublicacaoPncp") or "")[:10], "esfera": o.get("esferaId"), "poder": o.get("poderId"),
            "orgao_cnpj": o.get("cnpj"), "orgao": o.get("razaoSocial"), "unidade": u.get("nomeUnidade"), "ibge": u.get("codigoIbge"),
            "municipio": u.get("municipioNome"), "uf": u.get("ufSigla"),
            "fornecedor_id": "CPF oculto" if pf else x.get("niFornecedor"), "fornecedor": "Pessoa física" if pf else x.get("nomeRazaoSocialFornecedor"),
            "tipo": (x.get("tipoContrato") or {}).get("nome"), "categoria": (x.get("categoriaProcesso") or {}).get("nome"),
            "objeto": (x.get("objetoContrato") or "")[:300], "valor_global": x.get("valorGlobal"), "valor_inicial": x.get("valorInicial"),
            "vigencia_fim": x.get("dataVigenciaFim"), "retificacao": x.get("numeroRetificacao"),
            "emenda": json.dumps(ep, ensure_ascii=False) if ep else ""}

def baixar_dia(d):
    dia = d.strftime("%Y%m%d")
    pr = pagina(dia, 1)
    regs = [linha(x) for x in pr.get("data") or []]
    tot = pr.get("totalPaginas") or 0
    with ThreadPoolExecutor(4) as ex:
        for js in ex.map(lambda p: pagina(dia, p), range(2, tot + 1)):
            regs += [linha(x) for x in js.get("data") or []]
    return dia, regs, pr.get("totalRegistros") or 0

hoje = datetime.date.today()
dias = [hoje - datetime.timedelta(days=k) for k in range((hoje - INICIO).days + 1)]
recentes = set(dias[:7])
if LOTE:
    a, b = [datetime.date.fromisoformat(x) for x in LOTE.split(":")]
    fila = [a + datetime.timedelta(days=k) for k in range((b - a).days + 1)]
    fila = [d for d in fila if d.strftime("%Y%m%d") not in ja]
else:
    fila = [d for d in dias if d in recentes or d.strftime("%Y%m%d") not in ja]
por_mes, log, falhas = {}, [], []
for d in fila:
    if (time.time() - t0) / 60 > LIMITE_MIN: break
    try:
        dia, regs, tot = baixar_dia(d)
    except Exception as e:
        falhas.append(f"{d}: {e}"); continue
    por_mes.setdefault(dia[:6], []).append((dia, regs))
    est["feitos"][dia] = {"registros_api": tot, "baixados": len(regs)}
    log.append(f"{dia}: {len(regs):,} de {tot:,}")

for mes, lst in por_mes.items():
    f = f"site_dados/pncp/contratos_{mes}.csv.gz"
    novos = pd.DataFrame([r for _, regs in lst for r in regs])
    dias_novos = {dia for dia, _ in lst}
    if os.path.exists(f) and os.path.getsize(f) > 100:
        velho = pd.read_csv(f, sep=";", dtype=str)
        velho = velho[~velho.publicacao.str.replace("-", "").isin(dias_novos)]
        novos = pd.concat([velho, novos.astype(str)])
    novos.drop_duplicates("controle", keep="last").to_csv(f, index=False, sep=";", compression="gzip")
json.dump(est, open(EST, "w"), indent=0)
if LOTE:
    open(f"relatorios/pncp_{LOTE.replace(':', '_')}.md", "w").write(f"# PNCP lote {LOTE}\n\nDias baixados nesta rodada: {len(log)} · falhas: {len(falhas)}\n\n" + "\n".join(log) + "\n\n" + "\n".join(falhas) + "\n")
    raise SystemExit(0)
ja.update(est["feitos"])

# ---------- relatório ----------
feitos = ja
falta = [d for d in dias if d.strftime("%Y%m%d") not in feitos]
diverg = {k: v for k, v in feitos.items() if v["registros_api"] != v["baixados"]}
out = ["# Parte 1.8 — contratos publicados no PNCP\n",
       f"Dias baixados: {len(feitos):,} de {len(dias):,} (desde 01/01/2023) · faltam {len(falta):,} · nesta rodada: {len(log):,} dias · falhas: {len(falhas)}",
       f"Conferência — contratos que a API diz ter = contratos baixados: confere em {len(feitos) - len(diverg):,} dias; não confere em {len(diverg):,}\n"]
tot = []
for f in sorted(os.listdir("site_dados/pncp")):
    try: df = pd.read_csv("site_dados/pncp/" + f, sep=";", dtype=str, usecols=["esfera", "uf", "ibge", "valor_global", "emenda", "orgao_cnpj", "municipio", "orgao", "fornecedor", "objeto"])
    except Exception: continue
    df["v"] = pd.to_numeric(df.valor_global, errors="coerce")
    tot.append(df.assign(mes=f[10:16]))
if tot:
    t = pd.concat(tot)
    out.append(f"Contratos guardados: {len(t):,} · valor R$ {t.v.sum():,.2f} · com campo de emenda parlamentar preenchido: {(t.emenda.fillna('') != '').sum():,}")
    out.append("\nPor esfera (M = prefeituras e câmaras, E = estados, F = União, N = não informado):\n\n" + t.groupby("esfera").v.agg(["size", "sum"]).to_markdown(floatfmt=",.2f"))
    m = t[t.esfera == "M"]
    out.append(f"\nCidades com pelo menos um contrato no PNCP: {m.ibge.nunique():,} de 5.570 · órgãos municipais diferentes: {m.orgao_cnpj.nunique():,}")
    # valores fora da realidade (provável erro de digitação): prefeitura acima de R$ 1 bi, qualquer contrato acima de R$ 50 bi
    sus = ((t.esfera == "M") & (t.v > 1e9)) | (t.v > 5e10)
    t.loc[sus, "suspeito"] = True
    out.append(f"\nValores suspeitos de erro de digitação: {sus.sum():,} contratos somando R$ {t.v[sus].sum():,.2f}. Sem eles, o total fica R$ {t.v[~sus].sum():,.2f}.")
    cols = [c for c in ["mes", "uf", "municipio", "orgao", "fornecedor", "objeto", "v"] if c in t.columns]
    out.append("\nOs 15 maiores (para conferência):\n\n" + t.sort_values("v", ascending=False).head(15)[cols].assign(objeto=lambda x: x.objeto.astype(str).str[:60]).to_markdown(index=False, floatfmt=",.2f"))
    out.append("\nPor mês (sem os suspeitos):\n\n" + t[~sus].groupby("mes").v.agg(["size", "sum"]).to_markdown(floatfmt=",.2f"))
    out.append("\nPor mês:\n\n" + t.groupby("mes").v.agg(["size", "sum"]).to_markdown(floatfmt=",.2f"))
    pd.Series(sorted(m.ibge.dropna().unique())).to_csv("site_dados/pncp_cidades_que_publicam.csv", index=False, header=["ibge"])
out.append("\n## Esta rodada\n\n" + "\n".join(log[:40]) + ("\n…" if len(log) > 40 else ""))
if falhas: out.append("\n## Falhas\n\n" + "\n".join(falhas[:40]))
open("relatorios/pncp.md", "w").write("\n".join(out) + "\n")
print("\n".join(out)[:8000])
