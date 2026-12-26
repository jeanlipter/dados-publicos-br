# Sonda: só a LISTA de rotas e os NOMES de campos das APIs de Transferências Especiais e Fundo a Fundo (nenhum dado é baixado)
import requests
S = requests.Session(); S.headers["User-Agent"] = "Mozilla/5.0"
out = ["# Transferegov — rotas e campos (sem dados)\n"]
for mod in ["transferenciasespeciais", "fundoafundo"]:
    try:
        d = S.get(f"https://api.transferegov.gestao.gov.br/{mod}/", timeout=120).json()
        defs = d.get("definitions", {}) or d.get("components", {}).get("schemas", {})
        out.append(f"## {mod}")
        for r in d.get("paths", {}):
            nome = r.strip("/")
            campos = list((defs.get(nome, {}) or {}).get("properties", {}).keys())
            out.append(f"- {r}: {', '.join(campos)}")
    except Exception as e:
        out.append(f"## {mod} ERRO {str(e)[:200]}")
open("relatorios/sondar_te_extrato.md", "w").write("\n".join(out))
