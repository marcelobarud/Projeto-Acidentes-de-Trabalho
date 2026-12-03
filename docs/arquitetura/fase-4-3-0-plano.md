# Arquitetura analítica — Fase 4.3.0

**Estado:** planejamento para avaliação do usuário. As oito páginas foram aprovadas para construção inicial; esta fase não cria páginas nem altera o modelo. Cada implementação requer autorização específica. A avaliação 4.3.9 ocorre após as oito páginas e nenhuma exclusão ou combinação ocorre sem aprovação.

| Página | Fase | Objetivo central |
|---|---|---|
| Visão geral | 4.3.8 | Síntese e navegação para o conjunto construído. |
| Anatomia | 4.3.1 | Distribuição por região e cobertura da silhueta. |
| Atividades econômicas | 4.3.2 | Distribuição dos registros por CNAE do empregador. |
| Perfil ocupacional e demográfico | 4.3.3 | Ocupações e características demográficas disponíveis. |
| Geografia dos empregadores | 4.3.4 | Distribuição por UF e região cadastrais do empregador. |
| Características dos acidentes | 4.3.5 | Tipo, natureza e agente publicados. |
| Evolução temporal | 4.3.6 | Evolução das ocorrências no período aprovado. |
| Metodologia e fontes | 4.3.7 | Definições, fontes, cobertura e limitações. |

Os planos detalhados estão em [páginas 1–4](fase-4-3-0-paginas-a.md) e [páginas 5–8](fase-4-3-0-paginas-b.md). A ordem de implementação é 4.3.1 a 4.3.8; 4.3.9 avalia utilidade, redundância, profundidade, legibilidade, navegação, desempenho e possíveis mudanças sujeitas à decisão humana.

## Regras transversais

A unidade é registro de CAT, não trabalhador ou acidente único. Manter Composição B, janeiro–setembro/2026 por ocorrência, tratamento de categorias ausentes e denominadores anatômicos. A UF/região é da sede do empregador; CID-10, município e UF de ocorrência permanecem bloqueados. CNAE usa correspondência estrutural por classe sem inferir subclasse; vigência histórica e redistribuição CBO permanecem ressalvas. Não inferir causalidade nem taxas sem denominadores compatíveis.

## Navegação e filtros

Menu retrátil e página Visão geral permanecem; destinos só serão ativados quando existirem. Planejar sincronização de período e tipo e avaliar os demais filtros conforme significado e contexto de cada página; configuração e persistência requerem testes específicos. Bookmarks de menu devem preservar filtros; seleção anatômica compartilha identidade entre vistas e não deve duplicar registros. Retorno de navegação, limpeza, ausência de dados e seleção múltipla exigem homologação.

## Linguagem visual e tecnologia

Preservar canvas 1920 × 1200, Design System, cores, menu, cartões HTML e geometria anatômica; usar o [guia de páginas](../design/fase-4-2-4/guia-de-paginas.md). Visuais nativos são candidatos para séries, rankings e matrizes; Deneb para anatomia e composições que justifiquem granularidade; HTML para cartões e SVG para ícones. Mapa geográfico deve explicitar sede cadastral e qualidade. Treemap, mapa de calor e small multiples são opções quando ajudarem comparação; Sankey e dispersão exigem vínculos e interpretação comprovados; pirâmide demográfica depende de qualidade e cobertura, sem inferir população de risco. Sem dependência paga obrigatória.

Cada página deve ter reconciliação numérica, testes de filtros e ausência de dados, legibilidade e contexto, revisão independente e homologação manual predominante pelo usuário. Novas medidas são propostas, não implementadas nem homologadas.
