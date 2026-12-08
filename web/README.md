# Dashboard Web local — Fase 6.0

**Data** 07/12/2026 · **Estado** planejamento concluído para avaliação do usuário.

O dashboard Web será uma segunda implementação no mesmo repositório. O Power BI homologado no commit `a2c9f9c3ae12e1b82ee1e5437060a88a7e3f66e7` é a referência analítica e funcional. O projeto compartilha a publicação dimensional v3, a metodologia e o padrão cromático. Layout, tipografia, navegação e visualizações podem evoluir com liberdade.

- [Arquitetura, inventário de recursos e acesso aos dados](arquitetura.md)
- [Equivalência analítica e classificação das 69 medidas DAX](equivalencia-analitica.md)
- [Referências visuais e princípios de UI/UX](direcao-visual.md)
- [Protocolo de avaliação comparativa](avaliacao-comparativa.md)
- [Relatório da Fase 6.0](../docs/relatorios/fases/fase-6-0.md) · [Plano diretor](../docs/governanca/plano-diretor-visual.md)

## Roadmap proposto

| Fase | Entrega e evidência de aceite |
|---|---|
| **6.0 · Planejamento** | Inventários, proposta, equivalência, protocolo de comparação e decisões submetidas ao usuário. |
| **6.1 · Fundação e recorte funcional** | Execução Windows em loopback, leitura do snapshot fixado, regras e testes iniciais de paridade, filtro combinado com resultados coordenados e primeiro fluxo analítico de anatomia. Medir consultas e memória no equipamento antes de decidir sobre materialização em memória. |
| **6.2 · Dashboard integrado e homologação Web** | Completar a experiência aprovada, incluindo geografia cadastral, temporalidade, rankings e metodologia. Homologar as regras expostas, regressões de interação, operação local, legibilidade, teclado e movimento reduzido. Registrar recursos analíticos preparados e recursos efetivamente expostos. |
| **7 · Comparação** | Executar o protocolo nos dois produtos, reconciliar resultados e publicar internamente os dados agregados do estudo, as condições e as limitações. |
| **8 · Portfólio e LinkedIn** | Definir narrativa, formato, créditos e materiais compartilháveis a partir da evidência da Fase 7. Submeter qualquer publicação a autorização própria. |

## Decisões para aprovação

1. Adotar React, TypeScript, Vite, CSS, ECharts e SVG, com FastAPI e DuckDB nativo locais. Autorizar a Fase 6.1 como incremento próprio.
2. Priorizar total, anatomia, filtros de período/tipo/CNAE/CBO e um ranking de resposta cruzada no primeiro recorte. Confirmar a distribuição dos demais assuntos entre telas depois do primeiro fluxo funcional.
3. Confirmar seleção compartilhada entre áreas analíticas, destaque no visual de origem, filtro nos destinos acordados e área de metodologia com contexto fixo. Aprovar a política de seleção mapa/ranking e a indicação explícita dos dois denominadores anatômicos.
4. Confirmar reaproveitamento dos contornos anatômicos com proveniência verificada e derivação de uma malha Web do IBGE. Manter as referências externas como inspiração até decidir sobre qualquer incorporação licenciada.
5. Confirmar o protocolo comparativo e, na Fase 6.1, definir os limites de latência e memória com base nas primeiras medições no Windows de 16 GB.
