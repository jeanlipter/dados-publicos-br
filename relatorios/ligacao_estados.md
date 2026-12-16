# Ligação emenda PIX → pagamento das prefeituras, por estado


## AM — 5 arquivos
- empenhos_2023.csv.gz · colunas: ['idUnidadeGestora', 'nomeUnidadeGestora', 'cnpjCnpjCredor', 'nomCredor', 'desFonteRecurso', 'codFonteRecurso', 'complementoFonteRecurso', 'vlEmpenho'] · fonte: ['desFonteRecurso', 'codFonteRecurso', 'complementoFonteRecurso']
  - desFonteRecurso: 68 valores; exemplos ['RECURSOS NÃO VINCULADOS DE IMPOSTOS', 'OUTROS RECURSOS NÃO VINCULADOS', 'TRANSFERÊNCIAS FUNDO A FUNDO DE RECURSOS DO SUS PROVENIENTES DO GOVERNO FEDERAL - BLOCO DE MANUTENÇÃO DAS AÇÕES E SERVIÇOS PÚBLICOS DE SAÚDE', 'TRANSFERÊNCIAS DO FUNDEB - IMPOSTOS E TRANSFERÊNCIAS DE IMPOSTOS', 'TRANSFERÊNCIA DE RECURSOS DO FUNDO NACIONAL DE ASSISTÊNCIA SOCIAL - FNAS']; com emenda/706: {'TRANSFERÊNCIA ESPECIAL DA UNIÃO': np.int64(245), 'TRANSFERÊNCIA ESPECIAL DOS ESTADOS [ATUALIZAÇÃO DA PORTARIA Nº 925 DE 08/07/2021]': np.int64(91)}
  - codFonteRecurso: 119 valores; exemplos ['1500', '1501', '1600', '1540', '1660']; com emenda/706: {'1706': np.int64(233), '2706': np.int64(12)}
  - complementoFonteRecurso: 196 valores; exemplos ['(não informado)', '0.0', '500.0', '100.0', '1500.0']; com emenda/706: {'706.0': np.int64(20)}

## CE — 16 arquivos
- pagamentos_2023_p0.csv.gz · colunas: ['municipio', 'credor_id', 'credor', 'codigo_fonte', 'codigo_funcao', 'empenhado', 'pago'] · fonte: ['codigo_fonte']
  - codigo_fonte: 76 valores; exemplos ['500000000', '500100200', '500100100', '600000000', '660000000']; com emenda/706: {'706000000': np.int64(130)}

## PB — 4 arquivos
- pagamentos_2023.csv.gz · colunas: ['municipio', 'descricao_unidade_gestora', 'cpf_cnpj', 'nome_credor', 'codigo_fonte_recurso', 'empenhado', 'pago'] · fonte: ['codigo_fonte_recurso']
  - codigo_fonte_recurso: 65 valores; exemplos ['500', '600', '660', '540', '550']; com emenda/706: {'706': np.int64(395)}

## PE — 4 arquivos
- pagamentos_2023.csv.gz · colunas: ['CODIGO_MUNICIPIO', 'NOMEUNIDADEGESTORA', 'CPF_CNPJ', 'FORNECEDOR', 'FONTERECURSO', 'VALOREMPENHADO', 'VALORPAGO'] · fonte: ['FONTERECURSO']
  - FONTERECURSO: 121 valores; exemplos ['Recursos não Vinculados de Impostos', 'Outros Recursos não Vinculados', 'Transferências Fundo a Fundo de Recursos do SUS provenientes do Governo Federal - Bloco de Manutenção das Ações e Serviços Públicos de Saúde', 'Transferência de Recursos do Fundo Nacional de Assistência Social - FNAS', 'Transferências do FUNDEB - Impostos e Transferências de Impostos']; com emenda/706: {'Transferência Especial da União': np.int64(784), 'Transferência Especial dos Estados': np.int64(23), 'TRANSFERÊNCIA ESPECIAL DA UNIÃO': np.int64(3)}

