# Sonda 4 TCE-CE SIM: empenhos completos de um município pequeno; tabela de fontes
import requests, collections, json
B = "https://api-dados-abertos.tce.ce.gov.br/sim"
out = ["# TCE-CE SIM — sonda 4 (fontes nos empenhos)\n"]
def pega(path, **p):
    p.update({"$format": "json"}); p.setdefault("$count", 1000)
    r = requests.get(f"{B}/{path}", params=p, timeout=300); return r.status_code, r.json() if r.ok else r.text[:500]
for ref in ["202503", "202506"]:
    s, d = pega("notas_empenhos", codigo_municipio="002", exercicio_orcamento="202500", data_referencia_doc=ref)
    out.append(f"## Abaiara notas_empenhos ref {ref} → {s}")
    if s != 200: out.append(str(d)); continue
    el = d["elements"]; out.append(f"{len(el)} empenhos; exemplo:\n```\n{json.dumps(el[0], ensure_ascii=False)[:1500]}\n```")
    c = collections.Counter(); v = collections.Counter()
    for e in el:
        k = (e.get("tipo_fonte"), e.get("codigo_fonte"), e.get("cd_complem_fonte"), e.get("cd_transferencia_tf"))
        c[k] += 1; v[k] += float(e.get("valor_empenhado") or 0)
    for k, n in c.most_common(40): out.append(f"- {k}: {n} empenhos, R$ {v[k]:,.0f}")
    hist = [e.get("descricao_historico_empenho","")[:150] for e in el if "EMENDA" in str(e.get("descricao_historico_empenho","")).upper()]
    out.append("Históricos com EMENDA:\n" + "\n".join("- " + h for h in hist[:15]))
open("relatorios/sondar_ce_sim4.md", "w").write("\n".join(out))
