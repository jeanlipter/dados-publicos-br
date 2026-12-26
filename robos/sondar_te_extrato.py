# Sonda agregada (sem dados pessoais): o que existe em gestao_financeira do Fundo a Fundo do Transferegov — contagens por origem, ano e tipo de pessoa
import requests, collections
S = requests.Session(); S.headers["User-Agent"] = "Mozilla/5.0"
B = "https://api.transferegov.gestao.gov.br/fundoafundo"
out = ["# Fundo a Fundo — gestão financeira (só contagens)\n"]
def amostra(rota, campos, n=5000):
    r = S.get(f"{B}/{rota}", params={"select": ",".join(campos), "limit": n}, timeout=300)
    return r.status_code, (r.json() if r.ok else [])
s, L = amostra("gestao_financeira_lancamentos", ["descricao_origem_solicitacao_gestao_financeira", "codigo_programa_agil_ente_solicitante_gestao_financeira"])
out.append(f"## lançamentos (amostra {len(L)}, status {s})")
out.append("Origens: " + str(collections.Counter(x.get("descricao_origem_solicitacao_gestao_financeira") for x in L).most_common(15)))
out.append("Programas: " + str(collections.Counter(x.get("codigo_programa_agil_ente_solicitante_gestao_financeira") for x in L).most_common(15)))
s, T = amostra("gestao_financeira_subtransacoes", ["descricao_tipo_pessoa_beneficiario_subtransacao_gestao_financei", "data_pagamento_subtransacao_gestao_financeira", "descricao_situacao_pagamento_subtransacao_gestao_financeira"])
out.append(f"\n## subtransações (amostra {len(T)}, status {s})")
out.append("Tipo de pessoa: " + str(collections.Counter(x.get("descricao_tipo_pessoa_beneficiario_subtransacao_gestao_financei") for x in T).most_common()))
out.append("Ano do pagamento: " + str(collections.Counter(str(x.get("data_pagamento_subtransacao_gestao_financeira"))[:4] for x in T).most_common()))
out.append("Situação: " + str(collections.Counter(x.get("descricao_situacao_pagamento_subtransacao_gestao_financeira") for x in T).most_common(8)))
s, P = amostra("programa_gestao_agil", ["nome_programa_agil", "sigla_orgao_programa_agil"], 500)
out.append(f"\n## programas gestão ágil ({len(P)})\n" + "\n".join(f"- {x.get('sigla_orgao_programa_agil')}: {x.get('nome_programa_agil')}" for x in P[:60]))
open("relatorios/sondar_te_extrato.md", "w").write("\n".join(out))
