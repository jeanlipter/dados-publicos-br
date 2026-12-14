# CE, PI, SC — sondagem

## CE swagger-initializer
```
window.onload = function() {
  //<editor-fold desc="Changeable Configuration Block">

  // the following lines will be replaced by docker/configurator, when it runs in a docker-container
  window.ui = SwaggerUIBundle({
    url: "./openapi_prod.yaml",
    dom_id: '#swagger-ui',
    deepLinking: true,
    presets: [
      SwaggerUIBundle.presets.apis,
      SwaggerUIStandalonePreset
    ],
    plugins: [
      SwaggerUIBundle.plugins.DownloadUrl
    ],
    layout: "StandaloneLayout",
    queryConfigEnabled: true
  });

  //</editor-fold>
};

```
spec https://api-dados-abertos.tce.ce.gov.br/sim/openapi_prod.yaml → 200 436,262
- GET /municipios · ['codigo_municipio', 'nome_municipio', 'codigo_municipio_ibge', 'codigo_municipio_geonames', '$format', '$count', '$start_index']
- GET /funcoes · ['codigo_funcao', 'nome_funcao', '$format', '$count', '$start_index']
- GET /tipos_unidades_administrativas · ['codigo_tipo_unidade_administrativa', 'nome_tipo_unidade_administrativa', '$format', '$count', '$start_index']
- GET /gestores · ['codigo_municipio', 'exercicio_orcamento', 'codigo_unidade_gestora', 'codigo_orgao', 'codigo_unidade_orcamentaria', 'data_referencia_doc', '$format', '$count', '$start_index']
- GET /orgaos · ['codigo_municipio', 'exercicio_orcamento', 'codigo_orgao', '$format', '$count', '$start_index']
- GET /unidades_orcamentarias · ['codigo_municipio', 'exercicio_orcamento', 'codigo_orgao', 'codigo_unidade_orcamentaria', '$format', '$count', '$start_index']
- GET /contas_bancarias_municipio · ['codigo_municipio', 'exercicio_orcamento', 'codigo_orgao', 'codigo_unidade_orcamentaria', '$format', '$count', '$start_index']
- GET /contas_extra_orcamentarias · ['codigo_municipio', 'exercicio_orcamento', '$format', '$count', '$start_index']
- GET /unidades_gestoras · ['codigo_municipio', 'exercicio_orcamento', 'codigo_unidade_gestora', 'codigo_orgao', 'codigo_unidade_orcamentaria', '$format', '$count', '$start_index']
- GET /ordenadores_despesas · ['codigo_municipio', 'exercicio_orcamento', 'codigo_unidade_gestora', 'codigo_orgao', 'codigo_unidade_orcamentaria', '$format', '$count', '$start_index']
- GET /empresas_estatais · ['codigo_municipio', 'exercicio_orcamento', '$format', '$count', '$start_index']
- GET /dados_orcamentos · ['codigo_municipio', 'exercicio_orcamento', '$format', '$count', '$start_index']
- GET /orcamento_receita · ['codigo_municipio', 'exercicio_orcamento', 'codigo_orgao', 'codigo_unidade_orcamentaria', '$format', '$count', '$start_index']
- GET /orcamento_despesa · ['codigo_municipio', 'exercicio_orcamento', 'codigo_orgao', 'codigo_unidade_orcamentaria', '$format', '$count', '$start_index']
- GET /orcamento_despesas_projetos_atividades · ['codigo_municipio', 'exercicio_orcamento', 'codigo_orgao', 'codigo_unidade_orcamentaria', '$format', '$count', '$start_index']
- GET /elementos_despesas_projetos_atividades · ['codigo_municipio', 'exercicio_orcamento', 'codigo_orgao', 'codigo_unidade_orcamentaria', '$format', '$count', '$start_index']
- GET /programas_governo · ['codigo_municipio', 'exercicio_orcamento', '$format', '$count', '$start_index']
- GET /balancetes_receitas_orcamentarias · ['codigo_municipio', 'exercicio_orcamento', 'codigo_orgao', 'codigo_unidade_orcamentaria', 'data_referencia_doc', '$format', '$count', '$start_index']
- GET /balancetes_despesas_orcamentarias · ['codigo_municipio', 'exercicio_orcamento', 'codigo_orgao', 'codigo_unidade_orcamentaria', 'data_referencia_doc', '$format', '$count', '$start_index']
- GET /balancetes_receitas_extra_orcamentarias · ['codigo_municipio', 'exercicio_orcamento', 'codigo_orgao', 'codigo_unidade_orcamentaria', 'data_referencia_doc', '$format', '$count', '$start_index']
- GET /balancetes_despesas_extra_orcamentarias · ['codigo_municipio', 'exercicio_orcamento', 'codigo_orgao', 'codigo_unidade_orcamentaria', 'data_referencia_doc', '$format', '$count', '$start_index']
- GET /balancetes_contabeis · ['codigo_municipio', 'exercicio_orcamento', 'codigo_unidade_gestora', 'codigo_orgao', 'codigo_unidade_orcamentaria', 'data_referencia_doc', '$format', '$count', '$start_index']
- GET /balencetes_contabeis_contas_bancarias · ['codigo_municipio', 'exercicio_orcamento', 'codigo_unidade_gestora', 'codigo_orgao', 'codigo_unidade_orcamentaria', 'data_referencia_doc', '$format', '$count', '$start_index']
- GET /balancetes_contabeis_receitas · ['codigo_municipio', 'exercicio_orcamento', 'codigo_unidade_gestora', 'codigo_orgao', 'codigo_unidade_orcamentaria', 'data_referencia_doc', '$format', '$count', '$start_index']
- GET /balancetes_contabeis_despesas · ['codigo_municipio', 'exercicio_orcamento', 'codigo_unidade_gestora', 'codigo_orgao', 'codigo_unidade_orcamentaria', 'data_referencia_doc', '$format', '$count', '$start_index']
- GET /taloes_receitas_orcamentarias · ['codigo_municipio', 'exercicio_orcamento', 'codigo_orgao', 'codigo_unidade_orcamentaria', 'data_referencia_doc', '$format', '$count', '$start_index']
- GET /anulacoes_taloes_receitas_orcamentarias · ['codigo_municipio', 'exercicio_orcamento', 'codigo_orgao', 'codigo_unidade_orcamentaria', 'data_referencia_doc', '$format', '$count', '$start_index']
- GET /taloes_receitas_extras_orcamentarias · ['codigo_municipio', 'exercicio_orcamento', 'codigo_orgao', 'codigo_unidade_orcamentaria', 'data_referencia_doc', '$format', '$count', '$start_index']
- GET /anulacoes_taloes_receitas_extras_orcamentarias · ['codigo_municipio', 'exercicio_orcamento', 'codigo_orgao', 'codigo_unidade_orcamentaria', 'data_referencia_doc', '$format', '$count', '$start_index']
- GET /processos_administrativos_contratacoes · ['codigo_municipio', 'data_inicio', 'data_fim', '$format', '$count', '$start_index']
- GET /publicacoes_processos_administrativos_contratacoes · ['codigo_municipio', 'data_inicio', 'data_fim', '$format', '$count', '$start_index']
- GET /tipos_responsaveis_contratacao · ['codigo_municipio', 'data_inicio', 'data_fim', '$format', '$count', '$start_index']
- GET /identificacao_responsaveis_contratacao · ['codigo_municipio', 'data_inicio', 'data_fim', '$format', '$count', '$start_index']
- GET /licitantes_fornecedores_bens_servicos · ['codigo_municipio', 'data_inicio', 'data_fim', '$format', '$count', '$start_index']
- GET /itens_compoem_bens_servicos · ['codigo_municipio', 'data_inicio', 'data_fim', '$format', '$count', '$start_index']
- GET /dotacoes_utilizadas_contratacoes · ['codigo_municipio', 'codigo_orgao', 'data_inicio', 'data_fim', 'codigo_unidade_orcamentaria', '$format', '$count', '$start_index']
- GET /contratos · ['codigo_municipio', 'data_inicio', 'data_fim', 'cpf_gestor_original', 'cpf_fiscal_contrato', '$format', '$count', '$start_index']
- GET /contratados · ['codigo_municipio', 'data_inicio', 'data_fim', '$format', '$count', '$start_index']
- GET /processos_administrativos_parcerias_osc · ['codigo_municipio', 'data_inicio', 'data_fim', '$format', '$count', '$start_index']
- GET /publicacoes_editais_processos_administrativos_parcerias_osc · ['codigo_municipio', 'data_inicio', 'data_fim', '$format', '$count', '$start_index']
- GET /comissoes_parcerias_osc · ['codigo_municipio', 'numero_portaria_extincao_osc', 'data_referencia_doc', '$format', '$count', '$start_index']
- GET /membros_comissoes_parcerias_osc · ['codigo_municipio', 'data_referencia_doc', '$format', '$count', '$start_index']
- GET /organizacoes_sociedade_civil_osc · ['codigo_municipio', 'data_inicio', 'data_fim', '$format', '$count', '$start_index']
- GET /dotacoes_utilizadas_parcerias_osc · ['codigo_municipio', 'data_inicio', 'data_fim', '$format', '$count', '$start_index']
- GET /parcerias_osc · ['codigo_municipio', 'data_inicio', 'data_fim', '$format', '$count', '$start_index']
- GET /aditivos_parcerias · ['codigo_municipio', 'data_inicio', 'data_fim', '$format', '$count', '$start_index']
- GET /abertura_creditos_adicionais · ['codigo_municipio', 'exercicio_orcamento', 'numero_abertura_credito_dia', 'codigo_orgao', 'codigo_unidade_orcamentaria', 'data_inicio', 'data_fim', '$format', '$count', '$start_index']
- GET /fontes_abertura_credito_anulacao_dotacao · ['codigo_municipio', 'exercicio_orcamento', 'codigo_orgao', 'codigo_unidade_orcamentaria', 'data_inicio', 'data_fim', '$format', '$count', '$start_index']
- GET /remanejamentos_transposicoes_transferencias_dotacoes · ['codigo_municipio', 'exercicio_orcamento', 'codigo_orgao', 'codigo_unidade_orcamentaria', '$format', '$count', '$start_index']
- GET /destinacao_remanejamentos_transposicoes_transferencias_dotacoes · ['codigo_municipio', 'exercicio_orcamento', 'codigo_orgao', 'codigo_unidade_orcamentaria', 'data_referencia_doc', '$format', '$count', '$start_index']
- GET /movimentacoes_fontes_recursos · ['codigo_municipio', 'exercicio_orcamento', 'codigo_orgao', 'codigo_unidade_orcamentaria', 'data_referencia_doc', '$format', '$count', '$start_index']
- GET /transferencias_federais_estaduais · ['codigo_municipio', 'data_referencia_doc', '$format', '$count', '$start_index']
- GET /diarias · ['codigo_municipio', 'exercicio_orcamento', 'codigo_orgao', 'codigo_unidade_orcamentaria', 'data_referencia_doc', '$format', '$count', '$start_index']
- GET /obras_municipais_servicos_engenharia · ['codigo_municipio', 'exercicio_orcamento', 'data_inicio', 'data_fim', '$format', '$count', '$start_index']
- GET /medicoes_obras_municipio · ['codigo_municipio', 'exercicio_orcamento', 'codigo_orgao', 'codigo_unidade_orcamentaria', 'data_referencia_doc', '$format', '$count', '$start_index']
- GET /status_obras_servico_engenharia · ['codigo_municipio', 'data_inicio', 'data_fim', '$format', '$count', '$start_index']
- GET /agentes_publicos_municipais · ['codigo_municipio', 'exercicio_orcamento', 'codigo_orgao', 'codigo_unidade_orcamentaria', 'data_referencia_doc', '$format', '$count', '$start_index']
- GET /desligamentos_agentes_publicos · ['codigo_municipio', 'exercicio_orcamento', 'codigo_orgao', 'codigo_unidade_orcamentaria', 'data_referencia_doc', '$format', '$count', '$start_index']
- GET /reingressos_agentes_publicos · ['codigo_municipio', 'exercicio_orcamento', 'codigo_orgao', 'codigo_unidade_orcamentaria', 'data_referencia_doc', '$format', '$count', '$start_index']
- GET /itens_remuneratorios · ['codigo_municipio', 'codigo_item', 'data_referencia_doc', '$format', '$count', '$start_index']
- GET /extincao_itens_remuneratorios · ['codigo_municipio', '$format', '$count', '$start_index']
- GET /concessao_itens_remuneratorios_agentes_publicos · ['codigo_municipio', 'exercicio_orcamento', 'codigo_orgao', 'codigo_unidade_orcamentaria', 'data_referencia_doc', '$format', '$count', '$start_index']
- GET /suspensao_itens_remuneratorios_agentes_publicos · ['codigo_municipio', 'exercicio_orcamento', 'codigo_orgao', 'codigo_unidade_orcamentaria', 'data_referencia_doc', '$format', '$count', '$start_index']
- GET /folhas_pagamentos · ['codigo_municipio', 'exercicio_orcamento', 'codigo_orgao', 'codigo_unidade_orcamentaria', 'data_referencia_doc', '$format', '$count', '$start_index']
- GET /agentes_publicos_folha · ['codigo_municipio', 'exercicio_orcamento', 'codigo_orgao', 'codigo_unidade_orcamentaria', 'data_referencia_doc', '$format', '$count', '$start_index']
- GET /comite_investimentos_rpps · ['codigo_municipio', 'cpf_gestor_ug', 'data_referencia_doc', '$format', '$count', '$start_index']
- GET /membros_comite_investimentos_rpps · ['codigo_municipio', 'cpf_gestor_ug', 'cpf_membro', 'data_referencia_doc', '$format', '$count', '$start_index']
- GET /investimentos_rpps · ['codigo_municipio', 'exercicio_orcamento', 'codigo_orgao', 'codigo_unidade_orcamentaria', '$format', '$count', '$start_index']
- GET /conselho_rpps · ['codigo_municipio', 'cpf_gestor_ug', '$format', '$count', '$start_index']
- GET /membros_conselho_rpps · ['codigo_municipio', 'cpf_gestor_ug', 'cpf_membro', 'data_referencia_doc', '$format', '$count', '$start_index']
- GET /legislacao_rpps · ['codigo_municipio', 'exercicio_orcamento', 'codigo_orgao', 'codigo_unidade_orcamentaria', '$format', '$count', '$start_index']
- GET /alocacao_recursos_rpps_a_partir_2024 · ['codigo_municipio', 'exercicio_orcamento', 'codigo_orgao', 'codigo_unidade_orcamentaria', '$format', '$count', '$start_index']
- GET /parcelamento_rpps · ['codigo_municipio', 'exercicio_orcamento', 'codigo_orgao', 'codigo_unidade_orcamentaria', 'data_referencia_doc', '$format', '$count', '$start_index']
- GET /acompanhamento_acordo_parcelamentos_rpps · ['codigo_municipio', 'exercicio_orcamento', 'codigo_orgao', 'codigo_unidade_orcamentaria', 'data_referencia_doc', '$format', '$count', '$start_index']
- GET /beneficio_segurado_rpps · ['codigo_municipio', 'exercicio_orcamento', 'codigo_orgao', 'codigo_unidade_orcamentaria', 'cpf_servidor', 'data_referencia_doc', '$format', '$count', '$start_index']
- GET /pensionistas · ['codigo_municipio', 'exercicio_orcamento', 'codigo_orgao', 'codigo_unidade_orcamentaria', 'cpf_servidor', 'cpf_ex_servidor', 'data_referencia_doc', '$format', '$count', '$start_index']
- GET /demonstrativo_informacoes_previdenciarias_repasses · ['codigo_municipio', 'exercicio_orcamento', 'codigo_orgao', 'codigo_unidade_orcamentaria', 'data_referencia_doc', '$format', '$count', '$start_index']
- GET /aportes_despesas_especificas_rpps · ['codigo_municipio', 'exercicio_orcamento', 'codigo_orgao', 'codigo_unidade_orcamentaria', 'data_referencia_doc', '$format', '$count', '$start_index']
- GET /bens_incorporados_patrimonio_municipio · ['codigo_municipio', 'data_inicio', 'data_fim', '$format', '$count', '$start_index']
- GET /controle_bens_unidades_orcamentarias · ['codigo_municipio', 'data_referencia_doc', 'exercicio_orcamento', 'codigo_orgao', 'codigo_unidade_orcamentaria', '$format', '$count', '$start_index']
- GET /ajuste_reavaliacao_patrimonial_desincorporacao_bem_municipio · ['codigo_municipio', 'data_referencia_doc', 'exercicio_orcamento', 'codigo_orgao', 'codigo_unidade_orcamentaria', '$format', '$count', '$start_index']
- GET /controle_bens_notas_empenhos · ['codigo_municipio', 'exercicio_orcamento', 'codigo_orgao', 'codigo_unidade_orcamentaria', 'data_referencia_doc', '$format', '$count', '$start_index']
- GET /contas_redutoras_bens_incorporados_patrimonio_municipio · ['codigo_municipio', 'data_referencia_doc', 'exercicio_orcamento', 'codigo_orgao', 'codigo_unidade_orcamentaria', '$format', '$count', '$start_index']
- GET /veiculos_municipais · ['codigo_municipio', 'data_referencia_doc', '$format', '$count', '$start_index']
- GET /veiculos_locados · ['codigo_municipio', 'data_referencia_doc', '$format', '$count', '$start_index']
- GET /veiculos_cedidos_terceiros · ['codigo_municipio', 'data_referencia_doc', '$format', '$count', '$start_index']
- GET /destinacao_veiculos · ['codigo_municipio', 'exercicio_orcamento', 'codigo_orgao', 'codigo_unidade_orcamentaria', 'data_referencia_doc', '$format', '$count', '$start_index']
- GET /baixa_destinacao_veiculos · ['codigo_municipio', 'exercicio_orcamento', 'codigo_orgao', 'codigo_unidade_orcamentaria', 'data_referencia_doc', '$format', '$count', '$start_index']
- GET /controle_abastecimento_veiculos · ['codigo_municipio', 'exercicio_orcamento', 'codigo_orgao', 'codigo_unidade_orcamentaria', 'data_referencia_doc', '$format', '$count', '$start_index']
- GET /controle_manutencao_veiculos · ['codigo_municipio', 'exercicio_orcamento', 'codigo_orgao', 'codigo_unidade_orcamentaria', 'data_referencia_doc', '$format', '$count', '$start_index']
- GET /notas_empenhos · ['codigo_municipio', 'exercicio_orcamento', 'codigo_orgao', 'codigo_unidade_orcamentaria', 'data_referencia_doc', '$format', '$count', '$start_index']
- GET /liquidacoes · ['codigo_municipio', 'exercicio_orcamento', 'codigo_orgao', 'codigo_unidade_orcamentaria', 'data_referencia_doc', '$format', '$count', '$start_index']
- GET /notas_fiscais · ['codigo_municipio', 'exercicio_orcamento', 'codigo_orgao', 'codigo_unidade_orcamentaria', 'data_referencia_doc', '$format', '$count', '$start_index']
- GET /itens_notas_fiscais · ['codigo_municipio', 'exercicio_orcamento', 'codigo_orgao', 'codigo_unidade_orcamentaria', '$format', '$count', '$start_index']
- GET /notas_pagamentos · ['codigo_municipio', 'exercicio_orcamento', 'codigo_orgao', 'codigo_unidade_orcamentaria', 'data_referencia_doc', '$format', '$count', '$start_index']
- GET /notas_pagamentos_folhas · ['codigo_municipio', 'exercicio_orcamento', 'codigo_orgao', 'codigo_unidade_orcamentaria', 'data_referencia_doc', '$format', '$count', '$start_index']
- GET /cheques_notas_pagamentos · ['codigo_municipio', 'exercicio_orcamento', 'codigo_orgao', 'codigo_unidade_orcamentaria', 'data_referencia_doc', '$format', '$count', '$start_index']
- GET /notas_anulacoes_empenhos · ['codigo_municipio', 'exercicio_orcamento', 'codigo_orgao', 'codigo_unidade_orcamentaria', 'data_referencia_doc', '$format', '$count', '$start_index']
- GET /estornos_transferencias_financeiras · ['codigo_municipio', 'data_inicio', 'data_fim', 'data_referencia_doc', '$format', '$count', '$start_index']
- GET /deducoes_notas_pagamentos · ['codigo_municipio', 'exercicio_orcamento', 'codigo_orgao', 'codigo_unidade_orcamentaria', '$format', '$count', '$start_index']
- GET /estornos_liquidacao · ['codigo_municipio', 'exercicio_orcamento', 'codigo_orgao', 'codigo_unidade_orcamentaria', 'data_referencia_doc', '$format', '$count', '$start_index']
- GET /estornos_pagamentos · ['codigo_municipio', 'exercicio_orcamento', 'codigo_orgao', 'codigo_unidade_orcamentaria', 'data_referencia_doc', '$format', '$count', '$start_index']
- GET /despesas_extra_orcamentarias · ['codigo_municipio', 'exercicio_orcamento', 'codigo_orgao', 'codigo_unidade_orcamentaria', 'data_referencia_doc', '$format', '$count', '$start_index']
- GET /estornos_despesas_extra_orcamentarias · ['codigo_municipio', 'exercicio_orcamento', 'codigo_orgao', 'codigo_unidade_orcamentaria', 'data_referencia_doc', '$format', '$count', '$start_index']
- GET /pagamentos_liquidacoes · ['codigo_municipio', 'exercicio_orcamento', 'codigo_orgao', 'codigo_unidade_orcamentaria', 'data_referencia_doc', '$format', '$count', '$start_index']

