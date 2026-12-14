# CE — amostra 3 (timeouts curtos)


/municipios {'nome_municipio': 'FORTALEZA'} → 200 165 em 122s
```
{"name":"dv_municipios","elements":[{"codigo_municipio":"057","nome_municipio":"FORTALEZA","codigo_municipio_ibge":"2304400","codigo_municipio_geonames":"3399415"}]}
```

/notas_empenhos {'codigo_municipio': '002', 'exercicio_orcamento': 2024, 'data_referencia_doc': 202403, '$count': 3} → 200 42 em 122s
```
{"name":"dv_notas_empenhos","elements":[]}
```

/notas_empenhos {'codigo_municipio': '002', 'exercicio_orcamento': 202400, 'data_referencia_doc': 202403, '$count': 3} → 200 5,066 em 2s
```
{"name":"dv_notas_empenhos","elements":[{"codigo_municipio":"002","exercicio_orcamento":202400,"codigo_orgao":"01","codigo_unidade_orcamentaria":"01  ","data_emissao_empenho":"2024-03-01T00:00:00","numero_empenho":"03010001","data_referencia_doc":202403,"codigo_funcao":"01","codigo_subfuncao":"031","codigo_programa":"0049","codigo_projeto_atividade":"2","numero_projeto_atividade":"001","numero_subprojeto_atividade":"0000","codigo_elemento_despesa":"33903900","tipo_fonte":"1","codigo_fonte":"500000000","modalidade_nota_empenho":"O","descricao_historico_empenho":"VALOR QUE SE EMPENHA PARA FAZER FACE A DESPESAS COM SERVIÃ‡OS TECNICOS ESPECIALIZADOS NA ANALISE DAS PECAS CONSTANTES DAS CONTAS DE GOVERNO RELATIVO AO EXERCÃ�CIO 2023 DO MUNICÃ�PIO DE ABAIARA PARA ENVIO AO TRIBUNAL DE CONTAS DO ESTADO DO CEARÃ�","valor_anterior_saldo_dotacao":2226196.8300,"valor_empenhado":7000.0000,"valor_atual_saldo_dotacao":2219196.8300,"tipo_processo_licitatorio":"F","numero_documento_negociante":"24687638000100","estado_empenho":"OR","numero_nota_anulacao":"","data_emissao_empenho_susbtituto":null,"numero_empenho_substituto":"","codigo_tipo_negociante":"1","nome_negociante":"HUGO NAPOLEAO MACEDO CAROLINO - EPP","endereco_negociante":"********","fone_negociante":"********","cep_negociante":"********","municipio_negociante":"ABAIARA","codigo_uf":"CE","cpf_ordenador":"7HMhw/rcYxv8BpEAaWWZwg==","cd_transferencia_tf":"               ","cd_complem_fonte":"0000","cd_subelem_desp":"99","cpf_gestor":null,
```

/notas_empenhos {'codigo_municipio': '002', 'exercicio_orcamento': 2024, 'data_referencia_doc': 20240331, '$count': 3} → 200 42 em 1s
```
{"name":"dv_notas_empenhos","elements":[]}
```

/notas_pagamentos {'codigo_municipio': '002', 'exercicio_orcamento': 2024, 'data_referencia_doc': 202403, '$count': 3} → 200 44 em 2s
```
{"name":"dv_notas_pagamentos","elements":[]}
```

/pagamentos_liquidacoes {'codigo_municipio': '002', 'exercicio_orcamento': 2024, 'data_referencia_doc': 202403, '$count': 3} → 200 50 em 122s
```
{"name":"dv_pagamentos_liquidacoes","elements":[]}
```
