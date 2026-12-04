# Fase 4.3.1 — Página Anatomia

**Estado:** suspensa para revisão arquitetural por decisão do usuário. A página experimental foi preservada, sem homologação visual ou interativa. Não está encerrada.

## Escopo e referência

A página Anatomia amplia a análise da distribuição dos registros de CAT, preservando a Composição B, o snapshot v3, a geometria anatômica original e a unidade de registros. A navegação entre Visão geral e Anatomia está preparada; destinos de páginas ainda não construídas permanecem fora do escopo. A escolha visual definitiva não é presumida.

## Reconciliação independente

A verificação do snapshot v3 local foi aprovada. Para ocorrências de janeiro a setembro de 2026, a agregação independente da fato e da dimensão encontrou 624.843 registros, 525.062 elegíveis, 99.781 não elegíveis e cobertura de 84,0%. Doença soma 17.605 e Mãos + Doença soma 589. O [detalhamento dos métodos, grupos, exclusões e outros contextos](../../pesquisas/fase-4-3-1-reconciliacao.md) é referência de teste, não resultado observado no Desktop. Não somar vistas ou lados como registros e não inferir lateralidade.

## Homologação

O Codex executa inspeções estruturais, reconciliação e testes automatizados. A renderização, seleção e limpeza anatômica, tooltips, detalhamento, interação entre visuais, filtros combinados, comportamento do menu, navegação, legibilidade e persistência após salvar e reabrir devem ser conferidos manualmente pelo usuário. Nenhuma aprovação desses cenários é presumida. Os filtros por página não devem ser considerados sincronizados sem comprovação específica.

## Limites

CNAE é classificação do empregador; sua correspondência estrutural não prova atividade executada no evento. As ressalvas sobre vigência e distribuição da CBO e a localização cadastral do empregador continuam válidas. A página não mede risco nem acidentes únicos. A continuidade depende do retorno do usuário; commit e exportação documental só ocorrem após sua aprovação. A Fase 4.3.2 não foi iniciada.

## Implementação e validações técnicas

A página de 1920 × 1200 contém quatro filtros locais, quatro cartões HTML existentes, Deneb ampliado, ranking, matriz de grupo/sub-região/parte original e tabela de categorias fora da silhueta. As regras `NoFilter` estão declaradas das três fontes anatômicas para a tabela de exclusões; filtros externos continuam aplicáveis. O resultado em execução ainda precisa ser confirmado no Desktop. Os bookmarks próprios do menu têm supressão de dados, mas a preservação do contexto deve ser testada. Os filtros entre páginas não foram sincronizados nesta entrega; a seleção anatômica permanece local.

A inspeção leu os JSONs da definição; referências entre página, marcadores e visuais foram conferidas estruturalmente. A revisão independente identificou e confirmou a correção de um botão que apontava para um marcador da página anterior; não apontou outro bloqueante na inspeção estática. O schema publicado de `visualContainer/2.15.0` respondeu 404; a validação integral contra schema não foi possível, e a abertura e renderização são pendentes de verificação no Desktop. A suíte existente executou 104 testes, com um ignorado, sem falhas. A verificação da publicação local v3 e as agregações independentes passaram. Os arquivos locais do modelo e a configuração do snapshot foram preservados.

## Roteiro de homologação manual

1. Abra o PBIP principal e verifique Visão geral e Anatomia; confirme que a geometria, cartões e demais visuais renderizam sem erros e que os textos são legíveis.
2. No período jan–set/2026, confira 624.843 registros, 525.062 elegíveis, 99.781 fora e 84,0% de cobertura. Confira Mãos: 174.698 e tooltip de 28,0%.
3. Selecione Mãos, confira resposta do ranking e da matriz e a permanência da tabela de exclusões; limpe a seleção. Compare segmentos equivalentes nas duas vistas e lados, sem somá-los.
4. Explore os três níveis da matriz. Em Doença, confira total 17.605 e Mãos 589 (3,3%); limpe o filtro. Em CNAE 8610, confira 56.402 e Mãos 23.464 (41,6%).
5. Teste filtros de período, tipo, atividade e ocupação isolados e combinados, inclusive estado sem dados; confira os denominadores e limpe-os.
6. Navegue nas duas direções e expanda/recolha o menu com filtros aplicados. Os filtros são locais e a transferência entre páginas não está implementada; avalie manutenção do contexto ao alternar o menu na mesma página.
7. Salve, feche e reabra o projeto; confira persistência e atualização com o snapshot configurado. Registre qualquer erro, recorte ou divergência para correção antes do encerramento.
