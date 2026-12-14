# Busca da lei de diárias — Macedônia e Fernandópolis

## Formulário de busca
```
<form class="publish-form" role="search">
							<div class="publish-search-alert" id="publishSearchAlert" role="alert" aria-live="assertive" hidden></div>
							<div class="publish-search-grid">
								<div class="publish-search-field publish-search-site">
									<label for="publishSiteId">Município</label>
									<select id="publishSiteId" name="siteId" class="search-field" data-placeholder="Selecione">
	<option selected="selected" value="">Selecione o município</option>
	<option value="4">Jornal do Interior</option>
	<option value="8">SP - Macedônia</option>
	<option value="2">SP - Prefeitura de Fernandópolis</option>
	<option value="3">SP - Prefeitura de Pedranópolis</option>
</select>								</div>
								<div class="publish-search-field">
									<label for="publishEntityId">Entidade</label>
									<select id="publishEntityId" name="entityId" class="search-field" data-placeholder="Selecione">
	<option selected="selected" value="">Todas as entidades</option>
	<option value="1">Câmara Municipal</option>
	<option value="2">CISARF</option>
	<option value="3">Executivo</option>
	<option value="4">IPREM</option>
	<option value="6">Jornal do Interior</option>
	<option value="7">Legislativo</option>
	<option value="8">Redação Interior</option>
	<option value="5">Serviço Municipal de Água e Esgoto</option>
</select>								</div>
								<div class="publish-search-field publish-search-keyword">
									<label for="publishKeyword">Palavras-chave</label>
									<input type="text" id="publishKeyword" name="keyword" class="search-field" placeholder="Ex.: licitação, contrato, edital" />								</div>
								<fieldset class="publish-date-fields">
									<legend>Data de publicação</legend>
									<input type="text" id="publishPublishDateIni" name="publishDateIni" class="search-field text-center" placeholder="De: dd/mm/aaaa" aria-label="Data inicial" />									<input type="text" id="publishPublishDateEnd" name="publishDateEnd" class="search-field text-center" placeholder="Até: dd/mm/aaaa" aria-label="Data final" />								</fieldset>
								<button type="button" onclick="loadSitePublish()" class="search-button">
									<i class="icon icon-search" aria-hidden="true"></i><span>Pesquisar</span>
								</button>
							</div>
						</form>
```
Opções achadas: [('8', 'SP - Macedônia'), ('2', 'SP - Prefeitura de Fernandópolis')]
ação=https://diariotransparente.com.br/publicacoes método=get campos=['siteId', 'entityId', 'keyword', 'publishDateIni', 'publishDateEnd']

### SP - Macedônia · “diárias” → HTTP 200, 0 edições

### SP - Macedônia · “diária prefeito” → HTTP 200, 0 edições

### SP - Macedônia · “concessão de diárias” → HTTP 200, 0 edições

### SP - Macedônia · “diárias agentes políticos” → HTTP 200, 0 edições

### SP - Prefeitura de Fernandópolis · “diárias” → HTTP 200, 0 edições

### SP - Prefeitura de Fernandópolis · “diária prefeito” → HTTP 200, 0 edições

### SP - Prefeitura de Fernandópolis · “concessão de diárias” → HTTP 200, 0 edições

### SP - Prefeitura de Fernandópolis · “diárias agentes políticos” → HTTP 200, 0 edições

## Lendo 0 edições