## PR — 4 arquivos
- pagamentos_2023.csv.gz · colunas: ['ibge', 'municipio', 'entidade', 'credor_id', 'credor', 'fonte', 'empenhado', 'pago'] · fonte: ['fonte']
  - fonte: 6971 valores; exemplos ['000   Recursos Ordinários (Livres) 000   Recursos Ordinários (Livres) Recursos Ordinários (Livres) 01 Recursos Ordinário', '001   Recursos do Tesouro (Descentralizados) 001   Recursos do Tesouro (Descentralizados) Recursos do Tesouro (Descentra', '494   Bloco de Custeio das Ações e Serviços Públicos de Saúde 494   Bloco de Custeio das Ações e Serviços Públicos de Sa', '303   Saúde – Receitas Vinculadas (E.C. 29/00 – 15%) 303   Saúde - Receitas Vinculadas (EC 29/00 - 15%) Saúde - Receitas', '000   Recursos Ordinários (Livres) 000   Recursos Ordinários (Livres) - Exercício Corrente Recursos Ordinários (Livres) ']; com emenda/706: {'1018  Emendas Individuais Impositivas – transferência com finalidade definida – (Inciso II do Art. 166-A da E.C. 105/201': np.int64(2240), '1016  Emendas Individuais Impositivas – transferência especial – (Inciso I do Art. 166-A da E.C. 105/2019) 1016  Emendas': np.int64(445), '1017  Emendas de Bancadas (Art. 166, § 12 E.C. 100/2019) 1017  Emendas de Bancadas (Art. 166, § 12 E.C. 100/2019) Emenda': np.int64(251), '494   Bloco de Custeio das Ações e Serviços Públicos de Saúde 99494 Emendas Individuais (§ 13, art. 166 da CF) - Bloco d': np.int64(116), '494   Bloco de Custeio das Ações e Serviços Públicos de Saúde 4494  BLOCO CUSTEIO SAÚDE - EMENDAS INDIVIDUAIS Bloco de C': np.int64(111), '495   Atenção Básica 490   Atenção básica - Emendas Individuais (§13, art. 166 da CF) e com finalidade definida - Inciso': np.int64(110), '1011  Transferências de Outros Programas 11494 EMENDA PARLAMENTAR BLOCO DE CUSTEIO DAS AÇOES E SERVIÇOS PUBLICOS DE SAUD': np.int64(109), '494   Bloco de Custeio das Ações e Serviços Públicos de Saúde 5494  CEF CTA 624.027-6 - CUSTEIO SAÚDE - EMENDAS PARLAMEN': np.int64(95)}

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

Nomes que não casaram (pagaram mas não aparecem recebendo): 18 → ['BURITIZAL', 'FERNANDO PRESTES', 'FLORINEA', 'GALIA', 'GARCA', 'JERIQUARA', 'JULIO MESQUITA', 'NEVES PAULISTA', 'NHANDEARA', 'PALMARES PAULISTA', 'PARAISO', 'PAULINIA', 'PIRANGI', 'POTIM', 'RIVERSUL']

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

Nomes que não casaram (pagaram mas não aparecem recebendo): 19 → ['ALMAS', 'AUTARQUIA DE MANUTENCAO E LIMPEZA URBANA DO RECIFE', 'AUTARQUIA DE URBANIZACAO DO RECIFE', 'BOA VISTA', 'CAPIBARIBE', 'CARRO', 'COROA GRANDE', 'EGITO', 'GOITA', 'GUARARAPES', 'ITAENGA', 'ITAMARACA', 'LERIO', 'MATA', 'NORTE']

Maior dinheiro de emenda PIX ainda não pago:

| mun                  |      recebido |         pago |   ainda_nao_pago |
|:---------------------|--------------:|-------------:|-----------------:|
| SAO CAETANO          | 42,752,109.05 |   533,227.44 |    42,218,881.61 |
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

# PB — emenda PIX recebida × paga com a fonte de emenda

Fonte usada: “^\s*706”

