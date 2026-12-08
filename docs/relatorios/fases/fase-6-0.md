# Fase 6.0 — Planejamento da versão Web

**Data** 07/12/2026 · **Estado** planejamento concluído para avaliação do usuário.

O Power BI homologado no commit `a2c9f9c3ae12e1b82ee1e5437060a88a7e3f66e7` é a referência de paridade. O briefing autorizou uma segunda implementação no mesmo repositório, em `web/`, com execução local, leitura dos CSVs da mesma publicação v3 e preservação da identidade cromática. O PBIP, o pipeline e os snapshots foram preservados, incluindo a configuração local do Power BI já presente no início da fase.

O planejamento recomenda consultas SQL agregadas em DuckDB nativo via FastAPI no Windows, com frontend React/TypeScript, Vite, CSS, ECharts e SVG. A arquitetura permite leitura dos CSVs no lugar e restringe a entrega ao navegador a metadados e agregados. A escolha é uma recomendação para aprovação. A fase se restringiu à pesquisa e à documentação, com ajuste na lista exata de documentos do exportador e teste dessa regra.

| Entrega | Evidência |
|---|---|
| Inventário, alternativas e consumo local | Manifesto do snapshot v3 identificado e conferido com o SHA-256 da reconciliação. [Arquitetura](../../../web/arquitetura.md) |
| Equivalência analítica | 46 regras de negócio, 21 medidas de interface, um controle técnico e um atributo de apresentação. Contextos conhecidos e roteiro de validação por filtro, denominador e estado vazio. [Matriz](../../../web/equivalencia-analitica.md) |
| Referências visuais e UI/UX | Inventário por amostras do catálogo local, Transitions.dev, React Bits e referências anteriores. Papéis cromáticos da versão ativa e condições de uso registradas. [Direção visual](../../../web/direcao-visual.md) |
| Comparação futura | Protocolo para equiparar condições e registrar resultados, limites e esforço. As hipóteses de performance não foram medidas nesta fase. [Plano comparativo](../../../web/avaliacao-comparativa.md) |
| Roadmap e aprovação | Dois incrementos de implementação propostos, seguidos pelas fases de comparação e portfólio. [Decisões para aprovação](../../../web/README.md#decisões-para-aprovação) |

## Verificações de encerramento

- Os vínculos locais dos seis documentos novos resolvem no repositório. Os 69 nomes e suas classificações correspondem ao catálogo vigente. O SHA-256 do manifesto local coincide com a referência documentada.
- Os 20 testes da suíte do exportador passaram, incluindo a inclusão dos cinco Markdown autorizados e a exclusão dos exemplos de código, dependências, build e dados Web.
- O Gitleaks 8.30.1 examinou os 33 commits do baseline sem achados. O conjunto preparado para o commit também faz parte da verificação de encerramento.
- A exportação é derivada do commit desta fase e identificada em `docs/Ultimos_Documentos/COMMIT.md`. O desempenho e a equivalência funcional da futura aplicação serão verificados nas etapas de implementação e estudo.
