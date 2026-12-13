# APIs dos TCEs — rotas


## RJ https://dados.tcerj.tc.br/api/v1/openapi.json (200)
- GET /api/v1/prestacao_contas_estado — Prestação de Contas · params ['csv', 'jsonfull']
- GET /api/v1/compras_diretas_estado — Compras Diretas Geral: SIGA · params ['inicio', 'limite', 'csv', 'jsonfull']
- GET /api/v1/compras_covid_estado — Compras Diretas Covid: Deliberação 313 · params ['inicio', 'limite', 'csv', 'jsonfull']
- GET /api/v1/contratos_estado — Contratos Estado: SIGA · params ['inicio', 'limite', 'csv', 'jsonfull']
- GET /api/v1/convenios_estado — Convenios Estado · params ['csv', 'jsonfull']
- GET /api/v1/obras_paralisadas_estado — Obras Paralisadas · params ['inicio', 'limite', 'csv', 'jsonfull']
- GET /api/v1/situacao_funcional_estado — Situação Funcional do Estado · params ['inicio', 'limite', 'csv', 'jsonfull']
- GET /api/v1/prestacao_contas_municipio — Prestacao Contas Municipio · params ['csv', 'jsonfull']
- GET /api/v1/compras_diretas_municipio — Compras Diretas Municipio · params ['ano', 'municipio', 'inicio', 'limite', 'tipo_fornecedor', 'csv', 'jsonfull']
- GET /api/v1/compras_covid_municipio — Compras Covid Municipio · params ['ano', 'inicio', 'limite', 'municipio', 'csv', 'jsonfull']
- GET /api/v1/concessoes_publicas — Concessoes Publicas · params ['csv', 'jsonfull']
- GET /api/v1/contratos_municipio — Contratos Municipio · params ['ano', 'inicio', 'limite', 'municipio', 'csv', 'jsonfull']
- GET /api/v1/convenios_municipio — Convenios Municipio · params ['csv', 'jsonfull']
- GET /api/v1/licitacoes — Licitacoes · params ['ano', 'inicio', 'limite', 'municipio', 'csv', 'jsonfull']
- GET /api/v1/situacao_funcional — Situacao Funcional · params ['ano', 'inicio', 'limite', 'municipio', 'csv', 'jsonfull']
- GET /api/v1/obras_paralisadas — Obras Paralisadas Municipio · params ['ano', 'csv', 'jsonfull']
- GET /api/v1/gastos_com_pessoal — Gastos Com Pessoal · params ['csv', 'jsonfull']
- GET /api/v1/despesas_educacao — Despesas com Educação dos Municípios · params ['csv', 'jsonfull']
- GET /api/v1/indicadores_educacao — Indicadores da Educação dos Municípios · params ['csv', 'jsonfull']
- GET /api/v1/despesas_saude — Despesas de Saúde dos Municípios · params ['csv', 'jsonfull']
- GET /api/v1/indicadores_saude — Indicadores da Saúde dos Municípios · params ['csv', 'jsonfull']
- GET /api/v1/penalidades_ressarcimento_municipio — Referente aos Débitos e Multas dos Entes Municipais · params ['tipo', 'csv', 'jsonfull']
- GET /api/v1/penalidades_ressarcimento_estado — Referente aos Débitos e Multas dos Entes Estaduais · params ['tipo', 'csv', 'jsonfull']
- GET /api/v1/receitas_municipio — Receitas Municipio · params ['ano', 'inicio', 'limite', 'municipio', 'csv', 'jsonfull']
- GET /api/v1/receita_despesa — Receita Despesa · params ['ano', 'inicio', 'limite', 'municipio', 'csv', 'jsonfull']
- GET /api/v1/receitas_estado — Receitas Estado · params ['ano', 'inicio', 'limite', 'csv', 'jsonfull']
- GET /api/v1/empenho_estado — Empenho Estado · params ['ano', 'inicio', 'limite', 'csv', 'jsonfull']
- GET /api/v1/dotacao_estado — Dotacao Estado · params ['ano', 'inicio', 'limite', 'csv', 'jsonfull']
- GET /api/v1/dotacao_municipio — Dotacao Municipio · params ['ano', 'inicio', 'limite', 'municipio', 'csv', 'jsonfull']
- GET /api/v1/empenho_municipio — Empenho Municipio · params ['ano', 'inicio', 'limite', 'municipio', 'csv', 'jsonfull']
- GET /api/v1/licitante_perdedor_municipio — Licitante Perdedor Municipio · params ['ano', 'inicio', 'limite', 'municipio', 'csv', 'jsonfull']
- GET /api/v1/licitante_vencedor_municipio — Licitante Vencedor Municipio · params ['ano', 'inicio', 'limite', 'municipio', 'csv', 'jsonfull']
- GET /api/v1/pagamento_convenio_tce — Pagamento Convenio Tce · params ['ano', 'inicio', 'limite', 'csv', 'jsonfull']
- GET /api/v1/despesa_total_tce — Despesa Total Tce · params ['ano', 'inicio', 'limite', 'csv', 'jsonfull']
- GET /api/v1/diaria_complementar_tce — Diaria Complementar Tce · params ['inicio', 'limite', 'csv', 'jsonfull']
- GET /api/v1/terceirizados_tce — Terceirizados Tce · params ['inicio', 'limite', 'csv', 'jsonfull']
- GET /api/v1/cargos_efetivos_tce — Cargos Efetivos Tce · params ['inicio', 'limite', 'csv', 'jsonfull']
- GET /api/v1/estagiarios_tce — Estagiarios Tce · params ['inicio', 'limite', 'csv', 'jsonfull']
- GET /api/v1/contrato_estadual — Contratos Estado: SIGFIS · params ['ano', 'tp_contrato', 'inicio', 'limite', 'csv', 'jsonfull']
- GET /api/v1/duodecimo_tce — Duodecimo Tce · params ['ano', 'inicio', 'limite', 'csv', 'jsonfull']
- GET /api/v1/obras_tce — Obras Tce · params ['inicio', 'limite', 'csv', 'jsonfull']

