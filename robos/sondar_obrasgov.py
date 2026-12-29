# Sonda (só estrutura): API pública do Obrasgov.br (Cadastro Integrado de Projetos de Investimento) — traz executor/contratada com CNPJ por município?
import requests, json
H = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia publica)", "Accept": "application/json"}
for u in ("https://api.obrasgov.gestao.gov.br/obrasgov/api/projeto-investimento?pagina=0&tamanhoDaPagina=2&uf=MA",
          "https://api.obrasgov.gestao.gov.br/obrasgov/api/v3/api-docs", "https://api.obrasgov.gestao.gov.br/obrasgov/api/execucao-fisica?pagina=0&tamanhoDaPagina=2",
          "https://api.obrasgov.gestao.gov.br/obrasgov/api/contrato?pagina=0&tamanhoDaPagina=2"):
    try:
        r = requests.get(u, headers=H, timeout=60); t = r.text
        info = t[:150]
        if t.strip().startswith("{") or t.strip().startswith("["):
            j = r.json()
            if isinstance(j, dict) and "paths" in j: info = "PATHS " + str(list(j["paths"]))[:1500]
            else:
                c = j.get("content", j) if isinstance(j, dict) else j
                x = c[0] if isinstance(c, list) and c else c
                info = "chaves " + str(list(x.keys()) if isinstance(x, dict) else type(x))[:1500]
        print(u, r.status_code, info)
    except Exception as e:
        print(u, "erro", type(e).__name__)
