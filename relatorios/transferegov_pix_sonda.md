# Transferegov — Transferências Especiais (emenda PIX): API pública

raiz → 200
```
{
    "swagger": "2.0",
    "info": {
        "description": "A modalidade de transfer\u00eancia especial foi concebida por meio da edi\u00e7\u00e3o da Emenda Constitucional n\u00ba 105, de 12 de dezembro de 2019 (EC n\u00ba 105, de 2019), a qual criou uma nova modalidade de transfer\u00eancia, exclusivamente para o repasse de recursos das emendas parlamentares individuais a Estados, Distrito Federal ou Munic\u00edpios. A Emenda Constitucional n\u00ba 105, de 12 de dezembro de 2019, incluiu na Constitui\u00e7\u00e3o Federal o <a href=\"https://www.planalto.gov.br/ccivil_03/constituicao/constituicao.htm#art166a\">art. 166-A</a>.\n\nA API oferece diversos operadores para filtrar e ordenar dados, conforme descrito na <a href=\"https://postgrest.org/en/v11/api.html#operators\"> documenta\u00e7\u00e3o oficial do PostgREST</a>. \u00c9 necess\u00e1rio especificar o operador correspondente no input do campo na requisi\u00e7\u00e3o. Por exemplo: Para um valor igual a 10, digita-se <i>eq.10</i>\n",
        "title": "API de dados abertos do m\u00f3dulo de Transfer\u00eancias Especiais do Transferegov",
        "version": "11.2.0"
    },
    "host": "api.transferegov.gestao.gov.br",
    "basePath": "/transferenciasespeciais/",
    "schemes": [
        "https"
    ],
    "consumes": [
        "application/json",
        "application/vnd.pgrst.object+json;nulls=stripped",
        "application/vnd.pgrst.object+json",
        "text/csv"
    ],
    "produces": [
        "application/json",
        "application/vnd.pgrst.object+json;nulls=stripped",
        "application/vnd.pgrst.object+json",
        "text/csv"
    ],
    "paths": {
        "/programa_especial": {
            "get": {
                "tags": [
                    "programa_especial"
                ],
                "summary": "Programa especial",
                "parameters": [
                    {
                        "$ref": "#/parameters/rowFilter.programa_especial.id_programa"
                    },
                    {
                        "$ref": "#/parameters/rowFilter.programa_especial.ano_programa"
                    },
                    {
                        "$ref": "#/parameters/rowFilter.programa_especial.modalidade_programa"
                    },
                    {
                        "$ref": "#/parameters/rowFilter.programa_especial.codigo_programa"
                    },
                    {
                        "$ref": "#/parameters/rowFilter.programa_especial.id_orgao_superior_programa"
                    },
                    {
                        "$ref": "#/parameters/rowFilter.programa_especial.sigla_orgao_superior_programa"
                    },
                    {
                        "$ref": "#/parameters/rowFilter.programa_especial.nome_orgao_superior_programa"
                    },
                    {
                        "$ref": "#/parameters/rowFilter.programa_especial.id_orgao_programa"
                    },
             
```
Tabelas: /programa_especial, /plano_acao_especial, /empenho_especial, /documento_habil_especial, /ordem_pagamento_ordem_bancaria_especial, /historico_pagamento_especial, /relatorio_gestao_especial, /relatorio_gestao_novo_especial, /meta_especial, /executor_especial, /plano_trabalho_especial, /finalidade_especial, /plano_trabalho_analise_especial, /orgao_analise_pendente_especial

## programa_especial → 200
```
[{"id_programa":3,"ano_programa":2020,"modalidade_programa":"ESPECIAL","codigo_programa":"0903","id_orgao_superior_programa":235876,"sigla_orgao_superior_programa":"ME","nome_orgao_superior_programa":"Ministério da Economia","id_orgao_programa":235876,"sigla_orgao_programa":"ME","nome_orgao_programa":"Ministério da Economia","id_unidade_gestora_programa":1,"documentos_origem_programa":"2020DF00001 - 2020DF00002","id_unidade_orcamentaria_responsavel_programa":73101,"data_inicio_ciencia_programa":null,"data_fim_ciencia_programa":null,"valor_necessidade_financeira_programa":621218088.00,"valor_total_disponibilizado_programa":621218088.00,"valor_impedido_programa":0.00,"valor_a_disponibilizar_programa":0.00,"valor_documentos_habeis_gerados_programa":621218088.00,"valor_obs_geradas_programa":621218088.00,"valor_disponibilidade_atual_programa":0.00}, 
 {"id_programa":5,"ano_programa":2021,"modalidade_programa":"ESPECIAL","codigo_programa":"09032021","id_orgao_superior_programa":235876,"sigla_orgao_superior_programa":"ME","nome_orgao_superior_programa":"Ministério da Economia","id_orgao_programa":235876,"sigla_orgao_programa":"ME","nome_orgao_programa":"Ministério da Economia","id_unidade_gestora_programa":1,"documentos_origem_programa":"2021DF00003 - 2021DF00004","id_unidade_orcamentaria_responsavel_programa":73101,"data_inicio_ciencia_programa":null,"data_fim_ciencia_programa":null,"valor_necessidade_financeira_programa":1978445447.00,"valor_total_disponibilizado_programa":1969840
```

