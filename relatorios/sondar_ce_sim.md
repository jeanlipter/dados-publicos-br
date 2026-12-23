# TCE-CE SIM — campos

## municipios 200
```
{"name":"dv_municipios","elements":[{"codigo_municipio":"001","nome_municipio":"T.C.M.","codigo_municipio_ibge":null,"codigo_municipio_geonames":null},{"codigo_municipio":"002","nome_municipio":"ABAIARA","codigo_municipio_ibge":"2300101","codigo_municipio_geonames":"6320034"},{"codigo_municipio":"003","nome_municipio":"ACARAPE","codigo_municipio_ibge":"2300150","codigo_municipio_geonames":"6320035"},{"codigo_municipio":"004","nome_municipio":"ACARAU","codigo_municipio_ibge":"2300200","codigo_municipio_geonames":"6320036"},{"codigo_municipio":"005","nome_municipio":"ACOPIARA","codigo_municipio_ibge":"2300309","codigo_municipio_geonames":"6324372"},{"codigo_municipio":"006","nome_municipio":"AIUABA","codigo_municipio_ibge":"2300408","codigo_municipio_geonames":"3408131"},{"codigo_municipio":
```
parse: Unterminated string starting at: line 1 column 5996 (char 5995)
cod Sobral: None
## notas_empenhos {'exercicio_orcamento': '202500'} → 200
```
{"name":"dv_notas_empenhos","elements":[]}
```
## notas_empenhos {'exercicio_orcamento': '2025'} → 200
```
{"name":"dv_notas_empenhos","elements":[]}
```
## notas_empenhos {'data_inicio': '2025-01-01', 'data_fim': '2025-01-31'} → 400
```
{"__errors__":[{"message":"The field 'data_inicio' does not exist."}]}
```
## notas_pagamentos {'exercicio_orcamento': '202500'} → 200
```
{"name":"dv_notas_pagamentos","elements":[]}
```
## notas_pagamentos {'exercicio_orcamento': '2025'} → 200
```
{"name":"dv_notas_pagamentos","elements":[]}
```
## notas_pagamentos {'data_inicio': '2025-01-01', 'data_fim': '2025-01-31'} → 400
```
{"__errors__":[{"message":"The field 'data_inicio' does not exist."}]}
```
## pagamentos_liquidacoes {'exercicio_orcamento': '202500'} → 400
```
{"__errors__":[{"code":31001,"message":"No search methods ready to be run. The following fields are obligatory: data_referencia_doc"}]}
```
## pagamentos_liquidacoes {'exercicio_orcamento': '2025'} → 400
```
{"__errors__":[{"code":31001,"message":"No search methods ready to be run. The following fields are obligatory: data_referencia_doc"}]}
```
## pagamentos_liquidacoes {'data_inicio': '2025-01-01', 'data_fim': '2025-01-31'} → 400
```
{"__errors__":[{"message":"The field 'data_inicio' does not exist."}]}
```
## movimentacoes_fontes_recursos {'exercicio_orcamento': '202500'} → 400
```
{"__errors__":[{"code":31001,"message":"No search methods ready to be run. The following fields are obligatory: data_referencia_doc"}]}
```
## movimentacoes_fontes_recursos {'exercicio_orcamento': '2025'} → 400
```
{"__errors__":[{"code":31001,"message":"No search methods ready to be run. The following fields are obligatory: data_referencia_doc"}]}
```
## movimentacoes_fontes_recursos {'data_inicio': '2025-01-01', 'data_fim': '2025-01-31'} → 400
```
{"__errors__":[{"message":"The field 'data_inicio' does not exist."}]}
```
## contratos {'exercicio_orcamento': '202500'} → 400
```
{"__errors__":[{"message":"The field 'exercicio_orcamento' does not exist."}]}
```
## contratos {'exercicio_orcamento': '2025'} → 400
```
{"__errors__":[{"message":"The field 'exercicio_orcamento' does not exist."}]}
```
## contratos {'data_inicio': '2025-01-01', 'data_fim': '2025-01-31'} → 500
```
{"__errors__":[{"code":50001,"message":"Error executing query. Total time 0.03 seconds.\n\nQUERY [PROJECTION] [ERROR] \nQUERY [SELECTION] [ERROR] \nQUERY [SELECTION] [ERROR] \nDV_CONTRATOS [ORDERBY] [ERROR] \nDV_CONTRATOS [PROJECTION] [ERROR] \nDV_CONTRATOS [SELECTION] [ERROR] \nDV_CONTRATOS [PROJECTION] [ERROR] \nDV_CONTRATOS [SELECTION] [ERROR] \nBV_CONTRATOS [BASE] [ERROR] \nBV_CONTRATOS [JDBC WRAPPER] [ERROR] \nBV_CONTRATOS#0 [JDBC ROUTE] [ERROR]  $1 -> Error parsing date '2025-01-01': Text '2025-01-01' could not be parsed at index 3"},{"code":1,"message":"QUERY [PROJECTION]  [ERROR]"},{"code":1,"message":"QUERY [SELECTION]  [ERROR]"},{"code":1,"message":"QUERY [SELECTION]  [ERROR]"},{"code":1,"message":"DV_CONTRATOS [PROJECTION]  [ERROR]"},{"code":1,"message":"DV_CONTRATOS [SELECTION]  [ERROR]"},{"code":1,"message":"DV_CONTRATOS [PROJECTION]  [ERROR]"},{"code":1,"message":"DV_CONTRATOS [SELECTION]  [ERROR]"},{"code":1,"message":"BV_CONTRATOS [BASE]  [ERROR]"},{"code":1,"message":"BV_CONTRATOS [JDBC WRAPPER]  [ERROR]"},{"code":1,"message":"BV_CONTRATOS#0 [JDBC ROUTE]  [ERROR] $1 -> Error parsing date '2025-01-01': Text '2025-01-01' could not be parsed at index 3","dataSource":"vdb_sim.ds_sim6"}]}
```
## contratados {'exercicio_orcamento': '202500'} → 400
```
{"__errors__":[{"message":"The field 'exercicio_orcamento' does not exist."}]}
```
## contratados {'exercicio_orcamento': '2025'} → 400
```
{"__errors__":[{"message":"The field 'exercicio_orcamento' does not exist."}]}
```
## contratados {'data_inicio': '2025-01-01', 'data_fim': '2025-01-31'} → 500
```
{"__errors__":[{"code":50001,"message":"Error executing query. Total time 0.023 seconds.\n\nQUERY [PROJECTION] [ERROR] \nQUERY [SELECTION] [ERROR] \nQUERY [SELECTION] [ERROR] \nDV_CONTRATADOS [ORDERBY] [ERROR] \nDV_CONTRATADOS [PROJECTION] [ERROR] \nDV_CONTRATADOS [SELECTION] [ERROR] \nDV_CONTRATADOS [PROJECTION] [ERROR] \nDV_CONTRATADOS [SELECTION] [ERROR] \nBV_CONTRATADOS [BASE] [ERROR] \nBV_CONTRATADOS [JDBC WRAPPER] [ERROR] \nBV_CONTRATADOS#0 [JDBC ROUTE] [ERROR]  $1 -> Error parsing date '2025-01-01': Text '2025-01-01' could not be parsed at index 3"},{"code":1,"message":"QUERY [PROJECTION]  [ERROR]"},{"code":1,"message":"QUERY [SELECTION]  [ERROR]"},{"code":1,"message":"QUERY [SELECTION]  [ERROR]"},{"code":1,"message":"DV_CONTRATADOS [PROJECTION]  [ERROR]"},{"code":1,"message":"DV_CONTRATADOS [SELECTION]  [ERROR]"},{"code":1,"message":"DV_CONTRATADOS [PROJECTION]  [ERROR]"},{"code":1,"message":"DV_CONTRATADOS [SELECTION]  [ERROR]"},{"code":1,"message":"BV_CONTRATADOS [BASE]  [ERROR]"},{"code":1,"message":"BV_CONTRATADOS [JDBC WRAPPER]  [ERROR]"},{"code":1,"message":"BV_CONTRATADOS#0 [JDBC ROUTE]  [ERROR] $1 -> Error parsing date '2025-01-01': Text '2025-01-01' could not be parsed at index 3","dataSource":"vdb_sim.ds_sim6"}]}
```