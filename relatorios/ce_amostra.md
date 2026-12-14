# CE — amostra da API do TCE-CE

servers: [{'url': 'https://api-dados-abertos.tce.ce.gov.br/sim'}]

## /municipios
params: [["codigo_municipio", false, "string", "Código do Município"], ["nome_municipio", false, "string", "Nome do Município"], ["codigo_municipio_ibge", false, "string", "Código do Município do IBGE"], ["codigo_municipio_geonames", false, "string", "Código do Município do GeoNames"], ["$format", false, "string", "Formato da resposta. Padrão é JSON."], ["$count", false, "integer", "Número de registros por página. Padrão e máximo: 1000."], ["$start_index", false, "integer", "Registro a partir do qual começar a busca. Use 0 para o primeiro, 1000 para começar do 1001º, 2000 para começar do 2001º"]]

## /notas_empenhos
params: [["codigo_municipio", true, "string", "Código do Município"], ["exercicio_orcamento", true, "integer", "Exercício do Orçamento"], ["codigo_orgao", false, "string", "Código do Órgão"], ["codigo_unidade_orcamentaria", false, "string", "Código da Unidade Orçamentária"], ["data_referencia_doc", true, "integer", "Data de Referência da Documentação"], ["$format", false, "string", "Formato da resposta. Padrão é JSON."], ["$count", false, "integer", "Número de registros por página. Padrão e máximo: 1000."], ["$start_index", false, "integer", "Registro a partir do qual começar a busca. Use 0 para o primeiro, 1000 para começar do 1001º, 2000 para começar do 2001º"]]

## /notas_pagamentos
params: [["codigo_municipio", true, "string", "Código do Município"], ["exercicio_orcamento", true, "integer", "Exercício do Orçamento"], ["codigo_orgao", false, "string", "Código do Órgão"], ["codigo_unidade_orcamentaria", false, "string", "Código da Unidade Orçamentária"], ["data_referencia_doc", true, "integer", "Data de Referência da Documentação"], ["$format", false, "string", "Formato da resposta. Padrão é JSON."], ["$count", false, "integer", "Número de registros por página. Padrão e máximo: 1000."], ["$start_index", false, "integer", "Registro a partir do qual começar a busca. Use 0 para o primeiro, 1000 para começar do 1001º, 2000 para começar do 2001º"]]

## /liquidacoes
params: [["codigo_municipio", true, "string", "Código do Município"], ["exercicio_orcamento", true, "integer", "Exercício do Orçamento"], ["codigo_orgao", false, "string", "Código do Órgão"], ["codigo_unidade_orcamentaria", false, "string", "Código da Unidade Orçamentária"], ["data_referencia_doc", true, "integer", "Data de Referência da Documentação"], ["$format", false, "string", "Formato da resposta. Padrão é JSON."], ["$count", false, "integer", "Número de registros por página. Padrão e máximo: 1000."], ["$start_index", false, "integer", "Registro a partir do qual começar a busca. Use 0 para o primeiro, 1000 para começar do 1001º, 2000 para começar do 2001º"]]

