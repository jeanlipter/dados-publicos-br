# Ligação emenda PIX → pagamento das prefeituras, por estado


## PB — 4 arquivos
- pagamentos_2023.csv.gz · colunas: ['municipio', 'descricao_unidade_gestora', 'cpf_cnpj', 'nome_credor', 'codigo_fonte_recurso', 'empenhado', 'pago'] · fonte: ['codigo_fonte_recurso']
  - codigo_fonte_recurso: 65 valores; exemplos ['500', '600', '660', '540', '550']; com emenda/706: {'706': np.int64(395)}

## PE — 4 arquivos
- pagamentos_2023.csv.gz · colunas: ['CODIGO_MUNICIPIO', 'NOMEUNIDADEGESTORA', 'CPF_CNPJ', 'FORNECEDOR', 'FONTERECURSO', 'VALOREMPENHADO', 'VALORPAGO'] · fonte: ['FONTERECURSO']
  - FONTERECURSO: 121 valores; exemplos ['Recursos não Vinculados de Impostos', 'Outros Recursos não Vinculados', 'Transferências Fundo a Fundo de Recursos do SUS provenientes do Governo Federal - Bloco de Manutenção das Ações e Serviços Públicos de Saúde', 'Transferência de Recursos do Fundo Nacional de Assistência Social - FNAS', 'Transferências do FUNDEB - Impostos e Transferências de Impostos']; com emenda/706: {'Transferência Especial da União': np.int64(784), 'Transferência Especial dos Estados': np.int64(23), 'TRANSFERÊNCIA ESPECIAL DA UNIÃO': np.int64(3)}

## PR — 4 arquivos
- pagamentos_2023.csv.gz · colunas: ['ibge', 'municipio', 'entidade', 'credor_id', 'credor', 'empenhado', 'pago'] · fonte: []

## RJ — 8 arquivos
- contratos_2023.csv.gz · colunas: ['Ente', 'UnidadeGestora', 'NumeroContrato', 'AnoContrato', 'TipoPessoa', 'CNPJCPFContratado', 'Contratado', 'ProcessoLicitatorio', 'Modalidade', 'ProcessoDispensa', 'TipoContrato', 'Objeto', 'DataAssinaturaContrato', 'DataVencimentoContrato', 'ValorContrato', 'ValorEmpenhado', 'ValorLiquidado', 'ValorPago', 'PercentualRecursosUniao', 'UtilizaLei14133', 'PossuiRecursoDaUniao'] · fonte: []

## RS — 4 arquivos
- pagamentos_2023.csv.gz · colunas: ['cd_orgao', 'nome_orgao', 'cnpj_cpf', 'nm_credor', 'empenhado', 'pago'] · fonte: []

## SP — 3 arquivos
- pagamentos_2023.csv.gz · colunas: ['ibge', 'municipio', 'orgao', 'credor_id', 'credor', 'fonte', 'funcao', 'pago'] · fonte: ['fonte']
  - fonte: 17 valores; exemplos ['TESOURO', 'TRANSFERÊNCIAS E CONVÊNIOS FEDERAIS-VINCULADOS', 'TRANSFERÊNCIAS E CONVÊNIOS ESTADUAIS-VINCULADOS', 'RECURSOS PRÓPRIOS DA ADMINISTRAÇÃO INDIRETA', 'TRANSFERÊNCIAS E CONVÊNIOS FEDERAIS-VINCULADOS - EXERCICIOS ANTERIORES']; com emenda/706: {'EMENDAS PARLAMENTARES INDIVIDUAIS': np.int64(1944), 'EMENDAS PARLAMENTARES INDIVIDUAIS - EXERCÍCIOS ANTERIORES': np.int64(166)}

# SP — emenda PIX recebida × paga com a fonte de emenda

Fonte usada: “EMENDAS PARLAMENTARES INDIVIDUAIS”

