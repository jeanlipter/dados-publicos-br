# Sonda: quanto demora cada tipo de consulta ao PNCP, a partir do servidor no Brasil.
import time, requests
H = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)", "Accept": "application/json"}
C = "https://pncp.gov.br/api/consulta/v1/contratacoes/publicacao"
out = []
def t(nome, u, **p):
    a = time.time()
    try:
        r = requests.get(u, params=p or None, headers=H, timeout=120)
        j = r.json() if r.ok and r.content else None
        out.append("%s st=%d %.1fs %s" % (nome, r.status_code, time.time() - a, {k: j.get(k) for k in ("totalRegistros", "totalPaginas")} if isinstance(j, dict) else (len(j) if j else "")))
        return j
    except Exception as e:
        out.append("%s erro %s %.1fs" % (nome, type(e).__name__, time.time() - a))
j = t("lista cidade+ano", C, dataInicial="20240101", dataFinal="20241231", codigoModalidadeContratacao=6, codigoMunicipioIbge=2211209, pagina=1, tamanhoPagina=50)
t("lista estado+mes", C, dataInicial="20240601", dataFinal="20240630", codigoModalidadeContratacao=6, uf="PI", pagina=1, tamanhoPagina=50)
t("lista brasil+1dia", C, dataInicial="20240603", dataFinal="20240603", codigoModalidadeContratacao=6, pagina=1, tamanhoPagina=50)
for x in ((j or {}).get("data") or [])[:3]:
    b = "https://pncp.gov.br/api/pncp/v1/orgaos/%s/compras/%s/%s/itens" % (x["orgaoEntidade"]["cnpj"], x["anoCompra"], x["sequencialCompra"])
    its = t("itens", b, pagina=1, tamanhoPagina=100)
    for it in [i for i in (its or []) if i.get("temResultado")][:3]:
        t("resultado", "%s/%s/resultados" % (b, it["numeroItem"]))
open("relatorios/sondar_pncp_tempo.md", "w").write("\n".join(out)); print("\n".join(out))
