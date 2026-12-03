# Fase 4.2.5 — diagnóstico geográfico das CAT

**Consulta:** 02/12/2026
**Estado:** diagnóstico agregado e pesquisa de referência; sem mudança no pipeline, no modelo semântico ou no PBIP.

## Escopo e método

Foi lido o manifesto local de qualidade e percorridas em memória as nove competências de janeiro a setembro de 2026, com os arquivos brutos referenciados por ele. As 830.893 linhas lidas reconciliaram com a soma registrada no manifesto. A agregação consultou apenas as posições de `Munic Empr` (P13), `UF Munic. Acidente` (P19) e `UF Munic. Empregador` (P20). O identificador do empregador e demais campos pessoais não foram lidos para esta análise, gravados ou exibidos. Nenhuma linha foi persistida.

Os resultados são contagens de linhas dos recursos observados, na unidade **Registros de CAT**. Arquivos mensais podem conter registros repetidos entre competências; as contagens abaixo não representam CATs, acidentes, trabalhadores ou estabelecimentos únicos. Nenhuma linha foi deduplicada. As regras de domínio e a semântica posicional seguem o [contrato de dados CAT](../dados/contrato-cat-piloto.md), e o contexto histórico consta em [compatibilidade dos leiautes](../dados/compatibilidade-historica-cat.md).

## Observações — UF de ocorrência e UF do empregador

| Campo | Domínio reconhecido | Ausente/marcador | Outro valor | Percentual reconhecido |
|---|---:|---:|---:|---:|
| UF de ocorrência (P19) | 561.033 | 268.632 | 1.228 | 67,52% |
| UF do empregador (P20) | 800.826 | 30.067 | 0 | 96,38% |

Entre os **543.983** registros em que as duas UFs pertencem ao domínio nominal, **543.937** (99,99%) têm valores diferentes e **46** (0,01%) coincidem. Três pares com contagens acima do limiar de publicação de 20 foram: São Paulo → Maranhão, 270.693; Minas Gerais → Rondônia, 76.304; Paraná → Roraima, 66.384. As setas indicam UF do empregador → UF identificada pela fonte como ocorrência. As frequências são soma de linhas dos nove recursos, sujeita às repetições entre arquivos.

A incompatibilidade é disseminada entre lotes e confirma, para o material analisado, o bloqueio já documentado para P19. **Observação:** a fonte denomina P19 como UF do acidente; os valores são válidos como nomes de UF em grande parte dos registros, mas a concordância extremamente baixa com a UF cadastral não permite tratá-los como geografia confiável. **Hipótese:** há falha sistemática de codificação, rotulagem ou geração da coluna. A evidência não identifica qual mecanismo ocorreu nem qual UF deveria substituir cada valor. Não se corrigiu, reclassificou ou imputou nenhum registro.

## Observações — município cadastral do empregador

O campo composto P13 tem prefixo numérico de seis dígitos em 830.635 registros (99,97%); 258 valores não começam por dígitos. Em 800.568 registros com prefixo numérico e UF do empregador reconhecida, os dois primeiros dígitos do prefixo concordam com o código de UF em 800.531 casos (99,995%); 37 divergem. O teste é uma verificação interna de coerência dos dois primeiros dígitos, e não uma validação do município.

O IBGE informa que seu código municipal tem **sete dígitos**, com os dois primeiros identificando a UF, e que a tabela é atualizada quando há criação, extinção ou mudança de nome de municípios. A [DTB 2025](https://www.ibge.gov.br/geociencias/organizacao-do-territorio/divisao-regional/23701-divisao-territorial-brasileira) oferece municípios, geocódigos e hierarquia territorial em arquivos ODS/XLS; a [página de códigos municipais](https://www.ibge.gov.br/explica/codigos-dos-municipios.php) descreve o formato e a atualização. Consulta em 02/12/2026. A extração oficial não foi baixada nem incorporada nesta pesquisa.

**Limite:** o prefixo numérico CAT observado tem seis dígitos, enquanto o código publicado pelo IBGE tem sete. O cruzamento feito não verifica o dígito completo, nome, vigência temporal, unicidade do município ou relação com o local em que o acidente ocorreu. A disponibilidade do código do município de ocorrência não foi encontrada no leiaute CAT recente; P13 é descrito no glossário da fonte como município da sede do empregador. Portanto, município/UF cadastrais não representam local do acidente nem residência.

## Referência oficial, disponibilidade e cobertura

| Instituição / edição | Recurso, formato e granularidade | URL e data de consulta | Evidência e limites |
|---|---|---|---|
| IBGE, Divisão Territorial Brasileira (DTB), edição 2025 | Lista municipal e hierarquia territorial com códigos; ODS/XLS e tabelas compactadas indicados pelo IBGE. | [DTB 2025](https://www.ibge.gov.br/geociencias/organizacao-do-territorio/divisao-regional/23701-divisao-territorial-brasileira) e [códigos dos municípios](https://www.ibge.gov.br/explica/codigos-dos-municipios.php), consulta em 02/12/2026. | A página do produto descreve cobertura de municípios, distritos, subdistritos e códigos, e histórico por edição. É uma referência de limites/codificação territorial, não uma fonte de ocorrência de acidentes. Não foi feita junção nem conferência nome–código de P13 nesta etapa. |
| INSS, leiaute de CAT de 27 colunas usado no piloto 2026 | Microdados publicados por competência; P13 é município do empregador, P19 é UF do município do acidente e P20 é UF do município do empregador conforme o glossário e o contrato de leitura posicional. | [Glossário oficial do recurso CAT](https://dadosabertos.inss.gov.br/api/3/action/resource_show?id=d5c33f7a-73a3-43f6-bcf5-cce07eef8c8c), consulta documental já registrada em [contrato CAT](../dados/contrato-cat-piloto.md). | Há UF de ocorrência, mas a qualidade empírica a bloqueia. Município de ocorrência não foi confirmado no leiaute recente. P13 deve manter o papel cadastral do empregador. |

## Recomendação para uma etapa futura

1. Manter P19 fora de análises e visuais geográficos até esclarecimento documental do INSS e validação por competência/layout. Não derivar, substituir ou inferir o município do acidente.
2. Se houver decisão futura de usar P13, apresentar o atributo estritamente como município cadastral da sede do empregador. Obter e arquivar uma edição da DTB com metadados (instituição, edição, URL, data, arquivo/hash e licença aplicável); validar o formato de origem, o código integral, município–nome e vigência. Manter originais e exceções identificáveis, sem fuzzy match automático.
3. Não calcular taxa de incidência por território a partir de Registros de CAT nem dividir por população municipal sem demonstrar compatibilidade entre população coberta, exposição, período e geografia.
4. Pedir esclarecimento ao INSS sobre anomalias de P19, os 37 casos de divergência de prefixo P13/P20 e a composição do campo municipal antes de promover qualquer campo para uso analítico.

Esta recomendação não altera a arquitetura vigente nem autoriza integração de geografia ao modelo.