|   ano |   cidades_receberam |   cidades_pagaram |       recebido |           pago |
|------:|--------------------:|------------------:|---------------:|---------------:|
|  2023 |              534.00 |            231.00 | 790,452,007.00 | 414,801,194.95 |
|  2024 |              459.00 |            270.00 | 645,010,461.00 | 725,953,465.85 |
|  2025 |              334.00 |            289.00 | 475,103,195.82 | 766,550,909.46 |
|  2026 |              278.00 |              0.00 | 294,001,541.33 |           0.00 |

Nomes que não casaram (pagaram mas não aparecem recebendo): 19 → ['BURITIZAL', 'EMBU-GUACU', 'FERNANDO PRESTES', 'FLORINEA', 'GALIA', 'GARCA', 'JERIQUARA', 'JULIO MESQUITA', 'NEVES PAULISTA', 'NHANDEARA', 'PALMARES PAULISTA', 'PARAISO', 'PAULINIA', 'PIRANGI', 'POTIM']

Maior dinheiro de emenda PIX ainda não pago:

| mun             |       recebido |          pago |   ainda_nao_pago |
|:----------------|---------------:|--------------:|-----------------:|
| CARAPICUIBA     | 138,192,742.50 |          0.00 |   138,192,742.50 |
| SAO PAULO       |  62,679,953.13 |          0.00 |    62,679,953.13 |
| COTIA           |  54,877,743.00 |          0.00 |    54,877,743.00 |
| MAIRIPORA       |  50,979,749.00 |  3,623,674.29 |    47,356,074.71 |
| ITAPEVI         |  34,973,155.00 |          0.00 |    34,973,155.00 |
| EMBU DAS ARTES  |  30,777,314.15 |          0.00 |    30,777,314.15 |
| OSASCO          |  44,745,000.00 | 17,719,608.05 |    27,025,391.95 |
| ITAQUAQUECETUBA |  25,735,102.00 |          0.00 |    25,735,102.00 |
| HORTOLANDIA     |  23,126,467.00 |          0.00 |    23,126,467.00 |
| MAUA            |  21,640,668.99 |          0.00 |    21,640,668.99 |

Quem mais recebeu dinheiro de emenda das prefeituras:

|                                                                       |          pago |   cidades |
|:----------------------------------------------------------------------|--------------:|----------:|
| ('46925111000100', 'SANTA CASA MISERIC CAPIVARI')                     | 25,951,143.85 |      1.00 |
| ('44214203000156', 'ASSOCIACAO SAO LEOPOLDO MANDIC - SL MANDIC')      | 22,327,142.00 |      1.00 |
| ('46030318000116', 'REAL SOCIEDADE PORTUGUESA DE BENEFICENCIA')       | 17,791,111.00 |      1.00 |
| ('46045290000190', 'IRMANDADE DE MISERICÓRDIA DE CAMPINAS')           | 13,387,941.67 |      1.00 |
| ('96295654000169', 'INSTITUTO SOCIAL DE SAÚDE SÃO LUCAS')             | 10,736,568.46 |      1.00 |
| ('46043980000100', 'MATERNIDADE DE CAMPINAS EM RECUPERACAO JUDICIAL') |  8,932,255.28 |      1.00 |
| ('72743883000130', 'SUZUKI ENGENHARIA E CONSTRUCOES LTDA')            |  8,398,571.25 |      2.00 |
| ('50351626000110', 'BENEFICENCIA HOSPITALAR DE CESARIO LANGE')        |  8,244,976.30 |      2.00 |
| ('54122213000115', 'SANTA CASA DE MISERICÓRDIA DE PINDAMONHANGABA')   |  7,965,758.35 |      1.00 |
| ('09515344000108', 'ADES-AGENCIA DE DESENV.ECONOMICO SOCIAL-SOROC')   |  7,021,134.34 |      1.00 |
| ('45349461000102', 'ASSOCIACAO HOSPITALAR BENEFICIENTE DO BRASIL')    |  6,810,000.00 |      1.00 |
| ('51469187000108', 'SOCIEDADE OPERARIA HUMANITARIA')                  |  6,670,000.00 |      1.00 |

# PE — emenda PIX recebida × paga com a fonte de emenda

Fonte usada: “Transfer[eê]ncia Especial da Uni[aã]o”

