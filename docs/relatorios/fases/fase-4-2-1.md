# Fase 4.2.1 — Menu lateral funcional e iconografia

## Objetivo e situação

Esta fase implementou e homologou tecnicamente, no escopo aprovado, a consolidação do relatório ativo em uma única página derivada do laboratório do menu, renomeada `Visão geral`. As páginas experimentais anteriores foram retiradas do relatório ativo e permanecem no histórico Git e documental. A revisão independente posterior aos testes no Desktop não encontrou bloqueios para o encerramento técnico. Foco, contraste e avaliação estética permanecem ressalvas para acompanhamento; a identidade visual não está aprovada definitivamente.

## Direcionamento de consolidação aprovado

Manter no relatório ativo apenas a página do menu funcional, renomeá-la `Visão geral` e defini-la como página inicial. Remover do relatório ativo as páginas temporárias e propostas anteriores, preservando seu histórico no Git, nos relatórios e nas capturas documentais. Não reescrever o histórico do Git. Os destinos ainda não construídos devem ser visualmente identificados como indisponíveis e não devem apontar para páginas vazias. Não criar páginas vazias somente para sustentar navegação.

Os próximos componentes serão adicionados progressivamente a `Visão geral`. As páginas analíticas reais e a sincronização de filtros entre elas serão construídas e homologadas na Fase 4.3. Até lá, documentar que o filtro aplicado na página atual permanece local: o teste anterior mostrou que o destino não herdou a seleção, enquanto a página de origem a manteve após o retorno.

## Implementação encontrada

- A página `LAB · Menu funcional` (`lab_menu_funcional`) contém botões de ação, links de navegação de página e controles para os estados do menu.
- A prancha de iconografia mantém seis desenhos vetoriais próprios: visão geral, anatomia, tendência, detalhes, menu e filtros. O arquivo colorido de recurso SVG foi preservado no projeto, mas o Power BI Desktop removeu seu registro no relatório ao salvar; portanto, sua associação não é considerada ativa ou homologada. A versão consolidada foi aberta, atualizada e renderizada sem erro.
- Os bookmarks `Expandir menu LAB` e `Recolher menu LAB` controlam a visibilidade de visuais-alvo e declaram `suppressData: true`, evitando que a alternância de visibilidade aplique estado de dados como parte do bookmark.
- Há páginas de destino do próprio relatório, incluindo `Início` (identificada no botão como teste vazio), `LAB · Consolidada` e as propostas B e C. A página de retorno passou a se chamar `LAB · Destino de retorno experimental` e contém um controle para voltar ao laboratório.
- As definições examinadas têm evidência estrutural nos arquivos PBIR. Essa inspeção não prova, por si só, que todas as ações renderizam ou funcionam corretamente no Desktop.

## Evidência manual observada

| Caso | Resultado | Estado |
|---|---|---|
| Expandir e recolher o menu com `Doença` selecionada | A seleção, associada a 17.605 registros, permaneceu durante a alternância. | Testado manualmente |
| Navegar da origem com o filtro local ativo para o destino | O destino abriu sem receber a seleção local feita na origem. | Limitação observada |
| Retornar do destino à página de origem | A origem manteve a seleção `Doença` e seu contexto. | Testado manualmente |
| Navegar com o botão de destino selecionado em `Início`, B e C | Cada ação abriu a página correspondente. | Reteste manual confirmado |
| Navegar para `LAB · Consolidada` e fazer ida/volta experimental | As rotas foram observadas. | Testado manualmente |
| Exibir tooltip para o destino `LAB · Consolidada` | O tooltip apareceu visualmente. | Observado |
| Abrir o relatório consolidado no Power BI Desktop | Foi observada uma única página ativa, `Visão geral`; os cartões exibiram 624.843 registros, 84% de cobertura e 99.781 registros não elegíveis. | Observado manualmente |
| Alternar o menu com `Doença` selecionada | A seleção foi preservada durante recolhimento e expansão. | Testado manualmente |
| Salvar, fechar, reabrir e atualizar | O PBIP reabriu sem erro, a atualização completa terminou sem erro, os visuais renderizaram e o projeto foi salvo após a atualização. | Concluído; persistência observada |

O comportamento indica que a seleção do filtro é local à página: ela não é propagada ao destino. A seleção original permanece na página de origem quando se retorna. Os cliques aparentes que antes abriram `LAB · Consolidada` e C em lugar de `Início` e B decorreram da automação por coordenadas ter selecionado outro objeto. Com a ação correta selecionada, os retestes abriram os destinos esperados; não há defeito de rota confirmado por esses resultados. A navegação em outros estados e destinos ainda não foi coberta. Filtros fixos configurados na própria página de destino são independentes da seleção local da origem.

## Capturas e valores observados

As capturas do laboratório abaixo são evidências históricas e permanecem preservadas. Para a consolidação, foram feitas e revisadas duas capturas no Power BI Desktop, ambas a 40% de zoom, uma com o menu recolhido e outra expandido:

- [Menu recolhido histórico](../../design/capturas/menu-recolhido.png)
- [Menu expandido histórico](../../design/capturas/menu-expandido.png)
- [Navegação histórica](../../design/capturas/menu-navegacao.png)
- [Visão geral — menu recolhido](../../design/capturas/visao-geral-recolhido.png)
- [Visão geral — menu expandido](../../design/capturas/visao-geral-expandido.png)

### Reconciliação dos indicadores

