# Componentes HTML — registro inicial da Fase 4.2.2

Este documento acompanha os cartões HTML e registra as condições para avaliar sua reutilização. Quatro cartões foram validados no Power BI Desktop nos contextos descritos abaixo; os demais componentes e a solução integrada ainda não foram homologados. A aprovação estética continua reservada ao usuário.

## Visual e procedência

Foi importado o **HTML Content Secure 2.0**, pacote de visualização independente publicado pelo mantenedor no [GitHub, release 2.0.0.0](https://github.com/dm-p/powerbi-visuals-html-content/releases/tag/2.0.0.0), arquivo `HTML-Content-Secure.2.0.0.pbiviz`. O hash SHA-256 registrado para o pacote importado é `3335162CAC2DC8513FBA149BA191B97FE44D2532E1423B337E71247890EEE72E`.

O arquivo [LICENSE do repositório](https://github.com/dm-p/powerbi-visuals-html-content/blob/main/LICENSE) declara MIT. O release e o arquivo de licença foram conferidos. O pacote deve permanecer associado à versão e à licença efetivamente verificadas; futuras atualizações exigem nova revisão de procedência, licença e compatibilidade. A edição Secure foi escolhida para restringir e sanitizar o HTML. Isso não constitui avaliação de segurança independente nem garante compatibilidade com publicação em todos os ambientes.

Referências do fornecedor sobre as [edições](https://html-content.com/docs/visual-editions), [sanitização](https://html-content.com/docs/sanitization), [tags aceitas](https://html-content.com/docs/accepted-tags), [limitações](https://html-content.com/docs/limitations), [interatividade](https://html-content.com/docs/interactivity) e [PBIR](https://html-content.com/docs/pbir-guide). As restrições documentadas pelo visual afetam o subconjunto de HTML, CSS e SVG disponível; cada recurso pretendido deve ser testado no Desktop. Não se deve depender de JavaScript, conteúdo remoto ou recurso externo obrigatório.

## Protótipo observado

- Medida de apresentação no modelo: `HTML | Cartão de registros de CAT`, em `powerbi/CAT 2026.SemanticModel/definition/tables/FatoCAT.tmdl`.
- Ela usa a medida analítica `Registros de CAT`; a formatação visual deve permanecer separada da regra de negócio.
- Quatro cartões exibidos: Registros de CAT, Cobertura anatômica, Registros elegíveis e Registros fora da silhueta.
- No Desktop, contexto inicial jan–set/2026, valores observados nessa ordem: **624.843**, **84,0%**, **525.062** e **99.781**.
- Com `Doença` selecionada, valores observados nessa ordem: **17.605**, **44,1%**, **7.767** e **9.838**.
- As contagens dos elegíveis e dos registros fora da silhueta somam o total de registros nos dois contextos: 525.062 + 99.781 = 624.843; 7.767 + 9.838 = 17.605.
- Com o filtro de período e tipo `Doença`, contagem observada: **2.132**; seleção e limpeza também foram observadas nos filtros de período, tipo, CNAE e CBO.
- Com CNAE `0011`, cartões mostraram **1 registro**, **1 elegível** e **0 fora da silhueta**; o cartão de fora da silhueta mostrou zero.
- Com CNAE `0011` e janeiro, sem registros, os quatro cartões apresentaram mensagens explícitas de ausência de dados.
- O subtítulo de cobertura foi ajustado para esclarecer que sua indicação considera o contexto sem seleção anatômica.
- O ranking anatômico respondeu à seleção de `Mãos`, com **174.698** registros.

Os valores são evidência dos quatro cartões nos contextos testados. Eles não comprovam todas as opções ou combinações de filtros, outros estados sem dados ou o acabamento final dos componentes. O PBIP principal foi salvo, fechado, reaberto e atualizado com o snapshot local válido.

## Regras para evolução e reutilização

Antes de replicar o padrão, concluir e registrar a validação do cartão de referência. Para cada componente, documentar a medida de negócio consumida, a medida de apresentação, as regras de formatação, HTML/CSS/SVG efetivamente usados, tokens, dimensões mínimas, comportamento sem dados e resultado dos testes de filtro. Evitar repetir cálculos de negócio no HTML e manter o catálogo analítico preservado.

O conteúdo deve responder ao contexto de filtros por meio de medidas; não inserir valores fixos nos componentes dinâmicos. Usar somente recursos aceitos pela edição Secure, sem scripts ou carregamento remoto. Testar no Power BI Desktop a renderização, cortes, escala, acessibilidade possível, resposta às seleções e comportamento após salvar e reabrir. Uma única rodada do Performance Analyzer registrou HTML **279–280 ms**, linha **330 ms**, Deneb **287 ms** e gráficos nativos **322–326 ms**; sem baseline equivalente, não se pode concluir ganho ou regressão de desempenho.

## Limitações e estado de validação

| Aspecto | Estado conhecido |
|---|---|
| Instalação do visual | HTML Content Secure 2.0 importado no Desktop. |
| Renderização | Quatro cartões observados no Desktop: registros, cobertura, elegíveis e fora da silhueta. |
| Contexto inicial | 624.843 / 84,0% / 525.062 / 99.781, nessa ordem. |
| Filtro de tipo `Doença` | 17.605 / 44,1% / 7.767 / 9.838, nessa ordem. |
| Filtros | Seleção, limpeza e resposta observadas individualmente em tipo, período, CNAE e CBO; período + `Doença` mostrou 2.132. Outras combinações pendentes. |
| CNAE `0011` | Um registro, um elegível, zero fora da silhueta; cartão de fora da silhueta mostrou zero. |
| Sem registros | CNAE `0011` + janeiro produziu quatro mensagens explícitas de ausência de dados. Outros contextos ainda não avaliados. |
| Ranking anatômico | Seleção de `Mãos` mostrou 174.698 registros. Outros rankings e gráficos pendentes. |
| Subtítulo de cobertura | Ajustado para informar que a cobertura é apresentada no contexto sem seleção anatômica. |
| Acessibilidade e publicação | Não avaliadas para esta implementação. |
| Desempenho | Uma rodada registrada, sem baseline equivalente; resultados não comparáveis conclusivamente. |
| Aparência e identidade | Experimentais; aprovação estética reservada ao usuário. |

Consulte o [relatório da Fase 4.2.2](../relatorios/fases/fase-4-2-2.md) para o estado geral dos checkpoints e suas evidências.

## Capturas da versão corrigida

As capturas finais desta rodada foram produzidas no Power BI Desktop depois dos ajustes do estado zero/sem dados e do subtítulo de cobertura:

- [Visão geral completa](capturas/fase-4-2-2-pagina.png).
- [Filtros e contexto aplicado](capturas/fase-4-2-2-filtro.png).
- [Detalhes e ranking](capturas/fase-4-2-2-detalhes.png).
- [Cartões](capturas/fase-4-2-2-cartoes.png).

O subtítulo informa que a cobertura é calculada no contexto sem seleção anatômica. Os estados zero e sem registros foram observados nos casos documentados no relatório. A captura não representa aprovação estética final.
