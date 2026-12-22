# TCE-MA — grupos da API


## Sacop → HTTP 200
- 🌐 GET /sacop/unidade ['request']
- 🌐 GET /sacop/poder []
- 🌐 GET /sacop/licitacao/link-documentos ['request']
- 🌐 GET /sacop/licitacao ['request']
- 🌐 GET /sacop/fornecedor ['request']
- 🌐 GET /sacop/ente ['nome']
- 🌐 GET /sacop/contrato/documento ['request']
- 🌐 GET /sacop/contrato ['request']

## Sinc Fiscal 2025 → HTTP 200
- 🔒 GET /sincfiscal/2025/unidadeorcamentaria ['Authorization', 'request']
- 🔒 GET /sincfiscal/2025/unidadegestora ['Authorization', 'request']
- 🔒 GET /sincfiscal/2025/restospagar ['Authorization', 'request']
- 🔒 GET /sincfiscal/2025/repasse ['Authorization', 'request']
- 🔒 GET /sincfiscal/2025/receitaprevista ['Authorization', 'request']
- 🔒 GET /sincfiscal/2025/receitaorcamentaria ['Authorization', 'request']
- 🔒 GET /sincfiscal/2025/receitaextraorcamentaria ['Authorization', 'request']
- 🔒 GET /sincfiscal/2025/programa ['Authorization', 'request']
- 🔒 GET /sincfiscal/2025/planejamento ['Authorization', 'request']
- 🔒 GET /sincfiscal/2025/pagamento ['Authorization', 'request']
- 🔒 GET /sincfiscal/2025/ordenadordespesa ['Authorization', 'request']
- 🔒 GET /sincfiscal/2025/liquidacao ['Authorization', 'request']
- 🔒 GET /sincfiscal/2025/empenho ['Authorization', 'request']
- 🔒 GET /sincfiscal/2025/dotacao ['Authorization', 'request']
- 🔒 GET /sincfiscal/2025/despesaextraorcamentaria ['Authorization', 'request']
- 🔒 GET /sincfiscal/2025/balancete ['Authorization', 'request']
- 🔒 GET /sincfiscal/2025/atualizacaoorcamentaria ['Authorization', 'request']
- 🔒 GET /sincfiscal/2025/acao ['Authorization', 'request']

Esquema Request: {"exercicio": {"type": "integer", "format": "int32"}, "periodo": {"type": "string", "enum": ["BIMESTRE_1", "BIMESTRE_2", "BIMESTRE_3", "BIMESTRE_4", "BIMESTRE_5", "BIMESTRE_6"]}, "poder": {"type": "string", "enum": ["EXECUTIVO", "LEGISLATIVO", "JUDICIARIO", "CONSORCIO"]}, "cpnjEntidade": {"type": "string"}, "enteId": {"type": "integer", "format": "int32"}, "page": {"type": "integer", "format": "int32"}, "size": {"type": "integer", "format": "int32"}, "codigoPrograma": {"type": "string"}, "numeroLei": {"type": "integer", "format": "int32"}, "anoLei": {"type": "integer", "format": "int32"}, "codigoAcao": {"type": "string"}, "tipoAcao": {"type": "integer", "format": "int32"}, "dataInicio": {"type": "string", "format": "date-time"}}

Teste /sacop/ente?nome=CAXIAS → HTTP 400: 404 : "{"timestamp":"2026-12-22T18:47:17.822+00:00","status":404,"error":"Not Found","path":"/gestores/api/ente/find-all-ma"}"

Teste /sacop/contrato?page=0&size=2 → HTTP 400: I/O error on GET request for "http://sacop-api.base-services-prd:8081/sacop/api/contrato/find-all": sacop-api.base-services-prd; nested exception is java.net.UnknownHostException: sacop-api.base-services-prd

Teste /sacop/fornecedor?page=0&size=2 → HTTP 400: I/O error on GET request for "http://sacop-api.base-services-prd:8081/sacop/api/fornecedor/find-all": sacop-api.base-services-prd; nested exception is java.net.UnknownHostException: sacop-api.base-services-prd
