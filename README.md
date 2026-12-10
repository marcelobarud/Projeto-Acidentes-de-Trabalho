# CAT 2026 · Acidentes de trabalho

O CAT 2026 apresenta **624.843 registros de Comunicação de Acidente de Trabalho** com data de ocorrência entre janeiro e setembro de 2026. O Power BI e a aplicação Web leem a mesma publicação dimensional v3 e apresentam o mesmo recorte. A unidade é o registro de CAT. A localização no mapa é o endereço cadastral do empregador.

| Power BI Desktop | Aplicação Web local |
| :--- | :--- |
| [![Visão geral do Power BI, com quatro indicadores, silhueta anatômica, série mensal e rankings](docs/portfolio/capturas/power-bi-visao-geral.png)](docs/portfolio/capturas/power-bi-visao-geral.png) | [![Visão geral da Web, com indicadores, anatomia, mapa por UF, rankings, evolução e perfil demográfico](docs/portfolio/capturas/web-visao-geral.png)](docs/portfolio/capturas/web-visao-geral.png) |
| Recorte do canvas no Power BI Desktop | Página Visão geral no navegador |

As duas versões mostram **525.062 registros elegíveis à silhueta**, **99.781 fora da silhueta** e **84,0% de cobertura anatômica** no recorte inicial.

## O que muda na exploração

| Tema | Power BI Desktop | Web |
| --- | --- | --- |
| Design | Canvas fixo, silhueta Deneb, série mensal em linha e cartões HTML integrados ao relatório. | Grade responsiva, silhueta e mapa em SVG, série em colunas e módulos de perfil demográfico. |
| Navegação | Trilho recolhível para Visão geral, UF e Metodologia e fontes. | Cabeçalho com Visão geral, Observatório, Análises e Metodologia, além de atalhos para seções. |
| Filtros | Segmentadores de período, tipo de acidente, CNAE e CBO, com barra de filtros aplicados. | Os mesmos domínios de filtro, busca por código e descrição em CNAE e CBO, chips removíveis e contexto compartilhado entre as páginas analíticas. |
| Interação | Seleções do relatório podem filtrar ou realçar os visuais. A página UF alterna mapa e ranking. | Seleções cruzadas atualizam os módulos do recorte. A interface oferece alternâncias como mapa/ranking, Top 5/treemap e mensal/acumulado. |

Selecionar **Doença** e, depois, **Mãos** no ranking anatômico reduz o cartão de total a **589 registros** em ambas as versões. Alguns visuais do Power BI preservam o contexto para realce. O ranking de CNAE do Power BI agrupa atividades no nível de grupo. A Web apresenta classes. Esses rankings respondem a níveis diferentes da classificação. [Escopo do comparativo e origem das capturas](docs/relatorios/fases/fase-8.md)

## Executar localmente

As duas versões precisam do **snapshot dimensional CAT v3**. Os microdados e snapshots operacionais ficam fora do Git. Prepare ou valide a publicação antes de abrir as aplicações. [Procedimento de publicação](docs/relatorios/fases/fase-5-3.md#6-configuração-atualização-e-recuperação) · [Contrato dimensional](docs/arquitetura/contrato-dimensional-cat-2026.md)

### Power BI Desktop

1. Com o Power BI Desktop fechado, execute `python scripts/configurar_powerbi.py --snapshot snapshot-v3-e1149bf47c195f5c515ab2fb` na raiz do repositório para apontar o relatório para o snapshot local.
2. Abra [`powerbi/CAT 2026.pbip`](powerbi/CAT%202026.pbip) pelo Power BI Desktop. Em uma cópia recém-configurada, atualize o modelo para importar os dados.
3. Na Visão geral, confirme o total de **624.843** no recorte inicial. [Relatório de encerramento e configuração](docs/relatorios/fases/fase-5-3.md#6-configuração-atualização-e-recuperação)

### Aplicação Web

**A Web funciona localmente e ainda não está publicada online.** No Windows, prepare o ambiente Python e as dependências do frontend conforme o guia. Gere o build e inicie o servidor FastAPI. A interface abre no navegador em [127.0.0.1:8766](http://127.0.0.1:8766/). [Guia de execução e testes](web/README.md#executar-no-windows)

## Documentação

- [Escopo, fontes e decisões do projeto](docs/projeto.md)
- [Diretrizes de design](DESIGN.md)
- [Encerramento da versão Power BI](docs/relatorios/fases/fase-5-3.md) · [Homologação da versão Web](docs/relatorios/fases/fase-6-3.md)
