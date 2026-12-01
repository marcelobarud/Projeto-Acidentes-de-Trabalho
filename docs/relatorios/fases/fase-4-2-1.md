# Fase 4.2.1 — Menu lateral funcional e iconografia

## Objetivo e situação

Esta fase implementa um laboratório PBIR para avaliar navegação e estados do menu lateral. A implementação está presente no relatório Power BI, mas a homologação funcional completa permanece pendente. A identidade visual continua experimental e aguarda avaliação humana.

## Implementação encontrada

- A página `LAB · Menu funcional` (`lab_menu_funcional`) contém botões de ação, links de navegação de página e controles para os estados do menu.
- A página referencia seis recursos SVG de iconografia própria: visão geral, anatomia, tendência, detalhes, menu e filtros. A referência PBIR confirma que os recursos estão vinculados à página; renderização e legibilidade desta página não foram homologadas por esta inspeção.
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

O comportamento indica que a seleção do filtro é local à página: ela não é propagada ao destino. A seleção original permanece na página de origem quando se retorna. Os cliques aparentes que antes abriram `LAB · Consolidada` e C em lugar de `Início` e B decorreram da automação por coordenadas ter selecionado outro objeto. Com a ação correta selecionada, os retestes abriram os destinos esperados; não há defeito de rota confirmado por esses resultados. A navegação em outros estados e destinos ainda não foi coberta. Filtros fixos configurados na própria página de destino são independentes da seleção local da origem.

## Capturas e valores observados

Foram produzidas no Power BI Desktop três capturas finais com zoom de 40% e painéis de edição recolhidos:

- [Menu recolhido](../../design/capturas/menu-recolhido.png)
- [Menu expandido](../../design/capturas/menu-expandido.png)
- [Navegação](../../design/capturas/menu-navegacao.png)

Na verificação do snapshot, o total observado foi **624.852**. Os indicadores exibidos foram **624.843 Registros de CAT**, **84% de cobertura** e **99.781 não elegíveis**. Há uma diferença de 9 entre o total do snapshot e o indicador de registros exibido; a causa não foi reconciliada nesta etapa e deve ser investigada antes de declarar a reconciliação dos indicadores.

O PBIP foi salvo e reaberto; depois de ajustes visuais, foi aberto novamente. Não há evidência de um novo salvamento posterior aos últimos ajustes, portanto a persistência dessas alterações visuais não está confirmada.

## Verificações realizadas e não realizadas

**Verificado:** inspeção estrutural das páginas de laboratório e dos dois bookmarks; alternância manual de expansão/recolhimento com o filtro `Doença` (17.605); navegação ao destino, ausência da seleção da origem no destino e preservação da seleção após retorno; aparição visual de tooltip para `LAB · Consolidada`; salvamento e reabertura do PBIP, incluindo reabertura posterior aos ajustes visuais; três capturas Desktop a 40% com painéis recolhidos; verificação do total de snapshot e dos indicadores listados acima. A suíte `tests.test_exportar_documentos.py` concluiu 19 testes com sucesso.

**Não comprovado nesta homologação:** teste de rotas em outros estados e destinos; compartilhamento de filtros entre páginas (não implementado); foco e acessibilidade por teclado; acessibilidade dos nomes dos ícones e validação completa de acessibilidade; navegação por cada ícone; confirmação de que a captura corresponde às alterações visuais mais recentes; persistência dos ajustes visuais após novo salvamento; atualização completa do modelo; regressão abrangente do PBIP; desempenho; conclusão da revisão independente. O Gitleaks passou sobre a versão preparada; deve ser repetido antes do commit sobre o conteúdo definitivo. Não se declara aprovação dos itens ainda não comprovados.

## Pendências e recomendação

- Definir e implementar como a navegação deverá compartilhar os filtros pertinentes, sem alterar os filtros que não devam ser propagados.
- Testar rotas e estados ainda não cobertos, além de registrar para cada fluxo a seleção de origem, o estado no destino e o estado após retorno.
- Reconciliar a diferença de 9 registros entre o snapshot verificado e o cartão de registros antes de atestar os indicadores.
- Confirmar que as capturas foram produzidas após as alterações visuais mais recentes e salvar/fechar/reabrir para comprovar a persistência final.
- Homologar no Power BI Desktop todos os estados visuais, tooltips e rotas planejadas.
- Completar a avaliação de acessibilidade e revisar as setas semelhantes para ações diferentes.
- Revisar os ícones quanto a clareza e acessibilidade e submeter a aparência à avaliação humana.

O menu permanece um laboratório; a identidade visual não está definitivamente aprovada. A Fase 4.2.1 não deve ser considerada tecnicamente concluída até que os critérios de navegação e contexto de filtro sejam demonstrados com evidências suficientes.

## Referências técnicas

- Página de laboratório: `powerbi/CAT 2026.Report/definition/pages/lab_menu_funcional/`.
- Página de destino/retorno: `powerbi/CAT 2026.Report/definition/pages/lab_menu_retorno/`.
- Bookmarks: `powerbi/CAT 2026.Report/definition/bookmarks/`.
- Planejamento: [Plano diretor visual](../../governanca/plano-diretor-visual.md).
- Diretrizes visuais: [DESIGN.md](../../../DESIGN.md).

### Atualização da revisão independente

A revisão independente considerou adequado o contraste do botão de retorno com fundo preto opaco e texto branco, observados no Desktop. A captura `menu-navegacao.png` foi substituída após esse ajuste, mantendo 40% de escala. A duplicata visual 310 foi removida e os 12 controles receberam valores `tabOrder` distintos. Duas setas para ações diferentes ainda são semelhantes e podem causar ambiguidade.

Os cliques aparentes que levaram a destinos inesperados decorreram da automação por coordenadas selecionar outro objeto. Com a ação de destino selecionada, os retestes abriram `Início`, B e C corretamente; também foram observadas as rotas para `LAB · Consolidada` e ida/volta experimental. Não há defeito de rota confirmado. As capturas a 40% não mostram filtro ativo nem o tooltip, embora o tooltip de `LAB · Consolidada` tenha sido observado separadamente no Desktop. Ainda falta confirmar que as capturas refletem as alterações mais recentes.

O Gitleaks passou sobre a versão preparada; como o conteúdo poderá mudar antes do commit, a execução deverá ser repetida sobre a versão definitiva. Permanecem pendentes acessibilidade completa, compartilhamento dos filtros, outros estados das rotas e confirmação das capturas. A fase segue parcial e sem aprovação estética.
