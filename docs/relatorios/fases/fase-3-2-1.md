# Fase 3.2.1 — Atualização e homologação complementar

**Estado: homologação técnica concluída para os contextos descritos.** Os testes que dependem dos componentes visuais futuros permanecem reservados à Fase 4.2.

## Diagnóstico do parâmetro

O parâmetro `CaminhoPublicacaoCAT` do PBIP principal estava vazio. A consulta M interrompe a atualização quando isso ocorre. A fase 3.2 validou o modelo numa cópia temporária, onde o parâmetro foi preenchido; o commit daquela fase não modificou `expressions.tmdl` no projeto principal. Portanto, o resultado na cópia não estabeleceu persistência para o projeto utilizado pelo usuário. Não há evidência de que o cálculo DAX tenha causado o erro ou que o Desktop tenha apagado um valor anteriormente salvo no PBIP principal.

O manifesto ativo identifica o snapshot `snapshot-cc577a9d48b9fb090f0d2e7b` da política provisória B, com 624.852 registros. A seleção fixa um único snapshot para todas as tabelas; a publicação e os dez CSVs foram validados contra o contrato dimensional, incluindo hashes e integridade referencial.

Foi criado `scripts/configurar_powerbi.py` para validar o snapshot, guardar a seleção local ignorada e restaurar o literal do parâmetro no PBIP com o Desktop fechado. O valor pessoal permanece como alteração local em arquivo rastreado e não deve ser incluído no commit. A seleção não avança automaticamente com o ponteiro de publicação. A configuração e a recuperação após checkout estão descritas no [procedimento do modelo](../../arquitetura/modelo-dimensional-cat-2026.md#atualizar-em-outro-computador).

O usuário informou que preencheu o parâmetro e atualizou o PBIP principal com sucesso. Na sessão principal foram confirmados os totais DAX e o projeto foi salvo e fechado. Com o Desktop fechado, o configurador reconheceu o parâmetro e gravou a seleção local; `--verificar` validou o par e o snapshot. O mesmo PBIP principal foi reaberto com os dados e uma segunda atualização completa foi executada no motor da sessão do Desktop por TMSL, concluída em 13,57 s. Após ela, as contagens obrigatórias, os filtros de referência, o contexto combinado e as 47 medidas foram consultados sem erro. O filtro inicial da página continuou com janeiro a setembro de 2026.

O Desktop reserializou arquivos locais do PBIP, transferiu relacionamentos para arquivo próprio e criou tabelas automáticas de data. Essas alterações foram preservadas localmente, fora do commit. A revisão detectou que `Ano` e `MesNumero` haviam sido definidos para soma automática; o estado local foi corrigido para `none` com o Desktop fechado, e o projeto reabriu com essa definição. A presença da hierarquia automática e da reserialização local deve ser considerada antes de futuras alterações ou commits no PBIP.

## Medidas e reconciliação

Na cópia isolada, as 47 medidas executaram em consulta DAX. Python independente reproduziu a composição B: 624.852 registros, 525.070 elegíveis e 99.782 não elegíveis. Ocorrência jan–set: 624.843, 525.062 e 99.781; outubro parcial: 9, 8 e 1; emissão jan–set: 624.653. Os filtros de referência também foram reconciliados.

Para Mãos e Pés com CNAE 8610 e sexo Feminino, ambos os métodos retornaram 21.874 registros, denominador geral 42.844 e elegível 37.161; participações de 51,05% e 58,86%. As medidas removem todos os filtros de `DimAnatomia` dos denominadores, inclusive filtros anatômicos deliberados, preservando os demais filtros. O motor não identifica por si só se o filtro anatômico veio de um segmentador ou de uma seleção no visual; esse comportamento deve ser examinado na Fase 4.2.

Sexo útil soma 585.907 registros; 37.856 estão em Não Informado e 1.089 em Indeterminado. O indicador de óbito registra 2.699 com Sim e 622.153 com Não; são registros de CAT, não óbitos únicos. As contagens de CNAE, CBO, faixa etária, natureza e agente também coincidiram com Python. O preenchimento de sexo por competência nominal caiu de cerca de 99,8% entre janeiro e maio para 94,12% em agosto e 56,03% em setembro. A disponibilidade deve ser considerada antes de interpretar mudanças de perfil.

Os primeiros lugares de CNAE, CBO, natureza, agente e anatomia foram comparados com agregados independentes. O ranking CNAE com filtro externo de 8610 e 4711 retornou as posições 1 e 2 esperadas. A classificação é densa; um Top N por posição pode incluir mais de N categorias em caso de empate. A hierarquia e interações dependem dos visuais futuros. O [catálogo](../../arquitetura/catalogo-medidas-cat-2026.md) discrimina os contextos e inclui checklist da Fase 4.2.

O acumulado de ocorrência foi 624.843 até setembro e 624.852 até outubro. Outubro parcial e a seleção descontínua jan+mar não tiveram comparação anterior; novembro sem registros retornou vazio. A média de jan–set foi 69.427. As duas expressões de comparação e média mantêm explicitamente jan–set/2026 como janela aprovada. A data máxima observada, os limites do calendário e as competências disponíveis não definem automaticamente cobertura homologada. Uma futura janela de cobertura centralizada em metadado próprio deve ser adotada somente com atualização controlada e autorização correspondente.

## Desempenho e revisão

O refresh da cópia isolada levou 16,4 s. Consultas foram repetidas cinco vezes na mesma sessão, com cache normal não limpo; a maioria dos tempos observados após aquecimento ficou na ordem de 4–14 ms, com um outlier de 2,17 s em consulta geral. São tempos locais de cliente e motor, não benchmark controlado. Não foram necessárias mudanças de arquitetura nem otimizações sem evidência.

A revisão independente identificou e encaminhou correções no mecanismo local de configuração e na descrição da reconciliação de rankings. As interações da silhueta, seleção múltipla e limpeza, filtragem cruzada, dois denominadores, rankings com filtros externos e em hierarquia, cartões, vistas frontal e dorsal e ausência de dupla contagem bilateral ficam reservadas à Fase 4.2.

Os 91 testes executados tiveram 90 aprovações e um ignorado por limitação de links simbólicos no Windows. Os 13 testes novos exercitam o configurador, com simulação do processo Desktop e do validador dimensional; a execução real do configurador e sua verificação também foram concluídas no projeto principal. O Gitleaks não encontrou segredos nos arquivos alterados e no histórico examinado.
