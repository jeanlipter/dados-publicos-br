# Sonda: só os NOMES dos campos e os tipos de operação do extrato público da emenda PIX (Transferegov), sem nenhum valor de favorecido
import requests, collections
B = "https://especiais.transferegov.sistema.gov.br/maisbrasil-transferencia-especial-backend/api/public"
S = requests.Session(); S.headers.update({"User-Agent": "Mozilla/5.0", "Accept": "application/json"})
out = ["# Extrato público da emenda PIX — campos\n"]
c = S.get(f"{B}/extrato-bancario/contas", params={"planoAcaoId": 38527}, timeout=120)
cj = c.json(); out.append(f"contas → {c.status_code}; tipo {type(cj).__name__}; chaves: {list(cj[0].keys()) if isinstance(cj, list) and cj else (list(cj.keys()) if isinstance(cj, dict) else '')}")
conta = (cj[0] if isinstance(cj, list) else cj.get("content", [{}])[0]) if cj else {}
did = conta.get("id") or conta.get("dadoBancarioId")
e = S.get(f"{B}/extrato-bancario", params={"planoAcaoId": 38527, "page": 0, "size": 100, "dadoBancarioId": did}, timeout=120)
ej = e.json()
out.append(f"extrato → {e.status_code}; chaves do topo: {list(ej.keys()) if isinstance(ej, dict) else type(ej).__name__}")
itens = ej.get("content", ej) if isinstance(ej, dict) else ej
if itens:
    out.append("chaves de cada lançamento: " + ", ".join(itens[0].keys()))
    for k in itens[0]:
        if any(w in k.lower() for w in ["tipo", "operacao", "fonte", "natureza", "sinal", "debito", "credito"]):
            out.append(f"- {k}: " + str(collections.Counter(str(x.get(k))[:40] for x in itens).most_common(8)))
    fav = [k for k in itens[0] if "favorec" in k.lower() or "deposit" in k.lower() or "documento" in k.lower() or "cpf" in k.lower() or "cnpj" in k.lower()]
    out.append("campos de favorecido (só o formato, sem valores): " + ", ".join(f"{k} → " + str(collections.Counter(''.join('9' if ch.isdigit() else ch for ch in str(x.get(k))) for x in itens).most_common(4)) for k in fav))
for k in ["totalElements", "totalPages", "size"]:
    if isinstance(ej, dict) and k in ej: out.append(f"{k}: {ej[k]}")
# quantos planos de ação existem (API pública de dados)
r = S.get("https://api.transferegov.gestao.gov.br/transferenciasespeciais/plano_acao_especial", params={"select": "id_plano_acao", "limit": 1}, headers={"Prefer": "count=exact"}, timeout=120)
out.append(f"\nplanos de ação na API de dados: {r.headers.get('content-range')}")
open("relatorios/sondar_extrato_campos.md", "w").write("\n".join(out))
