# Projeto Acidentes de Trabalho

Análise de registros públicos de Comunicação de Acidente de Trabalho (CAT), preparada em Python e apresentada em Power BI. A unidade dos indicadores é **registro de CAT**; os dados não identificam acidentes ou trabalhadores únicos.

- [Escopo, fontes, decisões e estado das fases](docs/projeto.md)
- [Diretrizes de design](DESIGN.md)
- [Relatório Power BI atual](powerbi/CAT%202026.pbip)
- [Inventário estrutural e checklist da Fase 5.1](docs/relatorios/fases/fase-5-1.md)
- [Limpeza e otimização — Fase 5.2](docs/relatorios/fases/fase-5-2.md)
- [Encerramento definitivo da versão Power BI — Fase 5.3](docs/relatorios/fases/fase-5-3.md)

## Abrir o relatório

Abra `powerbi/CAT 2026.pbip` no Power BI Desktop. O relatório atual contém as páginas **Visão geral**, **UF** e **Metodologia e fontes**. O modelo consome o snapshot dimensional CAT v3 local, apontado pela configuração da máquina em `powerbi/CAT 2026.SemanticModel/definition/expressions.tmdl`; essa configuração não deve ser versionada.

## Pipeline e dados

O pipeline, contratos, manifestos e verificações estão em `scripts/cat/` e `tests/`. Dados brutos, publicações tratadas, snapshots e caches operacionais ficam fora do Git; consulte [governança de armazenamento](docs/governanca/armazenamento-cat.md) antes de qualquer limpeza local.

As alterações visuais do PBIP devem ser feitas no projeto atual e preservadas nas definições PBIR/TMDL. O projeto anterior está arquivado em `powerbi/arquivo-historico/` para consulta e recuperação.

## Estado final

A versão Power BI está encerrada e é a referência analítica e funcional do projeto. A arquitetura atual tem três páginas: Visão geral, UF e Metodologia e fontes. O planejamento preliminar propõe Fase 6.0 para planejar uma implementação Web, Fase 6.1 em diante para desenvolvê-la, Fase 7 para comparação e Fase 8 para material de portfólio. Nenhuma fase Web foi iniciada nem stack definida.
