# Sonda Megasoft (portais {cidade}.megasofttransparencia.com.br, comuns em GO e TO): rotas públicas da página de Dados Abertos
import requests, json
S = requests.Session(); S.headers.update({"User-Agent": "Mozilla/5.0", "Accept": "application/json"})
B = "https://abadiadegoias.megasofttransparencia.com.br/api/legislacao-e-publicacoes/dados-abertos"
out = ["# Sonda Megasoft — dados abertos\n"]
def t(m, u, **k):
    try:
        r = S.request(m, u, timeout=120, **k)
        out.append(f"## {m} {u} {k.get('params') or k.get('json') or ''} → {r.status_code} {r.headers.get('content-type','')} {len(r.content):,}\n```\n{r.text[:1500]}\n```")
        return r
    except Exception as e:
        out.append(f"## {m} {u} → ERRO {str(e)[:150]}")
t("GET", B + "/combo")
for p in [{"ano": 2025}, {"ano": 2025, "tipo": ""}, {"exercicio": 2025}]:
    t("GET", B, params=p)
t("POST", B, json={"ano": 2025})
t("POST", B + "/pesquisa", json={"ano": 2025})
t("GET", B + "/pesquisa", params={"ano": 2025})
open("relatorios/sondar_megasoft.md", "w").write("\n".join(out))
