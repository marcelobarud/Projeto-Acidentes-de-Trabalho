# Fase 4.2.2 — Cartões, filtros e componentes analíticos reutilizáveis

**Estado:** homologação técnica concluída para o escopo registrado; Gitleaks sem vazamentos no conteúdo preparado. A avaliação estética permanece reservada ao usuário.

## Objetivo e escopo

A fase desenvolve, em incrementos, cartões de indicadores, filtros, rankings e gráficos personalizados para a página única `Visão geral`. Deve preservar a identidade cromática B, a distribuição analítica inspirada em C, o modelo semântico, a configuração local do snapshot, o menu funcional e a representação anatômica provisória. O detalhamento do escopo e dos critérios consta no prompt da fase fornecido pelo usuário e no [plano diretor visual](../../governanca/plano-diretor-visual.md).

A aprovação estética permanece reservada ao usuário. Não está autorizada a criação de páginas novas, a geometria anatômica definitiva, a publicação ou o avanço automático para a Fase 4.2.3.

## Evidências e resultados observados até aqui

Foi importado no Power BI Desktop o visual **HTML Content Secure 2.0**, a partir da versão 2.0.0.0 disponibilizada pelo mantenedor. Quatro cartões de indicadores foram validados no Desktop: registros de CAT, cobertura anatômica, registros elegíveis e registros fora da silhueta. O cartão de registros usa a medida de apresentação `HTML | Cartão de registros de CAT`, que consome a medida de negócio existente.

No contexto inicial da página, os quatro cartões exibiram, respectivamente, **624.843 registros**, **84,0% de cobertura**, **525.062 registros elegíveis** e **99.781 registros fora da silhueta**. Com o filtro de tipo `Doença`, exibiram **17.605 registros**, **44,1% de cobertura**, **7.767 elegíveis** e **9.838 fora da silhueta**. As duas partições reconciliam com seus totais em cada contexto. Esta evidência confirma os quatro cartões nesses contextos específicos.

Os quatro filtros renderizaram com cabeçalhos claros. Foram observadas, individualmente, seleção, limpeza e resposta visual nos filtros de tipo, período, CNAE e CBO. Com o menu expandido, a faixa de filtros permaneceu visível sem sobreposição. As combinações de período + `Doença` e CNAE `0011` + janeiro, assim como o estado sem registros, estão descritas a seguir; outras combinações e estados ainda não foram testados. A observação do menu cobre a disposição visual, não a preservação de contexto durante a navegação.

Também foi observado o contexto combinado de período e tipo `Doença`, no qual a contagem exibida foi **2.132**. No ranking anatômico, a seleção de `Mãos` filtrou os dados para **174.698** registros. A atualização completa do modelo foi concluída no Power BI Desktop. A conclusão da atualização não comprova, por si só, a persistência após fechar e reabrir o PBIP.

Em um teste isolado de CNAE `0011`, os cartões mostraram **1 registro**, **1 elegível** e **0 fora da silhueta**; o cartão de registros fora da silhueta exibiu zero. Na combinação de CNAE `0011` com janeiro, sem registros, os quatro cartões mostraram mensagens explícitas de ausência de dados. O subtítulo de cobertura também foi ajustado para esclarecer que a cobertura é informada sem seleção anatômica. Esses resultados cobrem os contextos observados, não todas as condições de dados ausentes.

Uma rodada do Performance Analyzer registrou **279–280 ms** para HTML, **330 ms** para a linha, **287 ms** para Deneb e **322–326 ms** para os gráficos nativos. Foi uma única rodada; não há baseline equivalente documentado, portanto esses tempos não sustentam uma conclusão comparativa de desempenho.

