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
n municipios: 13
erro lendo municipios string indices must be integers, not 'str'

/notas_empenhos {'codigo_municipio': '057', 'exercicio_orcamento': '202400'} → 400 80
```
{"__errors__":[{"message":"The value of the parameter '$count' is not valid."}]}
```

/notas_empenhos {'codigo_municipio': '057', 'exercicio_orcamento': '2024'} → 400 80
```
{"__errors__":[{"message":"The value of the parameter '$count' is not valid."}]}
```

/notas_empenhos {'codigo_municipio': '057', 'exercicio_orcamento': '202400', 'data_referencia_doc': '202403'} → 400 80
```
{"__errors__":[{"message":"The value of the parameter '$count' is not valid."}]}
```

/notas_pagamentos {'codigo_municipio': '057', 'exercicio_orcamento': '202400'} → 400 80
```
{"__errors__":[{"message":"The value of the parameter '$count' is not valid."}]}
```

/notas_pagamentos {'codigo_municipio': '057', 'exercicio_orcamento': '2024'} → 400 80
```
{"__errors__":[{"message":"The value of the parameter '$count' is not valid."}]}
```

/notas_pagamentos {'codigo_municipio': '057', 'exercicio_orcamento': '202400', 'data_referencia_doc': '202403'} → 400 80
```
{"__errors__":[{"message":"The value of the parameter '$count' is not valid."}]}
```