## RJ2 https://dados.tcerj.tc.br/openapi.json: ERRO JSONDecodeError Expecting value: line 1 column 1 (char 0)

## RN https://apidadosabertos.tce.rn.gov.br/swagger/v1/swagger.json: ERRO JSONDecodeError Expecting value: line 1 column 1 (char 0)

## RN2 https://apidadosabertos.tce.rn.gov.br/swagger/docs/v1 (200)
- GET /api/InformacoesBasicasApi/JurisdicionadosTCE/{formato} — Relação dos Jurisdicionados + Tribunal de Contas · params ['formato']
- GET /api/InformacoesBasicasApi/GrupoUnidadeJurisdicionada/{formato} — Grupo Unidade Jurisdicionada · params ['formato']
- GET /api/BalancoOrcamentarioApi/Despesa/{formato}/{AnoReferencia}/{BimestreReferencia}/{IdentificadorUnidade} — Anexo 01 - Balanço Orçamentário - Despesa · params ['formato', 'AnoReferencia', 'BimestreReferencia', 'IdentificadorUnidade']
- GET /api/BalancoOrcamentarioApi/Receita/{formato}/{AnoReferencia}/{BimestreReferencia}/{IdentificadorUnidade} — Anexo 01 - Balanço Orçamentário - Receita · params ['formato', 'AnoReferencia', 'BimestreReferencia', 'IdentificadorUnidade']
- GET /api/ProcedimentosLicitatoriosApi/LicitacaoPublica/{formato}/{identificadorUnidade}/{datainicio}/{datafim} — Anexo 38 - Procedimentos Licitatórios - Licitação Pública · params ['formato', 'identificadorUnidade', 'datainicio', 'datafim']
- GET /api/ProcedimentosLicitatoriosApi/DispensaDeLicitacao/{formato}/{identificadorUnidade}/{datainicio}/{datafim} — Anexo 38 - Procedimentos Licitatórios - Dispensa Licitação · params ['formato', 'identificadorUnidade', 'datainicio', 'datafim']
- GET /api/ProcedimentosLicitatoriosApi/ParticipantesDeLicitacao/{formato}/{idLoteParticipanteClassificado} — Anexo 38 - Procedimentos Licitatórios - Participantes Licitações Públicas · params ['formato', 'idLoteParticipanteClassificado']
- GET /api/EmpenhosLiquidacoesPagamentosApi/Empenhos/{formato}/{anoReferencia}/{identificadorUnidade} — Anexo 14 - Empenhos, Liquidações e Pagamentos - Consulta Empenhos · params ['formato', 'anoReferencia', 'identificadorUnidade']
- GET /api/EmpenhosLiquidacoesPagamentosApi/Liquidacoes/{formato}/{classificacaoInstitucional}/{dataEmpenho}/{numeroEmpenho}/{identificadorUnidade} — Anexo 14 - Empenhos, Liquidações e Pagamentos - Consulta Liquidações · params ['formato', 'classificacaoInstitucional', 'dataEmpenho', 'numeroEmpenho', 'identificadorUnidade']
- GET /api/EmpenhosLiquidacoesPagamentosApi/Pagamentos/{formato}/{classificacaoInstitucional}/{dataEmpenho}/{numeroEmpenho}/{dataLiquidacao}/{numeroLiquidacao}/{identificadorUnidade} — Anexo 14 - Empenhos, Liquidações e Pagamentos - Consulta Pagamentos · params ['formato', 'classificacaoInstitucional', 'dataEmpenho', 'numeroEmpenho', 'dataLiquidacao', 'numeroLiquidacao', 'identificadorUnidade']
- GET /api/ContratosApi/Contratos/{formato}/{identificadorUnidade}/{considerarHierarquia} — Anexo 13 - Contratos · params ['formato', 'identificadorUnidade', 'considerarHierarquia']

## MA https://tce-api.apps.tcema.tc.br/v3/api-docs: ERRO JSONDecodeError Expecting value: line 1 column 1 (char 0)

## MA2 https://tce-api.apps.tcema.tc.br/v2/api-docs: ERRO JSONDecodeError Expecting value: line 1 column 1 (char 0)
