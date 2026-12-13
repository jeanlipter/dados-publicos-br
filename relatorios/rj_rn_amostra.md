# RJ e RN — amostras


## https://dados.tcerj.tc.br/api/v1/empenho_municipio?ano=2024&inicio=0&limite=3&jsonfull=true → 200 279,584,382 bytes
```
﻿[{"Ente":"SILVA JARDIM","Unidade":"FUNDO MUNICIPAL SAUDE SILVA JARDIM","Ano":2024,"Mes":"05","NumeroEmpenho":"000001","TipoPessoa":"FÍSICA","CPFCNPJ":"61*******00","Funcao":"SAÚDE","Empenhado":0.0,"Liquidado":0.0,"Pago":9206.44},{"Ente":"SANTO ANTONIO DE PADUA","Unidade":"PREFEITURA SANTO ANTONIO DE PADUA","Ano":2024,"Mes":"10","NumeroEmpenho":"000001","TipoPessoa":"JURÍDICA","CPFCNPJ":"00000000031232","Funcao":"ADMINISTRAÇÃO","Empenhado":0.0,"Liquidado":106953.9,"Pago":106953.9},{"Ente":"MACAE","Unidade":"CAMARA MACAE","Ano":2024,"Mes":"08","NumeroEmpenho":"000001","TipoPessoa":"JURÍDICA","CPFCNPJ":"33050071000158","Funcao":"LEGISLATIVA","Empenhado":0.0,"Liquidado":42189.33,"Pago":0.0},{"Ente":"ITAPERUNA","Unidade":"FUNDO MUN PREVIDÊNCIA SOCIAL ITAPERUNA","Ano":2024,"Mes":"05","NumeroEmpenho":"000001","TipoPessoa":"JURÍDICA","CPFCNPJ":"00360305000104","Funcao":"PREVIDÊNCIA SOCIAL","Empenhado":0.0,"Liquidado":192.0,"Pago":192.0},{"Ente":"DUAS BARRAS","Unidade":"FUNDO MUN SAUDE DUAS BARRAS","Ano":2024,"Mes":"11","NumeroEmpenho":"000001","TipoPessoa":"JURÍDICA","CPFCNPJ":"03392348000917","Funcao":"SAÚDE","Empenhado":-85999.71,"Liquidado":0.0,"Pago":2594.4},{"Ente":"LAJE DO MURIAE","Unidade":"FUNDO MUN DE EDUCAÇÃO DE LAJE DO MURIAE","Ano":2024,"Mes":"07","NumeroEmpenho":"000001","TipoPessoa":"JURÍDICA","CPFCNPJ":"33050071000158","Funcao":"EDUCAÇÃO","Empenhado":0.0,"Liquidado":103.11,"Pago":244.38},{"Ente":"BOM JARDIM","Unidade":"INSTITUTO PREVIDENCIA SERV BOM JARDIM","Ano":2024
```

## https://dados.tcerj.tc.br/api/v1/empenho_municipio?ano=2024&municipio=MACAE&inicio=0&limite=2 → 200 495 bytes
```
{"Empenhos":[{"Ente":"MACAE","Unidade":"FUNDO MUN ASSIST SOCIAL MACAÉ","Ano":2024,"Mes":7,"NumeroEmpenho":1,"TipoPessoa":"JURÍDICA","CPFCNPJ":"29700143000198","Funcao":"ASSISTÊNCIA SOCIAL","Empenhado":0.0,"Liquidado":261187.65,"Pago":261187.65},{"Ente":"MACAE","Unidade":"INSTITUTO PREVIDÊNCIA SERV MUN MACAÉ","Ano":2024,"Mes":9,"NumeroEmpenho":1,"TipoPessoa":"JURÍDICA","CPFCNPJ":"33050071000158","Funcao":"PREVIDÊNCIA SOCIAL","Empenhado":0.0,"Liquidado":12739.33,"Pago":0.0}],"Count":2}
```

