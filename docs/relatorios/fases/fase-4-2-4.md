# Fase 4.2.4 — Design System e backgrounds

**Estado:** encerramento técnico dos recursos reutilizáveis, sem aplicação ao PBIP principal. Não houve alteração visual no relatório ativo nem solicitação de nova aprovação visual; a validação manual será necessária antes de aplicar tema ou fundo. A Fase 4.2.5 não foi iniciada.

## Escopo e decisões

A página única Visão geral, aprovada na Fase 4.2.3, foi a referência estrutural. Inventariaram-se canvas 1920 × 1200, posicionamento, tipografia, cores, bordas, visuais e componentes no [inventário ativo](../../design/fase-4-2-4/inventario-ativo.md). O [catálogo estruturado](../../design/fase-4-2-4/paleta-sistema.json) diferencia valores declarados, herdados e não definidos; não se devem inferir cores categóricas quando não há declaração no PBIR. O [guia de páginas](../../design/fase-4-2-4/guia-de-paginas.md) organiza o procedimento para a futura Fase 4.3.

O [tema JSON separado](../../design/fase-4-2-4/tema-power-bi-experimental.json) contém propriedades básicas reconhecidas na [documentação Microsoft](https://learn.microsoft.com/en-us/power-bi/create-reports/report-themes-create-custom); foi analisado como JSON, com verificação de cores e propriedades, mas não foi validado contra o esquema oficial completo nem importado no Desktop. Suas cores de séries são proposta, não a paleta observada da rosca. Sua aplicação pode alterar visuais nativos e deve ocorrer em cópia, com comparação e aprovação manual. Tema não substitui CSS de cartões, SVG nem especificação Vega.

O [background base](../../design/fase-4-2-4/backgrounds/README.md) inclui SVG e PNG de 1920 × 1200, cor `#F4F1EB`. Menu e superfícies permanecem objetos do relatório. Não foi criado fundo específico definitivo para Visão geral porque reproduzir superfícies existentes duplicaria preenchimentos e bordas; uma futura camada específica pode ser criada a partir das coordenadas reais quando houver necessidade. Nenhum fundo foi aplicado.

A prancha histórica de seis ícones e os recursos do PBIP têm proveniências distintas: o inventário identifica seis SVGs registrados e um arquivo adicional não registrado. O menu, seus bookmarks `suppressData: true`, estados e limitações de propagação de filtros são documentados sem adicionar destinos. Cartões HTML mantêm medidas de apresentação distintas das regras de negócio. A anatomia original, escala dinâmica, legenda sem título, tooltip e identidade comum às vistas são preservadas; não há nova geometria.

## Diagnóstico e limites

O [diagnóstico técnico](../../design/fase-4-2-4/diagnostico-modelo.md) registra a relação automática de data, opções `legacyRedirects` e `returnErrorValuesAsNull`, configuração do snapshot e serialização. A relação e opções foram preservadas; seus efeitos em casos de erro não foram testados. O snapshot local foi preservado. Um checkout novo exige configuração local e o PBIP com parâmetro sanitizado ainda não foi reaberto no Desktop pelo Codex. Nenhuma alteração no modelo semântico foi realizada.

Os recursos desta fase são de referência, sem alteração efetiva no PBIP. Não houve nova homologação manual nem testes visuais declarados como executados. Legibilidade, alinhamento, menu, cartões, filtros, gráficos, mapa, tooltip e indicadores deverão ser verificados pelo usuário ao testar uma futura aplicação controlada. A identidade global não é declarada aprovada além do estado do relatório previamente aceito.

## Validação técnica

- JSON de tema e catálogo analisados, propriedades básicas e cores verificadas; SVG parseado e PNG com dimensões 1920 × 1200 verificadas. Isso não substitui importação do tema, validação por schema completo ou renderização no Desktop.
- Revisão independente solicitada; achados de tipografia nativa, iconografia registrada, estados herdados e captura inválida foram incorporados ao inventário.
- Suíte de regressão executada: 95 testes, dos quais 94 aprovados e 1 ignorado.
- O Gitleaks não encontrou vazamentos no conjunto preparado; a exportação documental ocorre somente a partir do commit e deve espelhar o HEAD.

## Continuidade

O guia prepara a Fase 4.3 sem criar páginas, sincronizar filtros ou ativar destinos inexistentes. Fase 4.2.5 requer autorização específica. Não houve publicação, push ou merge.