A revisão visual confirmou que o subtítulo de cobertura informa que o indicador considera o contexto sem seleção anatômica. Foram produzidas no Desktop quatro capturas atualizadas, após as correções: [página completa](../../design/capturas/fase-4-2-2-pagina.png), [filtros](../../design/capturas/fase-4-2-2-filtro.png), [detalhes](../../design/capturas/fase-4-2-2-detalhes.png) e [cartões](../../design/capturas/fase-4-2-2-cartoes.png). As versões anteriores foram substituídas. Permanecem o rótulo `All` e limitações de rolagem. A comparabilidade entre componentes não foi avaliada com baseline equivalente.

O snapshot local válido contém **624.852** registros, incluindo **9 ocorrências de outubro parcial** além das 624.843 ocorrências de janeiro a setembro. A configuração local foi verificada pelo procedimento do projeto. A diferença de nove registros é de cobertura temporal e não uma divergência a corrigir alterando as regras analíticas. O PBIP principal foi salvo, fechado, reaberto e atualizado completamente no Power BI Desktop com essa configuração.

## Situação dos checkpoints

| Checkpoint | Situação nesta versão do relatório |
|---|---|
| 1. Cartões de indicadores | Quatro cartões renderizados e validados no contexto inicial (624.843 / 84,0% / 525.062 / 99.781) e com `Doença` (17.605 / 44,1% / 7.767 / 9.838). Cenários CNAE `0011` e vazio também foram exercitados. Reutilização fora da página e outros contextos não foram avaliados. |
| 2. Filtros | Seleção, limpeza e resposta observadas nos filtros individuais de tipo, período, CNAE e CBO. Contextos adicionais: período + `Doença` (2.132), CNAE `0011` (1 registro; 1 elegível; 0 fora) e CNAE `0011` + janeiro (sem registros). O menu expandido não sobrepôs a faixa. Todas as combinações possíveis e preservação de contexto durante navegação não foram cobertas. |
| 3. Rankings e gráficos | A seleção de `Mãos` filtrou o ranking anatômico para 174.698. Outras interações, ordenação e todos os gráficos não foram cobertos. |
| 4. Integração visual | Estado zero/sem dados corrigido nos contextos exercitados e subtítulo de cobertura esclarece que a métrica ignora a seleção anatômica. Quatro capturas Desktop atualizadas e revisadas. Permanecem o rótulo `All` e limitações de rolagem. Sem aprovação estética. |
| 5. Homologação | PBIP principal salvo, reaberto e atualizado com snapshot válido; revisão independente final sem bloqueantes; 32 testes aplicáveis passaram. Uma rodada do Performance Analyzer foi medida sem baseline equivalente. Gitleaks não encontrou vazamentos no conteúdo preparado. |

## Limitações e verificações fora da cobertura homologada

Permanecem como limitações e verificações fora da cobertura desta homologação: acesso a todas as opções de cada filtro; combinações não listadas; outros estados zero/sem dados; interações completas entre gráficos; preservação do contexto ao navegar pelo menu; demais ordenações e comportamentos dos gráficos; legibilidade e rolagem em outros tamanhos; comparação visual com baseline equivalente; avaliação comparativa de desempenho (os tempos disponíveis são de uma única rodada); aprovação estética. O PBIP principal foi salvo, reaberto e atualizado, e a revisão independente final não apontou bloqueantes. O Gitleaks não encontrou vazamentos no conteúdo preparado.

O encerramento técnico cobre os cartões, filtros, contextos, atualização, persistência e evidências expressamente descritos neste relatório. Não declara homologados os casos que não foram testados, nem conclui sobre desempenho sem baseline. A aprovação da identidade visual permanece com o usuário. Uma cópia técnica montada do conteúdo preparado foi aberta e atualizada no Desktop; os quatro cartões e o filtro de doença foram verificados novamente.

## Referências

- [Documentação inicial dos componentes HTML](../../design/componentes-html.md).
- [Fase 4.2.1 — página única Visão geral](fase-4-2-1.md).
- [Catálogo de medidas DAX](../../arquitetura/catalogo-medidas-cat-2026.md).
- [Diretrizes visuais](../../../DESIGN.md).
- [Plano diretor visual e de homologação](../../governanca/plano-diretor-visual.md).
