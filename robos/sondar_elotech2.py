# Sonda (só estrutura): formato de chamada aceito por /api/liquidacoes/pagas (status, chaves, mensagem de erro; sem conteúdo)
import requests, urllib3, json
urllib3.disable_warnings()
H = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia publica)", "Accept": "application/json"}
b = "https://guaratuba.oxy.elotech.com.br/portaltransparencia-api"
S = requests.get(b + "/v3/api-docs", headers=H, timeout=60, verify=False).json()
for k in ("/api/liquidacoes/pagas", "/empenhos/lista"):
    print(k, json.dumps(S["paths"][k])[:900])
tests = [("/api/liquidacoes/pagas", {"entidade": 1, "exercicio": 2025, "page": 0, "size": 5}),
         ("/api/liquidacoes/pagas", {"params.entidade": 1, "params.exercicio": 2025}),
         ("/api/liquidacoes/pagas", {"params": json.dumps({"entidade": 1, "exercicio": 2025})}),
         ("/api/liquidacoes/pagas", {"entidade": 1, "exercicio": 2025, "dataInicial": "2025-01-01", "dataFinal": "2025-12-31"}),
         ("/empenhos/lista", {"entidade": 1, "exercicio": 2025, "page": 0, "size": 5}),
         ("/api/entidades", {}), ("/entidades", {}), ("/api/entidade", {})]
for p, q in tests:
    try:
        r = requests.get(b + p, params=q, headers=H, timeout=60, verify=False)
        t = r.text.strip()
        info = ""
        if t.startswith("{"):
            j = r.json(); info = "keys=%s total=%s msg=%s" % (list(j)[:12], j.get("totalElements"), str(j.get("message") or j.get("error"))[:150])
        elif t.startswith("["):
            j = r.json(); info = "lista len=%d chaves=%s" % (len(j), list(j[0])[:15] if j and isinstance(j[0], dict) else "")
        else:
            info = "ini=" + t[:80].replace("\n", " ")
        print(p, q, r.status_code, info)
    except Exception as e:
        print(p, q, "erro", type(e).__name__)
