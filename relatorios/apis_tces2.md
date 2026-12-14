# APIs de dados abertos dos Tribunais — rotas


## CE — https://api-dados-abertos.tce.ce.gov.br/ → 200 text/html; charset=UTF-8 615


## CE — https://api-dados-abertos.tce.ce.gov.br/sim/ → 200 text/html; charset=UTF-8 4,239
- ./swagger-ui.css

## CE — https://api-dados-abertos.tce.ce.gov.br/sim/swagger.json → 404 text/html;charset=UTF-8 1,112


## CE — https://api-dados-abertos.tce.ce.gov.br/openapi.json → 404 text/html; charset=UTF-8 162


## CE — https://api-dados-abertos.tce.ce.gov.br/docs → 404 text/html; charset=UTF-8 162


## SE — https://www.tce.se.gov.br/visualizadorRelatorios/swagger/docs/v1 → 200 application/json; charset=utf-8 1,517
- GET /api/Contratos/ContratosVigentes · []
- GET /api/Contratos/Fornecedores · []
- GET /api/Despesas/Empenhos · ['exercicio', 'ug']
- GET /api/Receitas/Arrecadadas · ['exercicio', 'ug']

## AM — https://econtasapi.tce.am.gov.br/v3/api-docs → 200 application/json 42,514
- POST /auth · []
- GET /transparencia/dados-abertos/unidades · []
- GET /transparencia/dados-abertos/receitasPrevistas/{idUnidadeGestora}/{exercicio} · ['idUnidadeGestora', 'exercicio']
- GET /transparencia/dados-abertos/receitasArrecadadas/{idUnidadeGestora}/{exercicio} · ['idUnidadeGestora', 'exercicio']
- GET /transparencia/dados-abertos/passagens · []
- GET /transparencia/dados-abertos/pagamentos/{idUnidadeGestora}/{exercicio}/{mes} · ['idUnidadeGestora', 'exercicio', 'mes']
- GET /transparencia/dados-abertos/ordem_cronologica_pagamento · []
- GET /transparencia/dados-abertos/movimentacoesContabeis/{idUnidadeGestora}/{exercicio}/{mes} · ['idUnidadeGestora', 'exercicio', 'mes']
- GET /transparencia/dados-abertos/lotaciograma · ['dataInicioAdmissao', 'dataFimAdmissao']
- GET /transparencia/dados-abertos/licitacoes/{idUnidadeGestora}/{exercicio} · ['idUnidadeGestora', 'exercicio']
- GET /transparencia/dados-abertos/julgamentos/sessao · []
- GET /transparencia/dados-abertos/julgamentos/sessao/orgaoJulgador/{orgaoJulgador}/data/{dataSessao} · ['orgaoJulgador', 'dataSessao']
- GET /transparencia/dados-abertos/estagiarios · []
- GET /transparencia/dados-abertos/empenhos/{idUnidadeGestora}/{exercicio}/{mes} · ['idUnidadeGestora', 'exercicio', 'mes']
- GET /transparencia/dados-abertos/dotacoes/{idUnidadeGestora}/{exercicio} · ['idUnidadeGestora', 'exercicio']
- GET /transparencia/dados-abertos/dispensaInexigibilidadeLicitacao/{idUnidadeGestora}/{exercicio} · ['idUnidadeGestora', 'exercicio']
- GET /transparencia/dados-abertos/contratos/{idUnidadeGestora}/{exercicio} · ['idUnidadeGestora', 'exercicio']
- GET /transparencia/dados-abertos/adesoesAta/{idUnidadeGestora}/{exercicio} · ['idUnidadeGestora', 'exercicio']
- GET /consulta/retificadora · ['num_ano', 'num_periodo', 'cod_municipio']
- GET /consulta/receita · ['num_ano', 'num_periodo', 'cod_municipio']
- GET /consulta/funcao12 · ['num_ano', 'num_periodo', 'cod_municipio']
- GET /consulta/despesa · ['num_ano', 'num_periodo', 'cod_municipio']
- GET /audicop/processoInteressado/{idEscrito} · ['idEscrito']
- GET /audicop/processo/{numero}/{ano} · ['numero', 'ano']
- GET /audicop/listaTransferenciasVoluntarias/{cnpjUnidade}/{exercicio} · ['cnpjUnidade', 'exercicio']
- GET /audicop/listaObras/{idUnidadeGestora}/{exercicio} · ['idUnidadeGestora', 'exercicio']
- GET /audicop/listaLicitacoes/{idUnidadeGestora}/{exercicio} · ['idUnidadeGestora', 'exercicio']
- GET /audicop/listaEmpenhos/{idUnidadeGestora}/{exercicio} · ['idUnidadeGestora', 'exercicio']
- GET /audicop/listaDespesaAutorizadaRealizada/{idUnidadeGestora}/{exercicio} · ['idUnidadeGestora', 'exercicio']
- GET /audicop/listaContratos/{idUnidadeGestora}/{exercicio} · ['idUnidadeGestora', 'exercicio']
- GET / · []

