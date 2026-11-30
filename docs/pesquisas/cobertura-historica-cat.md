# Cobertura histórica e disponibilidade dos recursos CAT

**Consulta aos catálogos e cabeçalhos HTTP em 29/11/2026.** Os nomes e os cabeçalhos HTTP estabelecem períodos nominais e disponibilidade dos objetos. A cobertura observada nas dez amostras está na [matriz de cobertura](../dados/compatibilidade-historica-cat.md#matriz-de-cobertura-observada). O [inventário JSON](../dados/inventario-cat.json) contém IDs CKAN, URLs, formatos, datas, descrições, disponibilidade e tamanhos.

## Catálogos e método

Foram consultados os endpoints oficiais CKAN `package_show` para o [catálogo histórico](https://dadosabertos.inss.gov.br/api/3/action/package_show?id=60982ce4-0258-49be-bebc-c1ff5309ba4b) e o [catálogo atual](https://dadosabertos.inss.gov.br/api/3/action/package_show?id=e6219d53-5478-4143-bcb9-a922ee622eca), e `package_search?q=CAT` para identificar pacotes relacionados. A busca devolveu os dois conjuntos CAT e um pacote de glossários; o [recurso de glossário CAT](https://dadosabertos.inss.gov.br/api/3/action/resource_show?id=d5c33f7a-73a3-43f6-bcf5-cce07eef8c8c) foi confirmado à parte.

Os dois catálogos de microdados têm **84 recursos**, 40 no atual e 44 no histórico (43 arquivos de dados e um dicionário). Todos os 84 responderam HTTP 200 ao `HEAD` e 206 ao `GET Range: bytes=0-63`. Os tamanhos de sondagem vêm do `Content-Range`. A análise integral e o cálculo do SHA-256 foram reservados às amostras.

| Catálogo | Metadados do pacote | Recursos de dados | Formatos informados no catálogo | Bytes servidos (Content-Range) |
|---|---|---:|---|---:|
| Histórico: [Comunicação de Acidente de Trabalho – CAT](https://dadosabertos.inss.gov.br/dataset/inss-comunicacao-de-acidente-de-trabalho-cat) | criado 14/09/2021; modificado 10/06/2026 | 43 + 1 dicionário | 17 XLSX, 16 ZIP, 9 CSV e 1 formato vazio (mimetype ZIP); o dicionário é XLSX | 1.748.534.076 (dados); 1.748.544.481 incluindo dicionário |
| Atual: [Plano de Dados Abertos Jun/2023 a dez/2027](https://dadosabertos.inss.gov.br/dataset/comunicacoes-de-acidente-de-trabalho-cat-plano-de-dados-abertos-jun-2023-a-dez-2027) | criado 12/06/2023; modificado 18/11/2026 | 40 | 39 CSV, 1 ZIP | 536.037.396 |
| **Soma de objetos nos dois catálogos** | inclui itens potencialmente sobrepostos | **83 arquivos de dados + dicionário** | — | **2.284.581.877** |

A soma é volume de objetos publicados nos dois catálogos, não volume único. Ela conta a duplicação de 2012-S2 e sobreposições de período, e não deve ser usada como estimativa de armazenamento líquido. O metadado `format` não é consistente com o conteúdo em todos os recursos: por exemplo, ago/2026 está descrito como ZIP; out/2022 tem formato vazio, apesar do mimetype ZIP. A amostra da Fase 1 já mostrou que recursos marcados CSV podem entregar ZIP. Use a URL, o mimetype e a inspeção do arquivo antes de fixar um parser.

## Períodos e lacunas declaradas

| Catálogo / bloco | Cobertura declarada | Organização observada |
|---|---|---|
| Histórico, retrospectivos semestrais | jan–jun/2011 a jul–dez/2018 | 16 semestres declarados em XLSX, com dois recursos diferentes para jul–dez/2012 e dois recursos para o segundo semestre de 2018 (um deles nomeado out–dez/2018 em CSV). |
| Histórico, transição para série mensal | out–dez/2018 a mai/2023 | Um CSV para o quarto trimestre de 2018, lotes trimestrais de 2019 a jun/2022 e recursos mensais de jul/2022 a mai/2023. Cada trimestre é um único arquivo. |
| Atual | jun/2023 a set/2026 | 40 competências mensais consecutivas; não há lacuna nominal entre os recursos publicados. |
| Plano anunciado pelo catálogo atual | jun/2023 a dez/2027 | O título/designação do plano excede os recursos encontrados. Em 29/11/2026 ainda não havia recursos de out/2026 nem nov/2026, nem meses futuros até dez/2027. |

**Lacunas exatas na publicação recente:** out/2026 e nov/2026 estão ausentes da lista de recursos. Meses posteriores também não foram publicados até a data de consulta. Esta é ausência de objeto no catálogo consultado, não evidência de ausência de acidentes ou de comunicações. A série 2011–2018 tem resolução semestral e só permite essa leitura ampla pelo nome dos arquivos; não foi inspecionada competência a competência.

**Sobreposições e republicações:** há dois recursos de jul–dez/2012 no catálogo histórico, ambos com 55.386.180 bytes. O orquestrador baixou ambos e confirmou SHA-256 idêntico `8fc441ceb55ec93aacfe9435dca30ea89504ff96d8dc6700c0df0ba5ebf5ef48`. É duplicidade comprovada de objetos, não deduplicação de linhas CAT. Há ainda sobreposição declarada entre a planilha XLSX jul–dez/2018 e o CSV out–dez/2018. O período de maio/2023 está no catálogo histórico e junho/2023 no atual; esses recursos são adjacentes, não sobrepostos nominalmente. A igualdade ou diferença de conteúdo dos pares não foi testada, salvo 2012-S2.

Os metadados mostram atualização posterior à criação em fichas como jul–set/2021 e jun/2023. A API consultada não apresenta um histórico de versões nem hashes de conteúdo para os recursos CAT. O momento de alteração da ficha documenta a atualização cadastral. Uma comparação de versões do objeto exigiria observar o conteúdo servido em mais de uma coleta.

## Janelas recentes e anomalia de novembro/dezembro de 2025

Os valores abaixo são soma dos comprimentos dos recursos cujo período declarado cai na janela. Não são contagens de registros nem evidência de cobertura completa.

| Janela | Recursos | Tamanho servido | Observação |
|---|---:|---:|---|
| mai–jun/2023 | 2 | 25.980.788 bytes | Um recurso histórico de mai/2023 e um atual de jun/2023; fronteira entre catálogos sem sobreposição nominal. |
| out/2025–jan/2026 | 4 | 36.328.686 bytes | Out/2025: 22.032.045; nov/2025: 56.191; dez/2025: 36.902; jan/2026: 14.203.548 bytes. |
| set/2025–set/2026 | 13 | 217.247.661 bytes | A sequência inclui todos os meses, mas nov/dez/2025 são muito menores que os arquivos vizinhos. |
| ago/2026 | 1 | 16.123.022 bytes | Mesmo tamanho do ZIP efetivamente perfilado na Fase 1; HTTP Last-Modified é 01/10/2026. |

O recurso de **dezembro/2025** está nomeado “Comunicações de Acidente de Trabalho – CAT - Dezembro 2025”, tem URL final `D.SDA.PDA.005.CAT.202512.ZIP`, `format=CSV`, `mimetype=application/zip`, criação e alteração do recurso em 28/01/2026, e objeto de **36.902 bytes**. A ficha não chama o arquivo de complementar nem descreve uma republicação. A Fase 1 baixou e perfilou esse ZIP: 126 registros, uma única data de emissão; somente 12 registros têm ocorrência em dezembro. Uma coleta independente do orquestrador confirmou o mesmo SHA-256 do ZIP perfilado na Fase 1. Esses dados confirmam que é o mesmo objeto analisado, sem explicar por que contém tão poucos registros.

O vizinho **novembro/2025** tem **56.191 bytes**, 205 linhas e uma única data de emissão, 1º de novembro. O recurso foi cadastrado em 26/12/2025 e a ficha não informa complemento, correção ou republicação. Os 205 registros aparecem, com todos os valores iguais, no lote de outubro. Dezembro não teve interseção exata com novembro ou janeiro. O lote de janeiro/2026 tem 53.595 linhas, todas com ocorrência em janeiro, e não fornece evidência de reposição de dezembro. Nenhum segundo recurso nominal para nov–dez/2025 foi encontrado nos catálogos consultados.

A comparação entre arquivos de mesmo layout usou todas as colunas na ordem original, com hashes transitórios das linhas decodificadas. A mesma técnica encontrou 191 linhas distintas iguais entre agosto e setembro/2026. O resultado comprova sobreposição exata nesses pares sem identificar eventos únicos ou justificar alterar a contagem. No AEPS 2025, a série nacional preliminar “Com CAT registrada” informa 78.381 para outubro, 67.131 para novembro e 61.854 para dezembro. São referências de escala, com recortes e processamento próprios. A diferença para os lotes não quantifica subnotificação. [AEPS 2025, tabela 31.1](https://www.gov.br/previdencia/pt-br/assuntos/previdencia-social/arquivos/copy_of_aeps-2025/secao-iv-2013-acidentes-do-trabalho/capitulo-31-acidentes-do-trabalho/31-1-quantidade-mensal-de-acidentes-do-trabalho-por-situacao-do-registro-e-motivo-2017-2019)

## Datas de competência, emissão, ocorrência e publicação

Os nomes e caminhos dos recursos dão um **período nominal do arquivo** (competência/recorte declarado). `created` e `metadata_modified` são datas dos metadados do CKAN, e não datas de acidente. A resposta HTTP oferece `Last-Modified` do objeto, distinto da atualização da ficha. A data de emissão CAT e a data de ocorrência só podem ser conhecidas lendo o arquivo e não são inferidas pelo nome do recurso. O período de extração também não é identificado como um corte de registros definitivo nos metadados consultados.

Para lotes sem perfil, a disponibilidade no catálogo e a cobertura interna indeterminada são registradas separadamente. Para lotes perfilados, a classificação de cobertura vem das datas internas e de suas distribuições. Em junho/2023 a ausência de coluna inequívoca de emissão exige manter essa cobertura indeterminada. [Matriz de cobertura observada](../dados/compatibilidade-historica-cat.md#matriz-de-cobertura-observada)

| Dimensão | Estado desta investigação |
|---|---|
| Período declarado do recurso | Inventariado para os 83 recursos de dados a partir do nome original e/ou nome de arquivo; campos inferidos estão marcados como tal no JSON. |
| Competências e continuidade da lista | Avaliada a partir dos nomes dos recursos; atual contínua jun/2023–set/2026 e ausência dos arquivos out–nov/2026. Lotes históricos incluem intervalos trimestrais e semestrais. |
| Tamanho do objeto remoto | Observado por Content-Range em resposta HTTP 206 para todos os 84 recursos. |
| Data de publicação/alteração CKAN | Inventariada nos metadados da API; indica cadastro/modificação da ficha, não a primeira publicação necessariamente nem uma alteração de bytes. |
| Last-Modified HTTP | Registrado no JSON quando enviado pelo servidor; pode ser distinto da modificação CKAN. |
| Emissão e ocorrência efetivas | Campos disponíveis foram perfilados em dez arquivos. Para os demais, cobertura interna indeterminada. |
| Completude estatística | Não atestada para nenhum recurso só com metadados. Arquivo disponível não prova cobertura integral; recurso ausente não prova ausência de registros. |

## Disponibilidade, dicionários e limitações

Todos os 84 recursos de dados/dicionário responderam a Range limitado, então nenhum link do inventário estava quebrado nesta consulta. O [Dicionário de dados da CAT](https://dadosabertos.inss.gov.br/api/3/action/resource_show?id=cc215c1f-76eb-4367-83d0-ea9639542fc7) é XLSX no catálogo histórico. O glossário CAT está ativo como recurso separado; o endpoint fornecido pelo catálogo respondeu HTTP 206 e reportou 10.849 bytes. O catálogo atual descreve a extração como proveniente do SUIBE, mas os metadados não estabelecem um período efetivo das datas de ocorrência ou de emissão para cada arquivo.

A disponibilidade técnica retrata a resposta na data da consulta. O conteúdo foi verificado apenas nos arquivos amostrados. A diferença entre os lotes sobrepostos de 2018 e as versões anteriores dos objetos atualizados permanecem desconhecidas. Para detectar republicação em coletas futuras, compare o SHA-256 do mesmo ID de recurso e preserve as datas de catálogo e do objeto. O ETag e as datas são indícios de versão, insuficientes para confirmar conteúdo igual ou diferente.
