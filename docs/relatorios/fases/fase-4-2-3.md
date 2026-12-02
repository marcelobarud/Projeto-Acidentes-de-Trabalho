# Fase 4.2.3 — Representação anatômica interativa

**Estado:** encerrada tecnicamente após aprovação manual do usuário do resultado atual do relatório.

## Escopo e decisão visual

O usuário manteve a geometria anatômica original e retirou a aparência tridimensional dos requisitos desta fase. Não houve reconstrução do manequim. A página única `Visão geral`, o menu, os filtros, os gráficos, os cartões HTML, o modelo semântico e os denominadores homologados foram preservados. A Fase 4.2.4 não foi iniciada.

Após avaliar manualmente o PBIP salvo, o usuário fez ajustes diretamente no relatório e informou que o resultado atual está correto. Esse aceite geral é a evidência de aprovação visual e funcional final reportada pelo usuário. Não foi fornecida uma lista detalhada dos testes que ele executou; por isso, não se atribui a esse aceite a confirmação individual de seleção múltipla, persistência após reabertura ou de qualquer cenário específico não explicitado.

## Implementação e integridade analítica

O visual anatômico mantém uma única identidade `grupo_anatomico` para a mesma região nas vistas anterior e posterior, sem inferir lateralidade. A escala de cor permanece vinculada aos dados de elegibilidade. A legenda cromática não apresenta título; conserva seus valores de referência.

A tooltip foi simplificada para região anatômica, registros de CAT e percentual de participação no total do contexto. A quantidade é fornecida como valor numérico para evitar a dupla formatação identificada como causa provável da leitura anterior de `175` para Mãos. A participação usa o denominador contextual homologado e preserva filtros externos. A medida de participação entre elegíveis permanece no modelo semântico, embora não seja mostrada na tooltip.

Os cartões HTML foram ampliados estruturalmente pelo Codex: títulos 16 → 20 px, valores 38 → 46 px, textos complementares 14 → 18 px e estado vazio 16 → 20 px. O padding vertical foi reduzido de 12 para 8 px, mantendo 18 px horizontal, dimensões dos cartões, paleta e expressões de negócio. Durante a homologação, o usuário também realizou ajustes diretamente no relatório; não se presume que esses valores implementados pelo Codex descrevam cada detalhe visual da versão final salva.

## Validação técnica executada pelo Codex

- **Regressão automatizada:** 95 testes executados: 94 aprovados e 1 ignorado.
- **Estrutura do PBIP:** 46 arquivos JSON/PBIR foram analisados e parseados sem erros.
- **Tooltip e identidade anatômica:** 2 testes estruturais verificaram o uso de contagem numérica sem pré-formatação, campos necessários, ausência do percentual entre elegíveis na tooltip, legenda sem título e identidade compartilhada entre vistas.
- **Snapshot local:** `configurar_powerbi.py --verificar` confirmou configuração válida e 624.852 registros. O caminho físico do snapshot permanece local e fora do versionamento.
- **Reconciliação independente:** o script Python contou cada registro uma vez por grupo, sem somar vistas ou lados. No recorte jan–set/2026, 624.843 = 525.062 elegíveis + 99.781 fora da silhueta. Em Doença, 17.605 = 7.767 elegíveis + 9.838 fora, com Mãos + Doença = 589. Para CNAE 8610, 56.402 = 48.694 elegíveis + 7.708 fora; Mãos = 23.464. A tabela completa por grupo e contexto está em [referência independente das tooltips](../../dados/referencia-tooltips-fase-4-2-3.md).
- **Desktop:** em interação anterior da fase, o Codex observou a seleção de Mãos, o cruzamento com outros visuais, a limpeza da seleção, a equivalência da região nas vistas anterior/posterior e o contexto Mãos + Doença. A revisão manual final e os ajustes posteriores foram feitos pelo usuário; não se repetiram ciclos extensos de automação da interface.

## Homologação reportada pelo usuário e limites

O usuário homologou manualmente a versão atual salva e informou que o resultado está correto após seus próprios ajustes no relatório. Esse resultado foi registrado como aprovação manual do estado final, sem inventariar ações individuais que não foram descritas.

A aprovação não fornece evidência separada para seleção múltipla, persistência da versão final após salvar e reabrir, atualização após os últimos ajustes manuais, ou inspeção sistemática de cada região bilateral. Essas ações ficam registradas como não confirmadas individualmente, sem impedir o encerramento técnico autorizado pelo usuário. Não há alegação de validação de acessibilidade formal ou benchmark de desempenho.

## Revisão e governança documental

A revisão independente confirmou a preservação dos 16 contornos e das 11 relações principais; identificou que o Desktop transferiu os relacionamentos para arquivo próprio e acrescentou um relacionamento automático de data e opções de tratamento de acesso a dados. Essas opções pertencem à versão salva e aprovada pelo usuário, mas seus efeitos em cenários de erro não foram individualmente homologados. O valor local do parâmetro é substituído por texto vazio somente no conteúdo versionado; em um novo checkout, configure o snapshot por `python scripts/configurar_powerbi.py`. O PBIP com o parâmetro sanitizado não foi reaberto no Desktop. O Gitleaks sobre o conteúdo preparado para o commit não encontrou vazamentos. Dados locais, experimentos e a captura recortada ficam fora da entrega versionada. A exportação documental ocorre após o commit, pela política do projeto.

## Metodologia permanente de homologação

O Codex implementa as alterações e executa as validações técnicas, estruturais, analíticas e automatizadas pertinentes. A maioria dos testes visuais e interativos no Power BI Desktop é realizada manualmente pelo usuário. Cada relatório deve distinguir quem executou cada verificação, registrar exatamente os cenários reportados e não transformar uma aprovação geral em confirmação individual de interações não especificadas.

## Próximas fases

A Fase 4.2.4 não foi iniciada. A Fase 4.2.5 continua futura e não foi iniciada. Nenhuma fase seguinte é iniciada automaticamente por este encerramento.

## Referências

- [Referência independente das tooltips](../../dados/referencia-tooltips-fase-4-2-3.md).
- [Plano diretor visual e de homologação](../../governanca/plano-diretor-visual.md).
- [Diretrizes de design](../../../DESIGN.md).
- [Documentação central do projeto](../../projeto.md).
- [Relatório da Fase 4.2.2](fase-4-2-2.md).