|   ano |   cidades_receberam |   cidades_pagaram |       recebido |           pago |
|------:|--------------------:|------------------:|---------------:|---------------:|
|  2023 |              156.00 |             57.00 | 374,129,972.50 |  80,404,709.33 |
|  2024 |              148.00 |            104.00 | 351,158,816.00 | 299,455,978.32 |
|  2025 |              153.00 |              1.00 | 324,396,976.86 |     136,379.70 |
|  2026 |              141.00 |              2.00 | 304,773,804.36 |     988,101.56 |

Nomes que não casaram (pagaram mas não aparecem recebendo): 20 → ['ALMAS', 'AUTARQUIA DE MANUTENCAO E LIMPEZA URBANA DO RECIFE', 'AUTARQUIA DE URBANIZACAO DO RECIFE', 'BOA VISTA', 'CAPIBARIBE', 'CARRO', 'COROA GRANDE', 'EGITO', 'GOITA', 'GUARARAPES', 'ITAENGA', 'ITAMARACA', 'LERIO', 'MATA', 'NORTE']

Maior dinheiro de emenda PIX ainda não pago:

| mun                  |      recebido |         pago |   ainda_nao_pago |
|:---------------------|--------------:|-------------:|-----------------:|
| SAO CAITANO          | 42,752,109.05 |         0.00 |    42,752,109.05 |
| BOM JARDIM           | 45,647,520.09 | 8,312,468.69 |    37,335,051.40 |
| PAUDALHO             | 26,193,166.00 |         0.00 |    26,193,166.00 |
| SURUBIM              | 24,050,451.00 | 1,533,012.79 |    22,517,438.21 |
| RECIFE               | 21,491,049.00 | 1,418,361.90 |    20,072,687.10 |
| JUCATI               | 18,872,322.91 |         0.00 |    18,872,322.91 |
| SANHARO              | 26,890,000.00 | 9,074,509.33 |    17,815,490.67 |
| BOM CONSELHO         | 17,640,348.00 |         0.00 |    17,640,348.00 |
| SAO LOURENCO DA MATA | 16,251,640.63 |         0.00 |    16,251,640.63 |
| IATI                 | 16,085,159.00 |         0.00 |    16,085,159.00 |

Quem mais recebeu dinheiro de emenda das prefeituras:

|                                                                          |          pago |   cidades |
|:-------------------------------------------------------------------------|--------------:|----------:|
| ('09539563000127', 'CSR - CONSTRUCOES E SERVICOS RODOVIARIOS LTDA EM')   | 10,531,112.00 |      1.00 |
| ('05545366000160', 'C P M CONSTRUTORA LTDA')                             | 10,503,550.79 |      7.00 |
| ('29987637000103', 'WORK MED SERVICOS MEDICO HOSPITALAR LTDA')           | 10,124,456.19 |      3.00 |
| ('08135535000181', 'CONSTRUTORA FJ LTDA')                                |  8,178,346.44 |      2.00 |
| ('00758756000102', 'CONSTRUTORA ANCAR LTDA')                             |  8,043,151.67 |      6.00 |
| ('22564221000125', 'ASSOCIAÇÃO BENEFICENTE JOÃO PAULO II')               |  8,001,978.43 |      1.00 |
| ('08946024000140', 'INCA ESTRUTURAS METALICAS CONSTRUCAO E URBANIZAC')   |  6,085,760.00 |      1.00 |
| ('30091618000175', 'FUNDACAO VIDA')                                      |  5,819,977.65 |      1.00 |
| ('50044781000194', 'JBM DISTRIBUIDORA DE MEDICAMENTOS E LOGISTICA LTDA') |  4,730,666.38 |      9.00 |
| ('05545366000160', 'CPM CONSTRUTORA LTDA EPP')                           |  4,000,000.00 |      1.00 |
| ('10641065000170', 'NIEMAIA CONSTRUCOES LTDA')                           |  3,998,142.94 |      1.00 |
| ('10443512000186', 'INSTITUTO DE DESENVOLVIMENTO HUMANO - IDH')          |  2,918,000.00 |      1.00 |