|   ano |   cidades_receberam |   cidades_pagaram |       recebido |           pago |
|------:|--------------------:|------------------:|---------------:|---------------:|
|  2023 |              202.00 |             83.00 | 259,768,905.00 |  51,482,312.96 |
|  2024 |              206.00 |            165.00 | 207,753,122.00 | 172,897,498.01 |
|  2025 |              202.00 |            157.00 | 211,198,942.35 | 127,914,292.46 |
|  2026 |              189.00 |            180.00 | 195,119,890.05 | 177,345,712.97 |

Nomes que não casaram (pagaram mas não aparecem recebendo): 2 → ['(NAO INFORMADO)', 'SAO DOMINGOS']

Maior dinheiro de emenda PIX ainda não pago:

| mun                    |      recebido |         pago |   ainda_nao_pago |
|:-----------------------|--------------:|-------------:|-----------------:|
| SAO JOSE DO SABUGI     | 15,983,015.00 | 1,835,278.21 |    14,147,736.79 |
| JACARAU                | 12,175,579.00 |   513,613.97 |    11,661,965.03 |
| RIACHAO DO BACAMARTE   | 10,052,111.00 | 2,309,755.38 |     7,742,355.62 |
| LAGOA SECA             | 11,405,000.00 | 4,116,966.68 |     7,288,033.32 |
| SAO BENTO              |  8,905,250.00 | 1,906,073.27 |     6,999,176.73 |
| CAMPINA GRANDE         | 10,147,842.00 | 3,448,622.34 |     6,699,219.66 |
| ZABELE                 |  6,991,960.00 |   704,950.06 |     6,287,009.94 |
| GUARABIRA              | 10,166,655.00 | 4,413,159.28 |     5,753,495.72 |
| POCINHOS               | 13,823,876.14 | 8,079,203.31 |     5,744,672.83 |
| CRUZ DO ESPIRITO SANTO |  4,971,500.00 |         0.00 |     4,971,500.00 |

Quem mais recebeu dinheiro de emenda das prefeituras:

|                                                                           |          pago |   cidades |
|:--------------------------------------------------------------------------|--------------:|----------:|
| ('14206183000100', 'MAC CONSTRUTORA EIRELI')                              | 27,793,279.33 |      6.00 |
| ('25165699000170', 'CLPT CONSTRUTORA EIRELI - EPP')                       |  7,928,065.53 |      2.00 |
| ('40988463000128', 'PARAIBA CONSTRUCAO E LOCACAO LTDA')                   |  6,311,311.14 |      2.00 |
| ('44459047000193', 'ANCORA CONSTRUTORA LTDA')                             |  6,013,654.76 |      7.00 |
| ('40393297000117', 'JP CONSTRUCOES E SERVICOS EIRELI')                    |  5,906,042.39 |      1.00 |
| ('38347487000156', 'CONORTE CONSTRUTORA NORDESTE LTDA')                   |  4,458,907.38 |      3.00 |
| ('10641065000170', 'NIEMAIA CONSTRUCOES LTDA - ME')                       |  4,113,772.22 |      1.00 |
| ('14148901000130', 'M H F DE FREITAS EIRELI')                             |  4,018,944.12 |      1.00 |
| ('03278968000172', 'MAXICASA COMERCIO CONSTRUCOES E SERVICOS LTDA. - ME') |  3,771,866.78 |      1.00 |
| ('05052764000144', 'CONSTRUTORA GURGEL SOARES LTDA')                      |  3,342,723.98 |      2.00 |
| ('32666677000150', 'D2R3 SERVICOS DE CONSTRUCAO CIVIL EIRELI')            |  3,010,707.20 |      3.00 |
| ('32666677000150', 'D2R3 SERVICOS DE CONSTRUCAO CIVIL LTDA')              |  3,005,661.46 |      3.00 |

# PR — emenda PIX recebida × paga com a fonte de emenda

Fonte usada: “^\s*1016\b”

