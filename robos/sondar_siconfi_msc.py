# Sonda Siconfi (Tesouro): a Matriz de Saldos Contábeis (MSC) das prefeituras traz a fonte 1.706 (emenda PIX) com valores de despesa?
# Só totais públicos de contabilidade (sem nome de pessoa).
import requests, collections
B = "https://apidatalake.tesouro.gov.br/ords/siconfi/tt"
out = ["# Siconfi MSC — teste da fonte da emenda PIX\n"]
for ente, nome in [("1702109", "Araguaína-TO"), ("5208707", "Goiânia-GO"), ("4204202", "Chapecó-SC")]:
    for classe in (6, 5):
        p = {"id_ente": ente, "an_referencia": 2025, "me_referencia": 12, "co_tipo_matriz": "MSCC", "classe_conta": classe, "id_tv": "ending_balance"}
        try:
            r = requests.get(f"{B}/msc_orcamentaria", params=p, timeout=300); j = r.json()
            it = j.get("items", [])
            out.append(f"## {nome} classe {classe} → {r.status_code} · {len(it)} linhas · hasMore={j.get('hasMore')} · campos: {', '.join(it[0].keys()) if it else '-'}")
            fr = collections.defaultdict(float)
            for x in it:
                f = str(x.get("fonte_recursos") or "")
                if f[-3:] in ("706",) or f.startswith("1706") or f.startswith("706"):
                    fr[(x.get("conta_contabil"), f, x.get("natureza_despesa"))] += float(x.get("valor") or 0)
            out.append("Linhas com fonte 706: " + str(len(fr)))
            for k, v in sorted(fr.items(), key=lambda kv: -kv[1])[:12]: out.append(f"- {k}: R$ {v:,.2f}")
            fontes = collections.Counter(str(x.get("fonte_recursos")) for x in it)
            out.append("Fontes mais comuns: " + ", ".join(f"{k} ({v})" for k, v in fontes.most_common(12)))
        except Exception as e:
            out.append(f"## {nome} classe {classe} → ERRO {str(e)[:200]}")
open("relatorios/sondar_siconfi_msc.md", "w").write("\n".join(out))
