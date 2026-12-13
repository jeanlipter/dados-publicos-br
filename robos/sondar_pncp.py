"""Testa a API de consultas do PNCP: formato, totais por dia e campos (inclusive de emenda parlamentar)."""
import json, requests
UA = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)", "Accept": "application/json"}
B = "https://pncp.gov.br/api/consulta/v1/"
out = ["# Sonda PNCP\n"]
def get(p, **q):
    try:
        r = requests.get(B + p, params=q, headers=UA, timeout=120)
    except Exception as e:
        return "erro", f"{type(e).__name__}: {e}"
    try:
        return r.status_code, r.json()
    except Exception:
        return r.status_code, f"{r.headers.get('content-type')} :: {r.text[:800]}"
for p, q in [("contratos", dict(dataInicial="20261201", dataFinal="20261201", pagina=1, tamanhoPagina=500)),
             ("contratacoes/publicacao", dict(dataInicial="20261201", dataFinal="20261201", codigoModalidadeContratacao=6, pagina=1, tamanhoPagina=50)),
             ("contratacoes/publicacao", dict(dataInicial="20261201", dataFinal="20261201", codigoModalidadeContratacao=8, pagina=1, tamanhoPagina=50)),
             ("contratos", dict(dataInicial="20261201", dataFinal="20261201", pagina=1, tamanhoPagina=50, cnpjOrgao="45115912000147"))]:
    st, js = get(p, **q)
    out.append(f"\n## {p} {q}\nstatus {st}")
    if isinstance(js, dict):
        out.append("chaves: " + ", ".join(js.keys()) + f" · totalRegistros={js.get('totalRegistros')} · totalPaginas={js.get('totalPaginas')}")
        d = js.get("data") or []
        if d:
            out.append("```json\n" + json.dumps(d[0], ensure_ascii=False, indent=1)[:3500] + "\n```")
            esf = {}
            for x in d:
                o = x.get("orgaoEntidade") or {}
                esf[o.get("esferaId")] = esf.get(o.get("esferaId"), 0) + 1
            out.append(f"esferas na página: {esf}")
    else:
        out.append(str(js))
open("relatorios/pncp_sonda.md", "w").write("\n".join(out) + "\n")
print("\n".join(out)[:6000])