|   ano |   cidades_receberam |   cidades_pagaram |       recebido |           pago |
|------:|--------------------:|------------------:|---------------:|---------------:|
|  2023 |              364.00 |            262.00 | 508,789,894.00 | 175,607,338.49 |
|  2024 |              344.00 |            323.00 | 377,582,158.00 | 356,508,685.33 |
|  2025 |              287.00 |            289.00 | 300,719,539.89 | 180,638,042.61 |
|  2026 |              241.00 |            293.00 | 199,139,672.15 | 149,351,352.90 |

Nomes que não casaram (pagaram mas não aparecem recebendo): 4 → ['ARAUCARIA', 'MUNHOZ DE MELLO', 'PARANAPOEMA', 'VITORINO']

Maior dinheiro de emenda PIX ainda não pago:

| mun                  |      recebido |          pago |   ainda_nao_pago |
|:---------------------|--------------:|--------------:|-----------------:|
| LONDRINA             | 21,570,000.00 |          0.00 |    21,570,000.00 |
| CURITIBA             | 20,658,337.00 |    857,399.93 |    19,800,937.07 |
| MARINGA              | 15,720,155.00 | -1,959,630.72 |    17,679,785.72 |
| BITURUNA             | 28,228,663.00 | 14,755,136.50 |    13,473,526.50 |
| SARANDI              | 14,758,000.00 |  2,107,405.08 |    12,650,594.92 |
| PEROLA D OESTE       | 14,095,000.00 |  3,983,273.46 |    10,111,726.54 |
| TOLEDO               | 14,629,618.00 |  5,323,018.05 |     9,306,599.95 |
| FOZ DO IGUACU        |  8,534,659.00 |    617,718.68 |     7,916,940.32 |
| BOM SUCESSO          |  8,003,630.00 |    200,000.00 |     7,803,630.00 |
| RIO BONITO DO IGUACU | 10,786,245.23 |  3,549,019.84 |     7,237,225.39 |

Quem mais recebeu dinheiro de emenda das prefeituras:

|                                                                                             |          pago |   cidades |
|:--------------------------------------------------------------------------------------------|--------------:|----------:|
| ('01382022000126', 'COMPASA DO BRASIL DISTRIBUIDORA DE DERIVADOS DE PETROLEO LTDA')         | 10,210,892.62 |      2.00 |
| ('03716753000196', 'ANDRE LUIZ LONGUINI - EPP')                                             |  7,958,903.64 |     11.00 |
| ('16514870000119', 'CONSTRUTORA LONGUINI LTDA - EPP')                                       |  7,815,348.67 |     15.00 |
| ('77299139000102', 'CONSTRUTORA SUDOESTE LTDA - ME')                                        |  6,949,820.29 |      1.00 |
| ('06353041000148', 'SISNOR - SISTEMA INTEGRADO DE SAUDE DO NORTE DO PARANA')                |  6,641,767.00 |      1.00 |
| ('67156943000260', 'SOTRAM CONSTRUTORA E TERRAPLENAGEM LTDA')                               |  6,621,106.67 |      9.00 |
| ('05326878000135', 'CLAUDINEI SOARES DA ROCHA & CIA LTDA - EPP')                            |  6,416,874.99 |      8.00 |
| ('00159291000165', 'PEDREIRA ITAIPU INDUSTRIA E COMERCIO DE BRITAS E ASFALTO LTDA - EPP')   |  6,262,570.34 |     10.00 |
| ('02322413000118', 'ASSOCIACAO INTERMUNICIPAL DE SAUDE DO CENTRO OESTE DO PARANA-ASSISCOP') |  5,821,116.83 |      2.00 |
| ('77744134000141', 'PEDREIRA SANTIAGO LTDA')                                                |  5,538,137.51 |      4.00 |
| ('95640322000101', 'CONSORCIO INT DE SAUDE DA COM DOS M DA REG DE C MOURAO')                |  5,536,417.40 |      5.00 |
| ('82570342000101', 'PAVILLUZZO PAVIMENTACAO LTDA - ME - ME')                                |  5,098,812.40 |      7.00 |