## plano_acao_especial → 200
```
[{"id_plano_acao":3221,"codigo_plano_acao":"0903-003221","ano_plano_acao":2020,"modalidade_plano_acao":"Especial","situacao_plano_acao":"CIENTE","cnpj_beneficiario_plano_acao":"04218211000156","nome_beneficiario_plano_acao":"MUNICIPIO DE PAU D:ARCO DO PIAUI","uf_beneficiario_plano_acao":"PI","codigo_banco_plano_acao":"001","codigo_situacao_dado_bancario_plano_acao":4,"nome_banco_plano_acao":"Banco do Brasil","numero_agencia_plano_acao":1428,"dv_agencia_plano_acao":"1","numero_conta_plano_acao":34782,"dv_conta_plano_acao":"5","nome_parlamentar_emenda_plano_acao":"Iracema Portella","ano_emenda_parlamentar_plano_acao":"2020","codigo_parlamentar_emenda_plano_acao":"2707","sequencial_emenda_parlamentar_plano_acao":6,"numero_emenda_parlamentar_plano_acao":"202027070006","codigo_emenda_parlamentar_formatado_plano_acao":"202027070006-Iracema Portella","codigo_descricao_areas_politicas_publicas_plano_acao":"10-Saúde / 302-Assistência Hospitalar e Ambulatorial , 15-Urbanismo / 451-Infraestrutura Urbana","descricao_programacao_orcamentaria_plano_acao":null,"motivo_impedimento_plano_acao":null,"valor_custeio_plano_acao":30000.00000000,"valor_investimento_plano_acao":80000.00000000,"id_programa":3}, 
 {"id_plano_acao":3206,"codigo_plano_acao":"0903-003206","ano_plano_acao":2020,"modalidade_plano_acao":"Especial","situacao_plano_acao":"CIENTE","cnpj_beneficiario_plano_acao":"01613360000121","nome_beneficiario_plano_acao":"MUNICIPIO DE DOUTOR RICARDO","uf_beneficiario_plano_acao":"RS","codi
```

## empenho_especial → 200
```
[{"id_empenho":26597,"id_minuta_empenho":"2023NME000022146","numero_empenho":"2023NE005276","situacao_empenho":4,"descricao_situacao_empenho":"Enviado","tipo_documento_empenho":1,"descricao_tipo_documento_empenho":"Empenho Original","status_processamento_empenho":"ENVIADA","ug_responsavel_empenho":170860,"ug_emitente_empenho":170860,"descricao_ug_emitente_empenho":"COORD. ANALISE E INF TRANS FIN INTERGOV/STN","fonte_recurso_empenho":"1000000000","plano_interno_empenho":"T.ESPECIAIS","ptres_empenho":219081,"grupo_natureza_despesa_empenho":"4","natureza_despesa_empenho":"444041","subitem_empenho":"19","categoria_despesa_empenho":"INVESTIMENTO","modalidade_despesa_empenho":40,"cnpj_beneficiario_empenho":"24772113000173","nome_beneficiario_empenho":"MUNICIPIO DE RIBEIRAO CASCALHEIRA","uf_beneficiario_empenho":"MT","numero_ro_empenho":"2023RO005312","data_emissao_empenho":"2023-07-05","prioridade_desbloqueio_empenho":1258991,"valor_empenho":250000.00000000,"id_plano_acao":32926}, 
 {"id_empenho":24818,"id_minuta_empenho":"2023NME000020367","numero_empenho":"2023NE005292","situacao_empenho":4,"descricao_situacao_empenho":"Enviado","tipo_documento_empenho":1,"descricao_tipo_documento_empenho":"Empenho Original","status_processamento_empenho":"ENVIADA","ug_responsavel_empenho":170860,"ug_emitente_empenho":170860,"descricao_ug_emitente_empenho":"COORD. ANALISE E INF TRANS FIN INTERGOV/STN","fonte_recurso_empenho":"1000000000","plano_interno_empenho":"T.ESPECIAIS","ptres_empenho":21847
```

