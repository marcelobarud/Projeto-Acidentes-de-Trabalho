# Projeto de análise de acidentes de trabalho

## Objetivo

Analisar a distribuição dos registros de acidente de trabalho por parte do corpo atingida e investigar os recortes com maior volume. O painel terá uma silhueta selecionável e detalhamento por período, UF da ocorrência, tipo de acidente, atividade econômica (CNAE), ocupação (CBO), natureza da lesão e agente causador, conforme a disponibilidade na CAT pública.

## Fontes

| Fonte | Papel no projeto | Acesso |
|---|---|---|
| AEAT e AEPS | Referência para totais previdenciários, séries e comparação por situação de registro. A tabela 31.11 do AEPS 2025 fornece os agregados iniciais do mockup. | [Anuários](https://www.gov.br/previdencia/pt-br/assuntos/previdencia-social/Dados-estatisticos-previdencia-social-e-inss/anuarios-da-previdencia-social/anuarios-da-previdencia-social) · [Tabela 31.11](https://www.gov.br/previdencia/pt-br/assuntos/previdencia-social/arquivos/copy_of_aeps-2025/secao-iv-2013-acidentes-do-trabalho/capitulo-31-acidentes-do-trabalho/31-11-quantidade-de-acidentes-do-trabalho-por-situacao-do-registro-e-motivo-segundo-a-parte-do-corpo-atingida-2013-2019) |
| CAT — INSS | Fonte planejada de microdados para os filtros do painel. A data do acidente e a data da emissão terão campos próprios. | [Arquivos recentes](https://dadosabertos.inss.gov.br/pt_BR/dataset/comunicacoes-de-acidente-de-trabalho-cat-plano-de-dados-abertos-jun-2023-a-jun-2025) · [Histórico](https://dadosabertos.inss.gov.br/pt_BR/dataset/inss-comunicacao-de-acidente-de-trabalho-cat) |
| Tabela 13 — eSocial | Referência para o dicionário de partes atingidas. A versão do dicionário e os valores originais precisam ser preservados. | [Tabelas do eSocial](https://www.gov.br/esocial/pt-br/documentacao-tecnica/leiautes-esocial-versao-s-1-3-nt-07-2026-rev-20-10-2026/tabelas.html) |
| SINAN e SIM — Ministério da Saúde | Fontes complementares para notificações em saúde e óbitos. Há sobreposição potencial com a CAT. As contagens devem ser interpretadas por fonte. | [SINAN](https://www.gov.br/saude/pt-br/acesso-a-informacao/sic/dados-em-transparencia-ativa/svsa/agravos-de-notificacoes/agravos-de-notificacoes) · [SIM](https://dadosabertos.saude.gov.br/dataset/sim) |
| Benefícios do INSS, RAIS e PNS | Concessões acidentárias, vínculos formais para taxas com cobertura compatível e estimativas amostrais de acidentes autorrelatados. | [Benefícios](https://www.gov.br/previdencia/pt-br/assuntos/previdencia-social/saude-e-seguranca-do-trabalhador/acidente_trabalho_incapacidade) · [RAIS](https://www.gov.br/trabalho-e-emprego/pt-br/assuntos/estatisticas-trabalho/microdados-rais-e-caged) · [PNS](https://www.ibge.gov.br/estatisticas/sociais/saude/9160-pesquisa-nacional-de-saude.html?edicao=30563&t=publicacoes) |

## Pipeline e modelo

- **Protótipo atual.** O extrator Python lê a tabela anual do AEPS, valida as somas e gera CSV e JSON. Cada linha descreve uma parte atingida e um motivo, com uma contagem agregada. O CSV carrega somente casos com CAT registrada. O AEPS 2025 contabiliza 829.297 nessa condição e 108.691 sem CAT, com parte do corpo ignorada. O gerador do PBIP incorpora o CSV ao modelo local e o visual Deneb usa a geometria de `powerbi/silhueta.json`.
- **Extração mensal planejada.** Validar primeiro dois ou três arquivos da CAT. Preservar os originais, a URL, a competência, a data da coleta e o nome do arquivo. Verificar colunas, tipos e variações entre competências. Produzir CSV UTF-8 por competência com nomes e tipos estáveis e manter os arquivos brutos fora do repositório.
- **Modelo de microdados planejado.** Usar uma tabela de registros da CAT e dimensões de data, parte do corpo, atividade econômica e ocupação. Usar a data do acidente como referência temporal inicial. O conector Pasta pode combinar os CSVs mensais.
- **Contagem.** Usar “Registros de CAT” no painel de microdados até verificar quais identificadores permitem tratar reaberturas, retificações e comunicações de óbito. A amostra do mockup usa a contagem oficial agregada “Com CAT registrada”.

## Regras para a silhueta

- A cor representa quantidade e muda conforme o motivo selecionado. As duas figuras mostram as vistas frontal e posterior quando necessário e os lados pintados compartilham a mesma contagem.
- Classificar cada categoria de origem em uma única região. Categorias múltiplas de uma região identificável podem ficar nessa região. A categoria genérica “Partes Múltiplas” fica fora da figura, assim como sistemas e aparelhos e registros sem localização da lesão.
- O percentual usa o total nacional com CAT registrada para o motivo selecionado, incluindo as categorias fora da figura. A seleção de uma região mantém esse denominador.
- O filtro por motivo recalcula os indicadores e a escala de cor. Clicar na silhueta destaca a região e filtra a tabela de detalhes, com os indicadores no contexto do motivo selecionado.
- Validar disponibilidade e preenchimento da lateralidade antes de exibir contagens distintas por lado. Para cada competência de microdados, revisar categorias sem correspondência antes de atualizar o modelo.

## Registro de decisões

| Data | Decisão | Estado |
|---|---|---|
| 2026-11-29 | Adotar Python e CSV para preparação dos dados e Power BI para o painel. | Aprovada |
| 2026-11-29 | Prototipar com agregados nacionais preliminares do AEPS 2025 e filtro por motivo. | Implementada no PBIP |
| 2026-11-29 | Usar um agrupamento anatômico inicial e manter a categoria publicada no detalhamento. | Em revisão com o mockup |
| 2026-11-29 | Conferir amostras mensais da CAT e validar a unidade de contagem, a lateralidade e o preenchimento de CNAE, CBO e localização. | Pendente |
| 2026-11-29 | Substituir o mockup web pelo PBIP, com seleção anatômica em Deneb e detalhamento nativo. | Implementada no PBIP |

Registre novas decisões na tabela com data, impacto e estado. Atualize as regras e os links nas seções correspondentes quando houver mudanças.

O tema-base CY24SU10 veio do pacote de exemplo do [Microsoft Fabric CLI](https://github.com/microsoft/fabric-cli/tree/main/src/fabric_cli/commands/fs/payloads/Blank.Report). A licença acompanha o recurso no repositório.