## https://dados.tcerj.tc.br/api/v1/contratos_municipio?ano=2024&inicio=0&limite=2 → 200 1,248 bytes
```
{"Contratos":[{"Ente":"CARAPEBUS","UnidadeGestora":"86","NumeroContrato":"..0033/2023","AnoContrato":2024,"TipoPessoa":null,"CNPJCPFContratado":"24433762000140","Contratado":"VIABILIZAR CONSTRUÇÕES E SERVIÇOS LTDA","ProcessoLicitatorio":"001/2023","Modalidade":"TOMADA DE PREÇOS","ProcessoDispensa":null,"TipoContrato":"SERVIÇOS","Objeto":"OBRA DE READEQUAÇAO NO PRONTO ATENDIMENTO CARLITO GONCALVES","DataAssinaturaContrato":"2024-02-12","DataVencimentoContrato":"2024-04-11","ValorContrato":0.0,"ValorEmpenhado":null,"ValorLiquidado":null,"ValorPago":null,"PercentualRecursosUniao":null,"UtilizaLei14133":"Não","PossuiRecursoDaUniao":"Outros"},{"Ente":"CARAPEBUS","UnidadeGestora":"86","NumeroContrato":"..080/2022","AnoContrato":2024,"TipoPessoa":null,"CNPJCPFContratado":"**********","Contratado":"ROBERTO LUIZ DE SOUZA ALVARENGA","ProcessoLicitatorio":null,"Modalidade":null,"ProcessoDispensa":"107/2022","TipoContrato":"LOCAÇÃO","Objeto":"CONTRATO DE LOCAÇÃO DE IMÓVEL","DataAssinaturaContrato":"2024-08-18","DataVencimentoContrato":"2025-08-17","ValorContrato":10096.2,"ValorEmpenhado":10096.2,"ValorLiquidado":8413.5,"ValorPago":0.0,"PercentualRecursosUniao":null,"UtilizaLei14133":"Não","PossuiRecursoDaUniao":"N"}],"Count":2}
```

## https://apidadosabertos.tce.rn.gov.br/api/UnidadesJurisdicionadasApi/UnidadesJurisdicionadas/json → 404 3,368 bytes
```
<!DOCTYPE html>
<html>
    <head>
        <title>The resource cannot be found.</title>
        <meta name="viewport" content="width=device-width" />
        <style>
         body {font-family:"Verdana";font-weight:normal;font-size: .7em;color:black;} 
         p {font-family:"Verdana";font-weight:normal;color:black;margin-top: -5px}
         b {font-family:"Verdana";font-weight:bold;color:black;margin-top: -5px}
         H1 { font-family:"Verdana";font-weight:normal;font-size:18pt;color:red }
         H2 { font-family:"Verdana";font-weight:normal;font-size:14pt;color:maroon }
         pre {font-family:"Consolas","Lucida Console",Monospace;font-size:11pt;margin:0;padding:0.5em;line-height:14pt}
         .marker {font-weight: bold; color: black;text-decoration: none;}
         .version {color: gray;}
         .error {margin-bottom: 10px;}
         .expandable { text-decoration:underline; font-weight:bold; color:navy; cursor:pointer; }
         @media screen and (max-width: 639px) {
          pre { width: 440px; overflow: auto; white-space: pre-wrap; word-wrap: break-word; }
         }
         @media screen and (max-width: 479px) {
          pre { width: 280px; }
         }
        </style>
    </head>

    <body bgcolor="white">

            <span><H1>Server Error in '/' Application.<hr width=100% size=1 color=silver></H1>

            <h2> <i>The resource cannot be found.</i> </h2></span>

            <font face="Arial, Helvetica, Geneva, SunSan
```

## https://apidadosabertos.tce.rn.gov.br/swagger/docs/v1 → 200 11,238 bytes
```
{"swagger":"2.0","info":{"version":"v1","title":"Api Dados Abertos TCERN"},"host":"apidadosabertos.tce.rn.gov.br","schemes":["http","https"],"paths":{"/api/InformacoesBasicasApi/JurisdicionadosTCE/{formato}":{"get":{"tags":["InformacoesBasicasApi"],"summary":"Relação dos Jurisdicionados + Tribunal de Contas","operationId":"InformacoesBasicasApi_JurisdicionadosTCE","consumes":[],"produces":["application/json","text/json"],"parameters":[{"name":"formato","in":"path","description":"Formato para saída dos dados","required":true,"type":"string","enum":["Json","Csv"]}],"responses":{"200":{"description":"OK","schema":{"type":"object"}}}}},"/api/InformacoesBasicasApi/GrupoUnidadeJurisdicionada/{formato}":{"get":{"tags":["InformacoesBasicasApi"],"summary":"Grupo Unidade Jurisdicionada","operationId":"InformacoesBasicasApi_GrupoUnidadeJurisdicionada","consumes":[],"produces":["application/json","text/json"],"parameters":[{"name":"formato","in":"path","description":"Formato para saída dos dados","required":true,"type":"string"}],"responses":{"200":{"description":"OK","schema":{"type":"object"}}}}},"/api/BalancoOrcamentarioApi/Despesa/{formato}/{AnoReferencia}/{BimestreReferencia}/{IdentificadorUnidade}":{"get":{"tags":["BalancoOrcamentarioApi"],"summary":"Anexo 01 - Balanço Orçamentário - Despesa","operationId":"BalancoOrcamentarioApi_Despesa","consumes":[],"produces":["application/json","text/json"],"parameters":[{"name":"formato","in":"path","description":"Formato para saída dos dados
```