## documento_habil_especial → 200
```
[{"id_dh":23576,"id_minuta_documento_habil":"2021MDH00000640","numero_documento_habil":"2021TF002428","situacao_dh":3,"descricao_situacao_dh":"Enviado com Sucesso","tipo_documento_dh":"TF","ug_emitente_dh":170860,"descricao_ug_emitente_dh":"COORD. ANALISE E INF TRANS FIN INTERGOV/STN","data_vencimento_dh":"2021-07-30","data_emissao_dh":"2021-07-30","ug_pagadora_dh":170860,"descricao_ug_pagadora_dh":"COORD. ANALISE E INF TRANS FIN INTERGOV/STN","variacao_patrimonial_diminuta_dh":"352450300","passivo_transferencia_constitucional_legal_dh":"215250000","centro_custo_empenho":"STNTRCON","codigo_siorg_empenho":105930,"mes_referencia_empenho":"06","ano_referencia_empenho":2025,"ug_beneficiada_dh":170860,"descricao_ug_beneficiada_dh":"COORD. ANALISE E INF TRANS FIN INTERGOV/STN","valor_dh":3000000.00000000,"valor_rateio_dh":null,"id_empenho":10309}, 
 {"id_dh":23577,"id_minuta_documento_habil":"2021MDH00000641","numero_documento_habil":"2021TF002429","situacao_dh":3,"descricao_situacao_dh":"Enviado com Sucesso","tipo_documento_dh":"TF","ug_emitente_dh":170860,"descricao_ug_emitente_dh":"COORD. ANALISE E INF TRANS FIN INTERGOV/STN","data_vencimento_dh":"2021-07-30","data_emissao_dh":"2021-07-30","ug_pagadora_dh":170860,"descricao_ug_pagadora_dh":"COORD. ANALISE E INF TRANS FIN INTERGOV/STN","variacao_patrimonial_diminuta_dh":"352450300","passivo_transferencia_constitucional_legal_dh":"215250000","centro_custo_empenho":"STNTRCON","codigo_siorg_empenho":105930,"mes_referencia_empenho":"
```

## ordem_pagamento_ordem_bancaria_especial → 200
```
[{"id_op_ob":360,"data_emissao_op":"2020-06-26","numero_ordem_pagamento":"2020OP000118","vinculacao_op":405,"situacao_op":5,"descricao_situacao_op":"OB Enviada à instituição bancária para pagamento","data_situacao_op":"2020-06-26","data_emissao_ob":"2020-06-26","numero_ordem_bancaria":"2020OB800117","numero_ordem_lancamento":"2020NS006253","data_assinatura_ordenador_despesa_ob":"2020-06-26","data_assinatura_gestor_financeiro_ob":"2020-06-26","id_dh":21089}, 
 {"id_op_ob":951,"data_emissao_op":"2020-06-26","numero_ordem_pagamento":"2020OP000119","vinculacao_op":405,"situacao_op":5,"descricao_situacao_op":"OB Enviada à instituição bancária para pagamento","data_situacao_op":"2020-06-26","data_emissao_ob":"2020-06-26","numero_ordem_bancaria":"2020OB800118","numero_ordem_lancamento":"2020NS006254","data_assinatura_ordenador_despesa_ob":"2020-06-26","data_assinatura_gestor_financeiro_ob":"2020-06-26","id_dh":21090}]
```

## historico_pagamento_especial → 200
```
[{"id_historico_op_ob":1,"data_hora_historico_op":"2020-06-25T18:02:44.936444","historico_situacao_op":1,"descricao_historico_situacao_op":"Aguardando Envio para o SIAFI","id_op_ob":1}, 
 {"id_historico_op_ob":2,"data_hora_historico_op":"2020-06-25T18:10:00.046529","historico_situacao_op":3,"descricao_historico_situacao_op":"Aguardando assinaturas do ordenador de despesas e/ou gestor financeiro","id_op_ob":1}]
```

## relatorio_gestao_especial → 200
```
[{"id_relatorio_gestao":4541,"situacao_relatorio_gestao":"EM_ELABORACAO","parecer_relatorio_gestao":"documentos de obra em anadmento ","id_plano_acao":36104}, 
 {"id_relatorio_gestao":4814,"situacao_relatorio_gestao":"DISPONIBILIZADO","parecer_relatorio_gestao":"Implantação de Rede de Abastecimento de Água na localidade de Capão Rico - Santa Terezinha para o atendimento de 17 famílias.","id_plano_acao":20718}]
```