municipios → 200 {"name":"dv_municipios","elements":[{"codigo_municipio":"001","nome_municipio":"T.C.M.","codigo_municipio_ibge":null,"codigo_municipio_geonames":null},{"codigo_municipio":"002","nome_municipio":"ABAIARA","codigo_municipio_ibge":"2300101","codigo_municipio_geonames":"6320034"},{"codigo_municipio":"003","nome_municipio":"ACARAPE","codigo_municipio_ibge":"2300150","codigo_municipio_geonames":"6320035"},{"codigo_municipio":"004","nome_municipio":"ACARAU","codigo_municipio_ibge":"2300200","codigo_municipio_geonames":"6320036"},{"codigo_municipio":"005","nome_municipio":"ACOPIARA","codigo_municipio_
n municipios: 185

/notas_empenhos {'exercicio_orcamento': '2024', 'data_referencia_doc': '202403'} → 200 42
```
{"name":"dv_notas_empenhos","elements":[]}
```

/notas_empenhos {'exercicio_orcamento': '202400', 'data_referencia_doc': '202403'} → 200 8,516
```
{"name":"dv_notas_empenhos","elements":[{"codigo_municipio":"057","exercicio_orcamento":202400,"codigo_orgao":"01","codigo_unidade_orcamentaria":"101 ","data_emissao_empenho":"2024-03-01T00:00:00","numero_empenho":"99000175","data_referencia_doc":202403,"codigo_funcao":"01","codigo_subfuncao":"031","codigo_programa":"0002","codigo_projeto_atividade":"2","numero_projeto_atividade":"783","numero_subprojeto_atividade":"0002","codigo_elemento_despesa":"33903900","tipo_fonte":"1","codigo_fonte":"500000000","modalidade_nota_empenho":"O","descricao_historico_empenho":"CONSTITUI O OBJETO DESTE EDITAL O CREDENCIAMENTO DE EMPRESAS ESPECIALIZADAS NA PRESTACAO DE SERVICOS GRAFICOS  PARA CAMARA MUNICIPAL DE FORTALEZA  BEM COMO DAS DEMANDAS DOS SENHORES PARLAMENTARES DESTA CASA LEGISLATIVA   DE INTERESSE DA CAMARA MUNICIPAL DE FORTALEZA","valor_anterior_saldo_dotacao":8340739.1400,"valor_empenhado":5875.0500,"valor_atual_saldo_dotacao":8334864.0900,"tipo_processo_licitatorio":"I","numero_documento_negociante":"19386760000107","estado_empenho":"OR","numero_nota_anulacao":"","data_emissao_empenho_susbtituto":null,"numero_empenho_substituto":"","codigo_tipo_negociante":"1","nome_negociante":"SOLUCAO GRAFICA DIGITAL E OFF SET LTDA","endereco_negociante":"********","fone_negociante":"********","cep_negociante":"********","municipio_negociante":"FORTALEZA","codigo_uf":"CE","cpf_ordenador":"uJZlOAvMLVSi6EJmv0fLXg==","cd_transferencia_tf":"               ","cd_complem_fonte":"0000","cd_subelem_desp":"30","cpf_gestor":"1B2M2Y8AsgTpgAmY7PhCfg==","data_contrato":null,"numero_contrato":"0","data_realizacao_autuacao_licitacao":"2023-06-30T00:00:00","numero_licitacao":"20239939002053"},{"codigo_municipio":"057","exercicio_orcamento":202400,"codigo_orgao":"01","codigo_unidade_orcamentaria":"101 ","
```

/notas_empenhos {'exercicio_orcamento': '2024', 'data_referencia_doc': '20240301'} → 200 42
```
{"name":"dv_notas_empenhos","elements":[]}
```

/notas_empenhos {'exercicio_orcamento': '2024', 'data_referencia_doc': '2024'} → 200 42
```
{"name":"dv_notas_empenhos","elements":[]}
```

/notas_pagamentos {'exercicio_orcamento': '2024', 'data_referencia_doc': '202403'} → 200 44
```
{"name":"dv_notas_pagamentos","elements":[]}
```

/notas_pagamentos {'exercicio_orcamento': '202400', 'data_referencia_doc': '202403'} → 200 3,000
```
{"name":"dv_notas_pagamentos","elements":[{"codigo_municipio":"057","exercicio_orcamento":202400,"codigo_orgao":"01","codigo_unidade_orcamentaria":"101 ","data_emissao_empenho":"2024-01-02T00:00:00","numero_empenho":"99000003","numero_sub_empenho":"009","numero_nota_pagamento":"00929030","data_referencia_doc":202403,"numero_documento_caixa":"00000000","data_nota_pagamento":"2024-03-14T00:00:00","valor_nota_pagamento":6937.4200,"valor_empenhado_a_pagar":958750.3600,"estado_de_estornado":0,"nome_responsavel_pagamento":"PAULO FERREIRA ROLIM","cpf_responsavel_pagamento":"uJZlOAvMLVSi6EJmv0fLXg=="},{"codigo_municipio":"057","exercicio_orcamento":202400,"codigo_orgao":"01","codigo_unidade_orcamentaria":"101 ","data_emissao_empenho":"2024-01-02T00:00:00","numero_empenho":"99000003","numero_sub_empenho":"010","numero_nota_pagamento":"00931989","data_referencia_doc":202403,"numero_documento_caixa":"00000000","data_nota_pagamento":"2024-03-21T00:00:00","valor_nota_pagamento":2758.2200,"valor_empenhado_a_pagar":955992.1400,"estado_de_estornado":0,"nome_responsavel_pagamento":"PAULO FERREIRA ROLIM","cpf_responsavel_pagamento":"uJZlOAvMLVSi6EJmv0fLXg=="},{"codigo_municipio":"057","exercicio_orcamento":202400,"codigo_orgao":"01","codigo_unidade_orcamentaria":"101 ","data_emissao_empenho":"2024-01-02T00:00:00","numero_empenho":"99000003","numero_sub_empenho":"011","numero_nota_pagamento":"00931975","data_referencia_doc":202403,"numero_documento_caixa":"00000000","data_nota_pagamento":"2024-03-21T00:00:00","valor_nota_pagamento":2618.0100,"valor_empenhado_a_pagar":953374.1300,"estado_de_estornado":0,"nome_responsavel_pagamento":"PAULO FERREIRA ROLIM","cpf_responsavel_pagamento":"uJZlOAvMLVSi6EJmv0fLXg=="},{"codigo_municipio":"057","exercicio_orcamento":202400,"codigo_orgao":"01","codig
```

/notas_pagamentos {'exercicio_orcamento': '2024', 'data_referencia_doc': '20240301'} → 200 44
```
{"name":"dv_notas_pagamentos","elements":[]}
```

/notas_pagamentos {'exercicio_orcamento': '2024', 'data_referencia_doc': '2024'} → 200 44
```
{"name":"dv_notas_pagamentos","elements":[]}
```
