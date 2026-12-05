# Fase 4.3.3 — Metodologia e fontes

**Estado:** página aprovada pelo usuário no estado atualmente salvo do PBIP; consolidação técnica e documental em 05/12/2026. A aprovação geral não confirma individualmente cada interação no Power BI Desktop. A Fase 5 não foi iniciada.

## Arquitetura do relatório

O PBIP salvo contém três páginas, nesta ordem: `Visão geral`, `UF` e `Metodologia e fontes`. A arquitetura histórica de oito páginas da proposta 4.3.0 continua preservada como histórico. Esta fase conclui a terceira página prevista na arquitetura vigente; não altera filtros nem inicia outra etapa.

## Implementação aprovada

A página `Metodologia e fontes` usa canvas de 1920 × 1200, fundo e identidade vigentes do relatório, menu lateral e os elementos metodológicos abaixo. A organização e as dimensões descritas são as do estado PBIR salvo; o usuário confirmou a versão atual após os ajustes e fez alterações manuais diretamente no relatório, preservadas nesta consolidação.

- **Quatro cartões superiores:** visuais HTML separados, alinhados à grade e às dimensões de referência da página `Visão geral`. Preservam os valores de fonte, período analítico, 624.843 registros e cenário B. Os subtítulos finais de versão, como “Snapshot v3”, foram removidos.
- **Fluxo de engenharia:** “Do dado público à análise” é uma caixa de texto independente. As seis etapas são seis visuais HTML distintos, no mesmo arranjo horizontal aprovado, sem a borda branca externa que simulava um único visual. Tipografia definida pelo usuário: identificadores 16 px, títulos 20 px e descrições 22 px.
- **Cartões de qualidade:** quatro visuais HTML independentes preservam conteúdos, medidas e ressalvas. Os subtítulos finais de versão foram removidos. Seus valores são de apresentação fixos para o recorte homologado e não respondem aos filtros das páginas analíticas.
- **Blocos inferiores:** `Período e Composição B`, `Limitações analíticas`, `Glossário` e `Fontes oficiais e referências` usam componentes nativos do Power BI em duas colunas e duas linhas, com caixas de texto, formas e hierarquia tipográfica. Quatro botões nativos preservam os links oficiais. Não há novos componentes HTML nesses blocos.

Os links mantidos são o [catálogo de CAT do INSS](https://dadosabertos.inss.gov.br/pt_BR/dataset/inss-comunicacao-de-acidente-de-trabalho-cat), os [downloads CBO/MTE](https://www.gov.br/trabalho-e-emprego/pt-br/assuntos/cbo/servicos/downloads/downloads), a [API de classes CNAE do IBGE](https://servicodados.ibge.gov.br/api/v2/cnae/classes) e a [malha estadual do IBGE 2025](https://geoftp.ibge.gov.br/organizacao_do_territorio/malhas_territoriais/malhas_municipais/municipio_2025/Brasil/BR_UF_2025.zip), usada pelo Shape Map.

Os elementos HTML da página são de apresentação. As medidas informativas dos cartões foram preservadas; não foram criadas medidas de negócio. A composição B, as ressalvas metodológicas, a distinção entre unidade “Registros de CAT” e acidentes/trabalhadores únicos, e os vínculos com fontes oficiais permanecem explícitos. A reconciliação quantitativa está na [nota de qualidade da Fase 4.3.3](../../pesquisas/fase-4-3-3-qualidade.md).

## Indicadores e ressalvas

O período analítico é janeiro a setembro de 2026, com 624.843 registros. A publicação B integral tem 624.852; nove registros com ocorrência em outubro pertencem à cauda parcial e ficam fora do período analítico.

| Indicador | Correspondentes/elegíveis | Demais registros | Percentual sobre 624.843 |
|---|---:|---:|---:|
| Silhueta anatômica | 525.062 | 99.781 fora | 84,0% |
| UF cadastral do empregador | 602.404 | 22.439 ausentes | 96,4% |
| CBO por código exato | 623.960 | 877 sem correspondência + 6 marcadores `000000` | 99,9% |
| CNAE por prefixo unívoco de classe | 602.625 | 322 sem correspondência + 21.896 ausentes | 96,4% |

Nenhuma linha foi deduplicada. O identificador disponível não valida acidentes ou trabalhadores únicos. UF é do cadastro do empregador, não o local do acidente. A correspondência CNAE é estrutural por prefixo de classe, não identifica a subclasse nem comprova a atividade exercida no evento. Para CBO, a vigência da referência por competência e a redistribuição da referência permanecem ressalvas. Ausência, marcador e falha de correspondência são estados distintos.

## Verificações de encerramento

- **Estrutura PBIR:** os 42 arquivos JSON da definição do relatório foram analisados sem erro sintático. A ordem salva contém as três páginas acordadas. A contagem estrutural é 35 visuais em Visão geral, 33 em UF e 42 em Metodologia e fontes.
- **Página Metodologia:** 14 visuais HTML (quatro cartões superiores, seis etapas e quatro cartões de qualidade), 12 caixas de texto, 12 botões de ação e 4 imagens. Todos os 14 visuais HTML estão acima da área dos quatro blocos editoriais inferiores. Os seis cartões de etapa usam os valores 16/20/22 px no TMDL. Os títulos dos quatro blocos inferiores estão em caixas de texto nativas; as quatro URLs oficiais dos botões correspondem aos endereços listados acima. Os cartões superiores e de qualidade não exibem mais o subtítulo final “Snapshot v3”.
- **Suíte Python:** `python -m unittest discover -s tests -v` — 104 testes executados, sem falhas; 1 ignorado porque o ambiente não permite criar symlink.
- **Gitleaks:** `gitleaks protect --staged --source . --redact --no-banner` — nenhum vazamento encontrado.
- **Power BI Desktop:** não foi automatizado nesta execução. A aceitação visual foi comunicada pelo usuário; as verificações automatizadas acima são estruturais e não alegam validação independente de runtime.

A configuração local do parâmetro `CaminhoPublicacaoCAT`, que contém um caminho absoluto específico desta máquina, foi excluída do commit; permanece apenas no arquivo de trabalho local. A publicação de dados e o snapshot não foram alterados por esta consolidação documental.

## Encerramento e escopo

A página aprovada permanece disponível para avaliação manual no PBIP. Este fechamento não modifica a composição visual, filtros, menu, modelo dimensional de negócio, pipeline ou snapshot, e não altera as outras páginas. O commit local e a exportação documental são registrados pela mensagem do Git e pelo manifesto emitido após o commit. Não houve push ou merge. A Fase 5 permanece planejada e não iniciada.