## relatorio_gestao_novo_especial → 200
```
[{"id_relatorio_gestao_novo":2497,"data_e_hora_relatorio_gestao_novo":"2024-12-23T10:47:09.829654","tipo_relatorio_gestao_novo":"Final","valor_executado_relatorio_gestao_novo":325098.88,"valor_pendente_relatorio_gestao_novo":0.00,"situacao_relatorio_gestao_novo":"DISPONIBILIZADO","id_plano_acao":4113}, 
 {"id_relatorio_gestao_novo":25197,"data_e_hora_relatorio_gestao_novo":"2026-06-30T22:43:10.118611","tipo_relatorio_gestao_novo":"Parcial","valor_executado_relatorio_gestao_novo":0.00,"valor_pendente_relatorio_gestao_novo":1397104.26,"situacao_relatorio_gestao_novo":"DISPONIBILIZADO","id_plano_acao":20124}]
```

## meta_especial → 200
```
[{"id_executor":215,"id_meta":293,"sequencial_meta":1,"nome_meta":"Meta 1","desc_meta":"SWHOS ARTITICOS \"ARRAIÁ MUNICIPAL\" 29 E 30 JUNHO DE 2024","un_medida_meta":"UN","qt_uniade_meta":2.00000000,"vl_custeio_emenda_especial_meta":100000.00000000,"vl_investimento_emenda_especial_meta":0.00000000,"vl_custeio_recursos_proprios_meta":0.00000000,"vl_investimento_recursos_proprios_meta":0.00000000,"vl_custeio_rendimento_meta":0.00000000,"vl_investimento_rendimento_meta":0.00000000,"vl_custeio_doacao_meta":0.00000000,"vl_investimento_doacao_meta":0.00000000,"qt_meses_meta":5}, 
 {"id_executor":6386,"id_meta":9406,"sequencial_meta":1,"nome_meta":"Meta 1","desc_meta":"Cobertura e/ou melhorias nas quadras esportivas da Escola Municipal de Ensino Fundamental Icaro.","un_medida_meta":"UN","qt_uniade_meta":1.00000000,"vl_custeio_emenda_especial_meta":0.00000000,"vl_investimento_emenda_especial_meta":200000.00000000,"vl_custeio_recursos_proprios_meta":0.00000000,"vl_investimento_recursos_proprios_meta":0.00000000,"vl_custeio_rendimento_meta":0.00000000,"vl_investimento_rendimento_meta":0.00000000,"vl_custeio_doacao_meta":0.00000000,"vl_investimento_doacao_meta":0.00000000,"qt_meses_meta":36}]
```

## executor_especial → 200
```
[{"id_plano_acao":38527,"id_executor":33566,"cnpj_executor":"01613028000167","nome_executor":"MUNICIPIO DE IRACEMA","objeto_executor":"RECUPERAÇÃO DE ESTRADAS VICINAIS ","vl_custeio_executor":0.00,"vl_investimento_executor":4350000.00,"ind_recursos_gerenciados_conta_especifica_executor":"Não","codigo_banco_executor":"001","nome_banco_executor":"Banco do Brasil","numero_agencia_executor":1036,"dv_agencia_executor":"7","nome_agencia_executor":"CARACARAI","numero_conta_executor":25369,"dv_conta_executor":"3","codigo_situacao_dado_bancario_executor":4,"descricao_situacao_dado_bancario_executor":"Conta Ativa"}, 
 {"id_plano_acao":71311,"id_executor":3339,"cnpj_executor":"08787012000110","nome_executor":"MUNICIPIO DE DUAS ESTRADAS","objeto_executor":"Reconstrução do Palacete Francisco Costa\n","vl_custeio_executor":0.00,"vl_investimento_executor":300000.00,"ind_recursos_gerenciados_conta_especifica_executor":"Não","codigo_banco_executor":"001","nome_banco_executor":"Banco do Brasil","numero_agencia_executor":2235,"dv_agencia_executor":"7","nome_agencia_executor":"LAGOA DE DENTRO","numero_conta_executor":15687,"dv_conta_executor":"6","codigo_situacao_dado_bancario_executor":4,"descricao_situacao_dado_bancario_executor":"Conta Ativa"}]
```

