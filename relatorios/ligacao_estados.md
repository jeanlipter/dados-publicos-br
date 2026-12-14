# Ligação emenda PIX → pagamento das prefeituras, por estado


## PB — 4 arquivos
- pagamentos_2023.csv.gz · colunas: ['municipio', 'descricao_unidade_gestora', 'cpf_cnpj', 'nome_credor', 'empenhado', 'pago'] · fonte: []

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