## PI https://www.tcepi.tc.br/portaldacidadania/dados-abertos → 200


## SC https://www.tcesc.tc.br/ → 403


## SC2 https://servicos.tcesc.tc.br/ → 403


## TO https://www.tceto.tc.br/ → 200
- https://fonts.googleapis.com/css?family=Open+Sans%3A300%2C400%2C500%2C600%2C700%2C800&#038;display=swap
- https://www.tceto.tc.br/comunicados/relacao-do-ementario-da-despesa-e-atualizada-para-o-exercicio-de-2024/
- https://www.tceto.tc.br/wp-json/
- https://www.tceto.tc.br/wp-json/oembed/1.0/embed?url=https%3A%2F%2Fwww.tceto.tc.br%2F
- https://www.tceto.tc.br/wp-json/oembed/1.0/embed?url=https%3A%2F%2Fwww.tceto.tc.br%2F&#038;format=xml
- https://www.tceto.tc.br/wp-json/wp/v2/pages/7

## MA https://www.tcema.tc.br/ → 200
- /tce-aprova-resolucao-sobre-politica-de-governanca-de-dados-e-protecao-de-dados-pessoais/
- https://tce-api.apps.tcema.tc.br/swagger-ui/index.html
- https://www.google.com/maps/dir/?api=1&amp;destination=Av.%20Carlos%20Cunha%2C%20S%2FN%2C%20Jaracaty%2C%20S%C3%A3o%20Lu%C3%ADs%20-%20MA%2C%2065076-820