# AM — emenda PIX recebida × paga com a fonte de emenda

Fonte usada: “Transfer[eê]ncia Especial da Uni|\b706\b”

No Amazonas o Tribunal publica só o valor empenhado (reservado), não o pago.

|   ano |   cidades_receberam |   cidades_pagaram |       recebido |           pago |
|------:|--------------------:|------------------:|---------------:|---------------:|
|  2023 |               50.00 |             14.00 | 141,356,360.00 |  58,098,787.58 |
|  2024 |               50.00 |             28.00 | 156,960,730.00 | 134,992,595.58 |
|  2025 |               40.00 |             29.00 |  82,198,492.20 |  74,906,120.29 |
|  2026 |               26.00 |             20.00 |  60,381,776.99 | 158,473,316.32 |

Nomes que não casaram (pagaram mas não aparecem recebendo): 0 → []

Maior dinheiro de emenda PIX ainda não pago:

| mun                   |      recebido |         pago |   ainda_nao_pago |
|:----------------------|--------------:|-------------:|-----------------:|
| COARI                 | 77,450,455.99 |         0.00 |    77,450,455.99 |
| PARINTINS             | 34,004,830.00 | 6,459,580.35 |    27,545,249.65 |
| NHAMUNDA              | 14,339,682.00 |         0.00 |    14,339,682.00 |
| RIO PRETO DA EVA      | 11,526,325.00 |         0.00 |    11,526,325.00 |
| AUTAZES               | 13,387,512.08 | 1,938,098.85 |    11,449,413.23 |
| EIRUNEPE              | 12,251,162.00 | 2,373,190.80 |     9,877,971.20 |
| TONANTINS             | 12,381,000.00 | 4,774,859.58 |     7,606,140.42 |
| LABREA                |  8,400,000.00 | 1,547,482.00 |     6,852,518.00 |
| SAO PAULO DE OLIVENCA |  6,423,500.00 |         0.00 |     6,423,500.00 |
| IPIXUNA               |  6,976,000.00 |   999,991.72 |     5,976,008.28 |

Quem mais recebeu dinheiro de emenda das prefeituras:

|                                                                          |          pago |   cidades |
|:-------------------------------------------------------------------------|--------------:|----------:|
| ('22768840000131', 'CONSTRUTORA ETAM LTDA')                              | 25,457,444.77 |      1.00 |
| ('34410550000109', 'LUC SERVICOS DE CONSTRUCAO LTDA')                    | 23,288,618.66 |      1.00 |
| ('4938566000110', 'NALE CONSTRUTORA LTDA')                               | 18,342,219.94 |      1.00 |
| ('26630045000133', 'FKR MEDICOS ASSOCIADOS')                             | 11,030,065.74 |      1.00 |
| ('23718609000104', 'INPAS - INSTITUTO DOS PROFISSIONAIS DA AREA DE SAU') | 10,067,725.00 |      1.00 |
| ('42043318000108', 'FL SHELF REPRESENTANTES COMERCIAIS E AGENTES DO CO') |  9,094,799.32 |      4.00 |
| ('15631381000184', 'HBT CONSTRUÇÕES LTDA- ME')                           |  6,613,022.36 |      1.00 |
| ('11334963000148', 'LM SOLUÇÕES MÉDICAS LTDA')                           |  6,143,198.18 |      1.00 |
| ('41318843000118', 'RENATO LEITE DA SILVA LTDA')                         |  5,647,218.31 |      1.00 |
| ('36090153000114', 'J A SERVICOS MEDICOS LTDA')                          |  4,948,638.38 |      1.00 |
| ('46165180000162', 'BARRETO ICF CONSTRUCOES LTDA')                       |  4,858,691.60 |      1.00 |
| ('11371757000108', 'COMPRE BEM COMERCIO DE PRODUTOS FARMACEUTICOS LTDA') |  4,391,330.69 |      1.00 |