## https://www.camaramacedonia.sp.gov.br/legislacao → 200
- /busca/busca-materia/
- /legislacao/detalhe/268/ato-da-mesa-n-01-de-20-de-junho-de-2025/
- /legislacao/detalhe/270/decreto-legislativo-n-022025-fica-declarada-perda-de-mandado-de-vereador/
- /legislacao/detalhe/271/resolucao-n-022025/
- /legislacao/detalhe/272/decreto-legislativo-n-042025-fica-declarada-perda-de-mandado-de-vereador/
- /legislacao/detalhe/273/resolucao-042025/
- /legislacao/detalhe/274/resolucao-052025/
- /legislacao/detalhe/286/portaria-152025/
- /legislacao/detalhe/287/portaria-012026-dispoe-sobre-nomeacao-para-cargo-em-comissao-e-da-outras-providencias/
- /legislacao/detalhe/288/publicadminglobalarquploadsfilespublicac3a7c3a3o20de20subsidio20e20salariopdfpublica/
- /legislacao/detalhe/289/portaria-022026-concede-ferias-a-servidor-e-da-outras-providencias/
- /legislacao/detalhe/290/portaria-032026-concede-ferias-a-servidor-e-da-outras-providencias/
- /legislacao/detalhe/291/portaria-042026-concede-ferias-a-servidor-e-da-outras-providencias/
- /legislacao/detalhe/292/portaria-052026-concede-ferias-a-servidor-e-da-outras-providencias/
- /legislacao/detalhe/293/portaria-062026-concede-ferias-a-servidor-e-da-outras-providencias/
- /legislacao/detalhe/294/portaria-072026-estabelece-ponto-facultativo/
- /legislacao/detalhe/295/constitui-as-comissoes-permanentes-de-2026/
- /legislacao/detalhe/296/fica-suspenso-o-expediente-administrativo-e-atendimento-presencial-ao-publico-no-dia-11082026-em-virtude-de-realizacao-de-servicos-de-detetizacao-no-predio-da-camara-municipal/
- /legislacao/detalhe/297/portaria-112026-estabelece-ponto-facultativo-no-dia-26-e-28-do-102026/
- /legislacao/detalhe/298/decreto-legislativo-n-1212026-declara-perda-e-cassacao-do-mandato-do-vereador-anderson-luiz-ventura-da-silva/
- /legislacao/detalhe/299/resolucao-n-012026/
- /site/css/normalize.css
- /site2/css/normalize.css
- https://www.camaramacedonia.sp.gov.br/legislacao
- https://www.camaramacedonia.sp.gov.br/legislativo

## https://www.camaramacedonia.sp.gov.br/leis → 200
- /site/css/normalize.css
- /site2/css/normalize.css
- https://www.camaramacedonia.sp.gov.br/legislacao
- https://www.camaramacedonia.sp.gov.br/legislativo

## https://www.camaramacedonia.sp.gov.br/ → 200
- /camara/detalhe-departamento/1/legislativa/
- /noticia/342/38-sessao-ordinaria-da-15-legislatura/
- /noticia/343/38-sessao-ordinaria-da-15-legislatura/
- /noticia/345/18-sessao-extraordinaria-da-15-legislatura/
- /noticia/346/39-sessao-ordinaria-da-15-legislatura/
- /noticia/347/19-sessao-extraordinaria-da-15-legislatura-14122026/
- /site2/css/normalize.css
- https://www.camaramacedonia.sp.gov.br/legislacao
- https://www.camaramacedonia.sp.gov.br/legislacao/detalhe/294/portaria-072026-estabelece-ponto-facultativo
- https://www.camaramacedonia.sp.gov.br/legislacao/detalhe/295/constitui-as-comissoes-permanentes-de-2026
- https://www.camaramacedonia.sp.gov.br/legislacao/detalhe/296/fica-suspenso-o-expediente-administrativo-e-atendimento-presencial-ao-publico-no-dia-11082026-em-virtude-de-realizacao-de-servicos-de-detetizacao-no-predio-da-camara-municipal
- https://www.camaramacedonia.sp.gov.br/legislacao/detalhe/297/portaria-112026-estabelece-ponto-facultativo-no-dia-26-e-28-do-102026
- https://www.camaramacedonia.sp.gov.br/legislacao/detalhe/298/decreto-legislativo-n-1212026-declara-perda-e-cassacao-do-mandato-do-vereador-anderson-luiz-ventura-da-silva
- https://www.camaramacedonia.sp.gov.br/legislacao/detalhe/299/resolucao-n-012026
- https://www.camaramacedonia.sp.gov.br/legislativo
- https://www.camaramacedonia.sp.gov.br/licitacao/detalhe/2/nos-termos-do-art26-da-lei-866693-ratifico-a-dispensa-de-licitacao-n-012021-para-contratacao-da-empresa-terezinha-de-fatima-ruas-me-cnpj-024340210001-40-para-prestacao-dos-servicos-de-manutencao-do-sistema-de-sonorizacao-do-plenario-da-camara-municipal-de-macedonia-cujo-o-va
- https://www.camaramacedonia.sp.gov.br/noticia/339/34-sessao-ordinaria-da-15-legislatura
- https://www.camaramacedonia.sp.gov.br/noticia/340/35-sessao-ordinaria-da-15-legislatura
- https://www.camaramacedonia.sp.gov.br/noticia/341/36-sessao-ordinaria-da-15-legislatura
- https://www.camaramacedonia.sp.gov.br/noticia/342/38-sessao-ordinaria-da-15-legislatura
- https://www.camaramacedonia.sp.gov.br/noticia/345/18-sessao-extraordinaria-da-15-legislatura
- https://www.camaramacedonia.sp.gov.br/noticia/346/39-sessao-ordinaria-da-15-legislatura