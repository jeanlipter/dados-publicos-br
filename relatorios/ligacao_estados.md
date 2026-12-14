# Ligação emenda PIX → pagamento das prefeituras, por estado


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
|  2023 |              156.00 |             56.00 | 374,129,972.50 |  80,404,709.33 |
|  2024 |              148.00 |            103.00 | 351,158,816.00 | 299,455,978.32 |
|  2025 |              153.00 |              1.00 | 324,396,976.86 |     136,379.70 |
|  2026 |              141.00 |              1.00 | 304,773,804.36 |     988,101.56 |

Nomes que não casaram (pagaram mas não aparecem recebendo): 0 → []

Maior dinheiro de emenda PIX ainda não pago:

| mun          |      recebido |          pago |   ainda_nao_pago |
|:-------------|--------------:|--------------:|-----------------:|
| SAO CAETANO  | 42,752,109.05 |    533,227.44 |    42,218,881.61 |
| BOM JARDIM   | 45,647,520.09 |  8,312,468.69 |    37,335,051.40 |
| PAUDALHO     | 26,193,166.00 |          0.00 |    26,193,166.00 |
| SURUBIM      | 24,050,451.00 |  1,533,012.79 |    22,517,438.21 |
| JUCATI       | 18,872,322.91 |          0.00 |    18,872,322.91 |
| SANHARO      | 26,890,000.00 |  9,074,509.33 |    17,815,490.67 |
| BOM CONSELHO | 17,640,348.00 |          0.00 |    17,640,348.00 |
| IATI         | 16,085,159.00 |          0.00 |    16,085,159.00 |
| LAGOA GRANDE | 15,168,506.97 |          0.00 |    15,168,506.97 |
| BREJINHO     | 36,240,161.50 | 21,427,224.89 |    14,812,936.61 |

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

Fonte usada: “Transfer[eê]ncias? Especia[il]s? da Uni|Emendas? Parlamentares? Individua|\b(1|0)?706\b”

|   ano |   cidades_receberam |   cidades_pagaram |       recebido |         pago |
|------:|--------------------:|------------------:|---------------:|-------------:|
|  2023 |              364.00 |             14.00 | 508,789,894.00 | 5,216,916.09 |
|  2024 |              344.00 |             14.00 | 377,582,158.00 | 4,954,453.21 |
|  2025 |              287.00 |             17.00 | 300,719,539.89 | 8,857,823.30 |
|  2026 |              241.00 |             16.00 | 199,139,672.15 | 4,792,898.37 |

Nomes que não casaram (pagaram mas não aparecem recebendo): 1 → ['ARAUCARIA']

Maior dinheiro de emenda PIX ainda não pago:

| mun               |      recebido |       pago |   ainda_nao_pago |
|:------------------|--------------:|-----------:|-----------------:|
| BITURUNA          | 28,228,663.00 |       0.00 |    28,228,663.00 |
| LONDRINA          | 21,570,000.00 |       0.00 |    21,570,000.00 |
| CURITIBA          | 20,658,337.00 |       0.00 |    20,658,337.00 |
| MARINGA           | 15,720,155.00 |       0.00 |    15,720,155.00 |
| SARANDI           | 14,758,000.00 |  39,004.00 |    14,718,996.00 |
| GUARAPUAVA        | 14,550,000.00 |       0.00 |    14,550,000.00 |
| TOLEDO            | 14,629,618.00 | 164,323.12 |    14,465,294.88 |
| PEROLA D OESTE    | 14,095,000.00 |       0.00 |    14,095,000.00 |
| TAPEJARA          | 13,536,658.00 |       0.00 |    13,536,658.00 |
| FRANCISCO BELTRAO | 13,374,691.75 |       0.00 |    13,374,691.75 |

Quem mais recebeu dinheiro de emenda das prefeituras:

|                                                                                  |         pago |   cidades |
|:---------------------------------------------------------------------------------|-------------:|----------:|
| ('16699594000100', 'MUNDO CIRURGICO HOSPITALARES E ODONTOLOGICOS - EIRELI - ME') | 2,223,640.48 |      1.00 |
| ('76105543000135', 'MUNICIPIO DE SAO JOSE DOS PINHAIS')                          | 2,075,362.36 |      1.00 |
| ('37340810000105', 'TREVO PAVIMENTAÇÃO LTDA')                                    | 1,824,984.12 |      1.00 |
| ('03273207000128', 'CONSORCIO INTERGESTORES PARANA SAUDE')                       |   907,054.61 |      3.00 |
| ('26847096000111', 'CIRURGICA ITAMBE - EIRELI - ME')                             |   829,213.14 |      1.00 |
| ('19406928000107', 'MARCELO RICARDO FERREIRA - EIRELI')                          |   794,209.13 |      1.00 |
| ('21033845000153', 'CAROLLINE ZACARIAS SILVA 04239410975')                       |   760,122.85 |      1.00 |
| ('02786587000131', 'MARIA J. W. MODESTO - EPP')                                  |   609,635.22 |      1.00 |
| ('15512790000161', 'ENOQUE S CIOSAK - SERVICOS MEDICOS - ME')                    |   567,664.68 |      1.00 |
| ('95640322000101', 'CONSORCIO INT DE SAUDE DA COM DOS M DA REG DE C MOURAO')     |   527,100.23 |      1.00 |
| ('18161599000100', 'UBIMED DISTRIBUIDORA MEDICO HOSPITALAR - EIRELI - EPP')      |   522,514.29 |      1.00 |
| ('06076334000125', 'RUIS ALVES REPRESENTACOES COMERCIAIS LTDA - ME')             |   429,901.54 |      1.00 |
