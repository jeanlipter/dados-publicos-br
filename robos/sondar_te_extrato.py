# Sonda agregada (só contagens, nenhum nome ou documento): o módulo de gestão financeira do Transferegov registra pagamentos
# das contas específicas das emendas (inclusive emenda PIX) para fornecedores? Contagem por origem, programa, tipo de pessoa e ano.
# Aprovado pelo Jean em 26/12/2026.
import requests, collections
S = requests.Session(); S.headers["User-Agent"] = "Mozilla/5.0"
B = "https://api.transferegov.gestao.gov.br/fundoafundo"
out = ["# Transferegov — gestão financeira das contas (só contagens)\n"]
def amostra(rota, campos, n=5000, extra=None):
    p = {"select": ",".join(campos), "limit": n}; p.update(extra or {})
    r = S.get(f"{B}/{rota}", params=p, timeout=300, headers={"Prefer": "count=estimated"})
    return r.status_code, (r.json() if r.ok else []), r.headers.get("content-range")
s, L, cr = amostra("gestao_financeira_lancamentos", ["descricao_origem_solicitacao_gestao_financeira", "codigo_programa_agil_ente_solicitante_gestao_financeira"])
out.append(f"## lançamentos: status {s}, amostra {len(L)}, total {cr}")
out.append("Origens: " + str(collections.Counter(x.get("descricao_origem_solicitacao_gestao_financeira") for x in L).most_common(15)))
out.append("Programas: " + str(collections.Counter(x.get("codigo_programa_agil_ente_solicitante_gestao_financeira") for x in L).most_common(15)))
s, T, cr = amostra("gestao_financeira_subtransacoes", ["descricao_tipo_pessoa_beneficiario_subtransacao_gestao_financei", "data_pagamento_subtransacao_gestao_financeira"], extra={"order": "data_pagamento_subtransacao_gestao_financeira.desc"})
out.append(f"\n## subtransações (pagamentos): status {s}, amostra {len(T)}, total {cr}")
out.append("Tipo de pessoa: " + str(collections.Counter(x.get("descricao_tipo_pessoa_beneficiario_subtransacao_gestao_financei") for x in T).most_common()))
out.append("Ano: " + str(collections.Counter(str(x.get("data_pagamento_subtransacao_gestao_financeira"))[:4] for x in T).most_common()))
s, P, cr = amostra("programa_gestao_agil", ["nome_programa_agil", "sigla_orgao_programa_agil"], 1000)
out.append(f"\n## programas de gestão ágil ({len(P)})\n" + "\n".join(f"- {x.get('sigla_orgao_programa_agil')}: {x.get('nome_programa_agil')}" for x in P[:80]))
open("relatorios/sondar_te_extrato.md", "w").write("\n".join(out))
