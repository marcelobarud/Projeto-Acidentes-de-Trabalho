# CAT 2026 · Acidentes de trabalho

Projeto de portfólio de engenharia de dados e BI sobre acidentes de trabalho no Brasil. Dos arquivos oficiais do INSS a um modelo dimensional auditável, o projeto acompanha a mesma base em duas interfaces: Power BI Desktop e uma aplicação Web local.

O recorte principal tem **624.843 registros de Comunicação de Acidente de Trabalho (CAT)**, com ocorrência entre janeiro e setembro de 2026. A unidade de análise é o registro de CAT, não acidentes nem trabalhadores únicos. A localização no mapa é a UF cadastral do empregador, não o local do acidente.

## Fontes e referências

| Papel | Fonte |
| --- | --- |
| **Base do painel** | Microdados da CAT, obtidos dos catálogos de dados abertos do INSS. Foram auditados nove arquivos mensais de 2026. O histórico de 2011 em diante foi inventariado, mas não entra neste painel. |
| **Enriquecimento do modelo** | CBO do Ministério do Trabalho e Emprego, CNAE do IBGE/CONCLA e referências territoriais do IBGE. Os códigos de origem e os estados de correspondência são preservados. |
| **Pesquisa e contexto** | AEAT, AEPS e tabelas do eSocial, além de SINAN, SIM, RAIS, Novo Caged e PNS. A tabela 31.11 do AEPS serviu ao protótipo inicial; essas bases complementares não foram somadas à CAT no painel final. |

[Inventário e links oficiais](docs/pesquisas/fontes-oficiais.md) · [Pesquisa de fontes complementares](docs/pesquisas/fase-4-2-5-fontes.md) · [Enriquecimento do snapshot v3](docs/relatorios/fases/fase-4-2-5.md)

## Engenharia de dados: dos ZIPs ao painel

1. **Extrair e registrar a origem.** O Python usa o inventário do catálogo do INSS para baixar os ZIPs oficiais. Confere a integridade e registra o recurso, a competência, a data da coleta e o SHA-256. Se o arquivo muda na mesma URL, a nova versão é tratada separadamente.
2. **Validar e padronizar.** O pipeline verifica o leiaute de 27 colunas, tipos, ausências e contagens. Mantém separadas a competência do arquivo, a data de emissão e a data de ocorrência. Os arquivos brutos são preservados para auditoria.
3. **Tratar sobreposições com evidência.** Os nove lotes somavam **830.893 registros**. A comparação dos 27 campos e da frequência de cada combinação mostrou que maio já continha integralmente os lotes de junho e julho. A composição analítica usa sete lotes e mantém as repetições residuais, sem presumir que linhas iguais representem a mesma pessoa ou o mesmo acidente.
4. **Modelar e reconciliar.** O Python gera a tabela de fatos e as dimensões, valida as chaves e publica um snapshot versionado com manifesto. O snapshot v3 soma **624.852 registros**: **624.843** no recorte principal e nove de outubro parcial, mantidos fora da análise padrão. As duas interfaces usam esse snapshot. No Power BI, o Power Query importa e tipa os dados, e o DAX calcula as medidas; na Web, o FastAPI serve os resultados.

A passagem da base plana para o modelo dimensional reduziu de **130,4 MB para 80,9 MB** o volume de CSVs consumidos pelo Power BI na etapa medida. Esse é um resultado da engenharia de dados, separado do comparativo visual entre as interfaces. Os microdados e os snapshots operacionais não fazem parte do repositório.

[Extração e controles de qualidade](docs/arquitetura/pipeline-cat-piloto.md) · [Composição analítica](docs/governanca/composicao-analitica-cat.md) · [Modelo dimensional e medições](docs/relatorios/fases/fase-3-1-1.md)

| Power BI Desktop | Aplicação Web local |
| :--- | :--- |
| [![Visão geral do Power BI, com quatro indicadores, silhueta anatômica, série mensal e rankings](docs/portfolio/capturas/power-bi-visao-geral.png)](docs/portfolio/capturas/power-bi-visao-geral.png) | [![Visão geral da Web, com indicadores, anatomia, mapa por UF, rankings, evolução e perfil demográfico](docs/portfolio/capturas/web-visao-geral.png)](docs/portfolio/capturas/web-visao-geral.png) |
| Recorte do canvas no Power BI Desktop | Página Visão geral no navegador |

As duas versões mostram **525.062 registros elegíveis à silhueta**, **99.781 fora da silhueta** e **84,0% de cobertura anatômica** no recorte inicial.

## Comparação visual e de experiência: Power BI × Web

A comparação abaixo é qualitativa, com foco no design, na navegação e na interação. Não foi concluído um benchmark formal de desempenho entre as interfaces.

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