## plano_trabalho_especial → 200
```
[{"id_plano_trabalho":22708,"situacao_plano_trabalho":"CONCLUIDO_NT_TCU","ind_orcamento_proprio_plano_trabalho":"Sim","data_inicio_execucao_plano_trabalho":"2023-09-29T00:00:00","data_fim_execucao_plano_trabalho":"2025-09-29T00:00:00","prazo_execucao_meses_plano_trabalho":24,"id_plano_acao":34788,"classificacao_orcamentaria_pt":"O recurso ´proveniente da emenda 202326330017, foi alocada na SECRETARIA MUNICIPAL DE OBRAS E SERVIÇOS PÚBLICOS - 02.005.00.000.0000.0.000, com finalidade de Aquisição de Tubos em PEAD, para recuperação de pontes diversas na malha viária do município.","ind_justificativa_prorrogacao_atraso_pt":false,"ind_justificativa_prorrogacao_paralizacao_pt":false,"justificativa_prorrogacao_pt":""}, 
 {"id_plano_trabalho":24267,"situacao_plano_trabalho":"CONCLUIDO_NT_TCU","ind_orcamento_proprio_plano_trabalho":"Sim","data_inicio_execucao_plano_trabalho":"2024-06-25T00:00:00","data_fim_execucao_plano_trabalho":"2026-06-25T00:00:00","prazo_execucao_meses_plano_trabalho":24,"id_plano_acao":66850,"classificacao_orcamentaria_pt":"Orgão: 6 SECRETARIA MUNICIPAL DE SAÚDE\nUNIDADE: 001 FUNDO MUNICIPAL DE SAÚDE\nAÇÃO: 2525 INVESTIMENTO NA REDE DE SERVIÇO PÚBLICOS DE SAÚDE\nFUNCIONAL: 0010.0301.0219 SAÚDE GRATUITA, HUMANIZADA, LONGITUDINAL, INTEGRAL E COM GARANTIA DE ACESSO\nELEMENTO: 34.490.520.000.000.000 EQUIPAMENTOS DE MATERIAL PERMANENTE\nSUBELEMNTO: 34.490.524.200.000.000 MOBILIARIO EM GERAL \nVINCULO: 7063110 TRANSFERENCIA ESPECIAL INVESTIMENTOS-EMENDA INDIVIDUAL \n",
```

## finalidade_especial → 200
```
[{"id_executor":26861,"cd_area_politica_publica_tipo_pt":15,"area_politica_publica_tipo_pt":"Urbanismo","cd_area_politica_publica_pt":451,"area_politica_publica_pt":"Infraestrutura Urbana "}, 
 {"id_executor":26861,"cd_area_politica_publica_tipo_pt":15,"area_politica_publica_tipo_pt":"Urbanismo","cd_area_politica_publica_pt":452,"area_politica_publica_pt":"Serviços Urbanos"}]
```

## plano_trabalho_analise_especial → 200
```
[{"id_plano_trabalho_analise":5,"codigo_siorg_orgao_analise_pt":308800,"nome_orgao_analise_pt":"Ministério da Fazenda","situacao_planejamento_pt":"CONCLUIDO_NT_TCU","situacao_parecer_analise_pt":"Solicitar Complementação","texto_parecer_analise_pt":"Conforme normativos vigentes, o plano de trabalho está sendo devolvido ao recebedor para adequação, a fim de assegurar que o número de finalidades indicadas não exceda o de metas informadas, classificadas por função.                                                                                                           \nSolicitamos, assim, que as finalidades sejam devidamente ajustadas às metas estabelecidas e que o plano de trabalho seja reenviado para análise do órgão ou entidade setorial.\n \t\t\t\t\t\t\t\t\t\t\t\t\t\t\t\t\t\t\t\t\t\t\t\t\t\t\t\t\t\t\t\t\t\t\t\t\t\t\t\t \nEm caso de dúvidas, acesse os tutoriais por meio do endereço: https://www.gov.br/transferegov/pt-br/manuais/transferegov/especiais , ou entre em contato com a Central de Atendimento por: 08009789008 – segunda-feira a sexta-feira, das 8h00 às 18:00 ou pelo Portal de Serviços no link: https://portaldeservicos.gestao.gov.br.","situacao_analise_pt":"Concluída","data_analise_pt":"2025-01-24T23:09:56.445291","valor_reprovado_analise_pt":null,"id_plano_trabalho":22218}, 
 {"id_plano_trabalho_analise":6,"codigo_siorg_orgao_analise_pt":308800,"nome_orgao_analise_pt":"Ministério da Fazenda","situacao_planejamento_pt":"CONCLUIDO_NT_TCU","situacao_parecer_analise_pt":"
```

## orgao_analise_pendente_especial → 200
```
[{"id_analise_pendente":"42457-304","id_orgao_analise_pendente_pt":304,"nome_orgao_analise_pendente_pt":"Ministério da Saúde","id_plano_trabalho":42457}, 
 {"id_analise_pendente":"4119-72084","id_orgao_analise_pendente_pt":72084,"nome_orgao_analise_pendente_pt":"Ministério do Turismo","id_plano_trabalho":4119}]
```