## AM — https://econtasapi.tce.am.gov.br/v2/api-docs → 404 application/json 100
```
{"timestamp": "2026-12-14T00:06:55.358+00:00", "status": 404, "error": "Not Found", "path": "/v2/api-docs"}
```

## PI — https://www.tcepi.tc.br/portaldacidadania/dados-abertos → 200 text/html 23,259


## ES — https://www.tcees.tc.br/portal-da-transparencia/dados-abertos/ → 200 text/html; charset=UTF-8 186,583
- /portal-da-transparencia/dados-abertos/
- http://dados.es.gov.br/dataset/acordos-administracao-do-tcees/resource/de305bbe-8a9f-429e-ade3-20366be60b69
- https://dados.es.gov.br/
- https://dados.es.gov.br/dataset/acordos-administracao-do-tcees/resource/31a28de8-9e93-45b9-980b-14154ec9f37a
- https://dados.es.gov.br/dataset/acordos-administracao-do-tcees/resource/48f2db19-ee8a-4eba-97bf-b0d3ef028d71
- https://dados.es.gov.br/dataset/acordos-administracao-do-tcees/resource/5d70ca26-3277-45f1-9955-cd110a4ed761
- https://dados.es.gov.br/dataset/acordos-administracao-do-tcees/resource/a2891d73-1b0b-46bc-a537-fd696215c1e7
- https://dados.es.gov.br/dataset/acordos-administracao-do-tcees/resource/ba252df8-6857-45dc-9eed-1191725fc842
- https://dados.es.gov.br/dataset/acordos-administracao-do-tcees/resource/dab94e20-a0e6-4d31-b1f7-fd1479cefd95
- https://dados.es.gov.br/dataset/acordos-administracao-do-tcees/resource/f3069ed1-ebec-4a5c-b02f-4e0fdb75f92f
- https://dados.es.gov.br/dataset/aquisicoes-administracao-do-tcees/resource/88115ec4-572c-4511-bb8d-e172e21f021d
- https://dados.es.gov.br/dataset/aquisicoes-administracao-do-tcees/resource/c075bee9-db41-47bc-b976-31da4b0df258
- https://dados.es.gov.br/dataset/aquisicoes-administracao-do-tcees/resource/e9541bc2-d5f5-4012-a98e-3c6af3e40cd4
- https://dados.es.gov.br/dataset/aquisicoes-administracao-do-tcees/resource/eeefc286-8d7c-47ec-a38e-3b9f1253e35a
- https://dados.es.gov.br/dataset/lista-de-responsaveis-consultas-tcees/resource/2c27a170-e415-4b9d-9679-49a65903979a
- https://dados.es.gov.br/dataset/lista-de-responsaveis-consultas-tcees/resource/4fe9a28d-02b4-438b-851b-ea33904f2344
- https://dados.es.gov.br/dataset/lista-de-responsaveis-consultas-tcees/resource/ca979cb0-7ee5-4d91-af6c-804a353b9ef2
- https://dados.es.gov.br/dataset/lista-de-responsaveis-consultas-tcees/resource/d2a18709-9c15-46da-bdbd-fbc3ddbc2202
- https://dados.es.gov.br/dataset/o-tribunal-dados-tcees/resource/9e61d5c2-5f75-43e4-a4e0-ddd7fe03f3cf
- https://dados.es.gov.br/dataset/o-tribunal-dados-tcees/resource/b09786e3-62be-440f-b7c5-e1174e4191dc
- https://dados.es.gov.br/dataset/o-tribunal-dados-tcees/resource/c2ff1797-97df-4941-ad7c-3c4e17e7412b
- https://dados.es.gov.br/dataset/o-tribunal-dados-tcees/resource/ec8b6ad0-5873-4a37-8de2-0697c980c5a4
- https://dados.es.gov.br/dataset/orcamentos/resource/1474cbb1-04c8-4391-82cb-fcf3d14d64a4
- https://dados.es.gov.br/dataset/orcamentos/resource/1fb79602-69c3-41ca-8dd1-993a5fe366fc
- https://dados.es.gov.br/dataset/orcamentos/resource/2b916dcc-95aa-40a2-b6b9-7b096d40b641
- https://dados.es.gov.br/dataset/orcamentos/resource/5d1c95be-d4bb-4c14-a906-a22bc2bbc93a
- https://dados.es.gov.br/dataset/orcamentos/resource/6de3f73d-8be1-486c-93d1-c4f7ee89450d
- https://dados.es.gov.br/dataset/orcamentos/resource/825a920b-ab65-49a4-a39e-15877864a62d
- https://dados.es.gov.br/dataset/orcamentos/resource/f66b045e-71ec-48df-93d5-96bbcbaa361f
- https://dados.es.gov.br/dataset/pessoal-administracao-do-tcees
- 
