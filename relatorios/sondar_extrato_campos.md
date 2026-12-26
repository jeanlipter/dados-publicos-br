# Extrato público da emenda PIX — campos

contas → 200; tipo list; chaves: ['agencia', 'agenciaDv', 'banco', 'conta', 'contaDv', 'executorCnpj', 'executorId', 'executorNome', 'id', 'nomeBanco', 'origem']
extrato → 200; chaves do topo: ['content', 'totalElements', 'currentPage', 'pageSize', 'depositantesBeneficiarios', 'mesesDisponiveis', 'saldo', 'tiposOperacao', 'totalPages']
chaves de cada lançamento: agencia, agenciaBeneficiario, agenciaDepositante, agenciaDv, banco, bancoBeneficiario, bancoDepositante, conta, contaBeneficiario, contaBeneficiarioDv, contaDepositante, contaDepositanteDv, contaDv, cpfCnpjBeneficiario, cpfCnpjDepositante, dataEvento, dataMovimento, descricao, descricaoOperacao, fonteDados, id, idLancamentoBb, inTransacao, nomeBeneficiario, nomeDepositante, nrInternoReferencia, nrReferencia, numeroDocumento, numeroIdentificador, origemTransacao, qtdSubLancamentos, saldoAposLancamento, tipoOperacao, tipoPessoaBeneficiario, tipoPessoaDepositante, valorLancamento
- descricaoOperacao: [('Transferncia enviada', 61), ('Transferncia recebida', 11), ('Transferência enviada', 9), ('Resgate Automtico', 6), ('TED Transf.Eletr.Disponivel', 4), ('Transferência recebida', 4), ('BB-APLIC C.PRZ-APL.AUT', 4), ('Resgate Automático', 1)]
- fonteDados: [('BB', 100)]
- tipoOperacao: [('D', 78), ('C', 22)]
- tipoPessoaBeneficiario: [('None', 100)]
- tipoPessoaDepositante: [('2', 74), ('0', 26)]
campos de favorecido (só o formato, sem valores): agenciaDepositante → [('9999', 74), ('9', 26)], bancoDepositante → [('9', 96), ('99', 4)], contaDepositante → [('99999', 70), ('9', 26), ('99999999', 4)], contaDepositanteDv → [('None', 100)], cpfCnpjBeneficiario → [('None', 100)], cpfCnpjDepositante → [('***99999999***', 74), ('9', 26)], nomeDepositante → [('***', 74), ('', 26)], numeroDocumento → [('999999999999999', 85), ('9999', 11), ('99999', 4)], tipoPessoaDepositante → [('9', 100)]
totalElements: 408
totalPages: 5

planos de ação na API de dados: 0-0/57827