# CE — emenda PIX recebida × paga com a fonte de emenda

Fonte usada: “^\s*706”

|   ano |   cidades_receberam |   cidades_pagaram |       recebido |           pago |
|------:|--------------------:|------------------:|---------------:|---------------:|
|  2023 |              149.00 |             52.00 | 392,026,263.50 |  83,253,459.61 |
|  2024 |              138.00 |             85.00 | 348,559,485.00 | 296,419,300.03 |
|  2025 |              113.00 |             82.00 | 262,147,571.73 | 187,359,835.09 |
|  2026 |              104.00 |             92.00 | 245,985,311.92 | 180,099,055.42 |

Nomes que não casaram (pagaram mas não aparecem recebendo): 2 → ['ITAPAJE', 'MAURITI']

Maior dinheiro de emenda PIX ainda não pago:

| mun             |      recebido |          pago |   ainda_nao_pago |
|:----------------|--------------:|--------------:|-----------------:|
| PARAMBU         | 51,666,512.08 |          0.00 |    51,666,512.08 |
| QUITERIANOPOLIS | 29,710,418.00 |          0.00 |    29,710,418.00 |
| ASSARE          | 27,291,182.50 |    369,742.54 |    26,921,439.96 |
| PACAJUS         | 22,684,860.00 |  1,645,814.48 |    21,039,045.52 |
| NOVO ORIENTE    | 46,714,924.00 | 26,188,008.67 |    20,526,915.33 |
| CARIDADE        | 13,651,875.00 |          0.00 |    13,651,875.00 |
| JAGUARIBE       | 14,057,762.00 |    438,477.99 |    13,619,284.01 |
| ARATUBA         | 12,224,335.15 |          0.00 |    12,224,335.15 |
| ITATIRA         | 11,307,672.00 |          0.00 |    11,307,672.00 |
| PARAIPABA       | 26,648,725.00 | 15,342,669.23 |    11,306,055.77 |

Quem mais recebeu dinheiro de emenda das prefeituras:

|                                                                                    |          pago |   cidades |
|:-----------------------------------------------------------------------------------|--------------:|----------:|
| ('08562903000178', 'INSTITUTO EXCELENCIA DE GESTAO E OPERACIONALIZACAO-IE')        | 30,824,327.00 |      1.00 |
| ('05085438000133', 'K C EMPREENDIMENTOS IMOBILIARIOS LTDA')                        | 22,304,984.15 |      2.00 |
| ('04776677000177', 'Instituto Para Gestão em Saúde de Sobral-IGS')                 | 17,951,995.67 |      1.00 |
| ('29782496000184', 'INSTITUTO DE GERENCIAMENTO MEDICO IGM')                        | 10,821,462.38 |      1.00 |
| ('48204138000139', 'WHIPEC EMPRENDIMENTOS LTDA')                                   | 10,695,897.42 |      3.00 |
| ('13259179000148', 'URBANA LIMPEZA E MANUTENCAO VIARIA EIRELI')                    | 10,392,925.38 |      1.00 |
| ('07609365000167', 'ASSOCIACAO DE PROTECAO E ASSISTENCIA A MATERNIDADE E INFANCI') | 10,091,657.53 |      1.00 |
| ('72432727000159', 'CONSTRAM - CONSTRUÇÕES E ALUGUEL DE MAQUINAS LTDA')            |  9,580,490.44 |      2.00 |
| ('07818313000109', 'SANTA CASA MISERICORDIA DE SOBRAL')                            |  8,421,212.00 |      1.00 |
| ('14026525000100', 'J L EMPREENDIMENTOS E CONSTRUCOES LTDA')                       |  7,779,941.76 |      1.00 |
| ('72432727000159', 'CONSTRAM - CONSTRUÇÕES E ALUGUEL DE MÁQUINAS LTDA.')           |  7,314,961.25 |      1.00 |
| ('42340181000145', 'GTM ENGENHARIA LTDA')                                          |  6,943,745.50 |      4.00 |