A diferença foi reconciliada usando o snapshot local indicado no manifesto (`snapshot-cc577a9d48b9fb090f0d2e7b`). A tabela `FatoCAT` contém 624.852 linhas, e seu hash corresponde ao manifesto. A medida `Registros de CAT` é `COUNTROWS(FatoCAT)`. O filtro fixo da página usa `DimCalendario[AnoMes]` e seleciona janeiro a setembro de 2026. A contagem por `data_acidente` reproduz 624.843 registros nesse período e 9 registros com ocorrência em outubro parcial. Assim, 624.843 + 9 = 624.852.

A classificação anatômica também reconcilia: janeiro a setembro tem 525.062 elegíveis e 99.781 não elegíveis; outubro parcial tem 8 elegíveis e 1 não elegível. No conjunto integral, isso resulta em 525.070 elegíveis e 99.782 não elegíveis. A cobertura exibida como 84% é arredondada; a diferença entre o total integral e o cartão da página decorre de contextos de ocorrência distintos, não de alteração das regras ou deduplicação.

O estado consolidado foi salvo e o Power BI Desktop foi fechado. O PBIP foi reaberto sem erro; a atualização completa terminou sem erros, os visuais renderizaram e o projeto foi salvo após a atualização. A persistência foi confirmada nesse ciclo. A navegação aos destinos indisponíveis ainda apresenta limitações de legibilidade e o foco/acessibilidade não foram homologados integralmente.

## Verificações realizadas e não realizadas

**Verificado anteriormente:** inspeção estrutural das páginas de laboratório e bookmarks; expansão e recolhimento com o filtro `Doença` (17.605); navegação observada para destinos experimentais, incluindo ida e volta; destino sem herdar a seleção da origem e retorno mantendo a seleção local; tooltip de `LAB · Consolidada`; revisão independente do contraste do botão de retorno, remoção da duplicata visual 310 e `tabOrder` distintos; três capturas Desktop do laboratório a 40% com painéis recolhidos; reconciliação do snapshot e do recorte acima. A suíte `tests.test_exportar_documentos.py` concluiu 19 testes com sucesso.

**Concluído nesta consolidação:** página única, renderização dos visuais e indicadores, toggle do menu com filtro `Doença`, salvamento, fechamento, reabertura e atualização completa; as duas capturas finais foram revisadas. A revisão independente pós-Desktop não apontou bloqueios para o encerramento técnico no escopo de página única.

**Fora do escopo ou ainda não homologado:** rotas para páginas analíticas reais (ainda não construídas); sincronização de filtros entre páginas; foco e acessibilidade integral por teclado; legibilidade de alguns destinos indisponíveis; contraste e avaliação estética definitivos; associação do recurso SVG colorido após o Desktop remover seu registro. As páginas reais e a sincronização de filtros serão definidas e testadas na Fase 4.3. A conclusão técnica desta fase não significa aprovação estética.

## Pendências e recomendação

- Acompanhar com o usuário a avaliação de foco, contraste e identidade visual; não declarar aprovação estética nesta fase.
- Na Fase 4.3, criar destinos analíticos apenas quando suas páginas reais estiverem definidas e prontas, conectar então os itens de navegação e homologar o contexto de filtros.

O encerramento técnico da Fase 4.2.1 está concluído para a página única `Visão geral`. Permanecem as ressalvas visuais e de acessibilidade descritas acima. A navegação para destinos analíticos e a sincronização de filtros entre páginas serão definidas e homologadas na Fase 4.3, quando essas páginas existirem. A identidade visual continua sujeita à avaliação do usuário.

## Referências técnicas

- Página de laboratório: `powerbi/CAT 2026.Report/definition/pages/lab_menu_funcional/`.
- Página de destino/retorno: `powerbi/CAT 2026.Report/definition/pages/lab_menu_retorno/`.
- Bookmarks: `powerbi/CAT 2026.Report/definition/bookmarks/`.
- Planejamento: [Plano diretor visual](../../governanca/plano-diretor-visual.md).
- Diretrizes visuais: [DESIGN.md](../../../DESIGN.md).

### Atualização da revisão independente

A revisão independente pós-homologação no Desktop examinou a consolidação de página única, as duas capturas finais, a atualização e a documentação. Não identificou bloqueios para encerrar tecnicamente o escopo da Fase 4.2.1. Ressalvou que foco/acessibilidade e contraste não foram homologados integralmente e que a avaliação estética permanece com o usuário. A legibilidade de indicações para destinos indisponíveis também merece revisão antes de conectar páginas reais.

Na etapa experimental anterior, a revisão considerou adequado o contraste do botão de retorno com fundo preto opaco e texto branco, observados no Desktop. A captura `menu-navegacao.png` foi substituída após esse ajuste, mantendo 40% de escala. A duplicata visual 310 foi removida e os 12 controles receberam valores `tabOrder` distintos. Duas setas para ações diferentes ainda são semelhantes e podem causar ambiguidade.

Os cliques aparentes que levaram a destinos inesperados decorreram da automação por coordenadas selecionar outro objeto. Com a ação de destino selecionada, os retestes abriram `Início`, B e C corretamente; também foram observadas as rotas para `LAB · Consolidada` e ida/volta experimental. Não há defeito de rota confirmado. As capturas a 40% não mostram filtro ativo nem o tooltip, embora o tooltip de `LAB · Consolidada` tenha sido observado separadamente no Desktop. Ainda falta confirmar que as capturas refletem as alterações mais recentes.

O Gitleaks passou sobre a versão preparada; como o conteúdo poderá mudar antes do commit, a execução deverá ser repetida sobre a versão definitiva. Permanecem pendentes acessibilidade completa, compartilhamento dos filtros, outros estados das rotas e confirmação das capturas. A fase segue parcial e sem aprovação estética.
