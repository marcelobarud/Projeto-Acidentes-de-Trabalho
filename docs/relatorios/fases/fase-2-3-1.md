# Fase 2.3.1 — Expansão e homologação da base CAT de 2026

O usuário aprovou a janela nominal de **janeiro a setembro de 2026**. Os nove arquivos do INSS foram processados em uma publicação ativa, com **830.893 registros lidos e tratados, sem rejeições**. A homologação confirma a integridade do processamento. A ampla sobreposição entre maio, junho e julho limita a comparação de totais entre os meses.

## Ingestão e contrato

A ingestão aproveitou janeiro, cujo SHA-256 já constava no inventário, e os dois ZIPs do piloto validados no cache. Os seis recursos restantes foram baixados dos endereços oficiais já catalogados. Os nove tamanhos conferiram com o inventário. Nas seis novas coletas, o `Last-Modified` HTTP também coincidiu com a sondagem anterior. Os três hashes de referência foram confirmados e os demais passaram a ter hash calculado na coleta. Tamanho e metadados HTTP iguais, isoladamente, não demonstram igualdade de conteúdo com uma versão anterior sem hash.

Os nove arquivos têm o mesmo cabeçalho posicional de 27 colunas, codificação Windows-1252 e delimitador `;`. A ordem e as repetições de nomes foram verificadas individualmente. Foi mantido o contrato `cat-piloto-27-colunas-v1` com as regras `2026-11-29.2`. As divergências observadas concentram-se no conteúdo e na cobertura dos lotes. A auditoria da expansão acrescenta cruzamentos de qualidade sem modificar as regras de tratamento. [Contrato](../../dados/contrato-cat-piloto.md) · [Reprodução](../../arquitetura/pipeline-cat-piloto.md)

## Cobertura e sobreposição

Maio contabiliza **214.049 linhas** e contém emissões de maio a agosto. Junho contabiliza **140.513** e contém emissões de junho a agosto. Julho contabiliza **65.528** e contém emissões de julho a agosto. As ocorrências e as emissões continuam registradas em campos independentes da competência nominal.

A comparação dos 27 valores originais confirmou que **todas as 140.513 linhas de junho**, com suas multiplicidades, estão contidas em maio. **Todas as 65.528 linhas de julho** estão contidas em junho e em maio. A auditoria independente também confirmou a ordem relativa. Retiradas apenas as emissões de maio do lote de maio, a sequência restante equivale ao lote de junho. Retiradas apenas as emissões de junho do lote de junho, a sequência restante equivale ao lote de julho. São nove ZIPs com SHA-256 distintos. O objeto de maio consta como modificado em 22/09, após a criação da ficha em 25/06. A versão anterior e a intenção de substituir ou complementar outros lotes continuam indeterminadas.

Na janela, **141.266 fingerprints repetidos** envolvem **348.152 linhas**. Das **206.886 ocorrências excedentes em relação à primeira aparição**, **283** decorrem de multiplicidade dentro dos arquivos e **206.603** de presença em arquivos adicionais. Considerando somente fingerprints presentes em mais de um arquivo, são **141.098 fingerprints** e **347.800 linhas envolvidas**. Um fingerprint pode participar de vários pares. As somas por pares, portanto, não reproduzem o total global. Nenhum registro foi removido. Esses totais descrevem a incidência de linhas iguais no extrato e não identificam o número de acidentes ou trabalhadores. [Matrizes de cobertura, repetição e qualidade](../../dados/matrizes-cat-2026.md)

## Demografia e classificação anatômica

Entre janeiro e julho, nascimento diário e faixa calculável superaram 99,9% em todos os arquivos. Agosto registrou 3.788 linhas sem sexo útil e sem nascimento diário. Em setembro foram 34.002, ou 43,81% do lote. Nenhuma linha da janela com sexo útil apresentou nascimento sem precisão diária. A relação inversa não é perfeita, pois é possível haver nascimento diário com sexo indeterminado. A perda conjunta é uma limitação observada, mais acentuada no final da janela. O mecanismo de origem continua indeterminado.

A revisão por motivo encontrou, em setembro, ausência conjunta em cerca de 45,1% dos típicos, 44,7% dos registros de trajeto e 10,1% dos registros de doença. Os percentuais de agosto foram aproximadamente 5,7%, 5,9% e 1,2%. São proporções dentro de cada motivo. A sobreposição entre lotes e a composição dos extratos impedem atribuir causalidade a essas diferenças. O relatório estruturado inclui os recortes publicáveis por motivo, mês, divisão CNAE e grande grupo CBO, com supressão de estratos raros. [Qualidade estruturada](../../dados/qualidade-cat-2026.json)

Os nove lotes têm os mesmos 42 rótulos anatômicos observados no piloto. Nenhum rótulo exigiu novo alias. A silhueta comporta **698.111 registros (84,02%)**. No piloto, os **12.652** registros classificados que ficam fora da figura se dividem em **2.804** correspondências inequívocas de sistemas e **9.848** classificações amplas de membros superiores, inferiores ou tronco geral. Na janela expandida essa diferença é de **71.341 registros**. As regras preservam esses casos nos totais, sem distribuí-los artificialmente entre regiões.

## Desempenho e reexecução

| Medição no Windows | Tempo | Pico amostrado do processo Python |
|---|---:|---:|
| Ingestão de seis ZIPs e verificação dos três reutilizados | 12,56 s | — |
| Processamento incremental | 163,34 s | 622,66 MiB |
| Reexecução com ordem invertida | 14,20 s | 28,32 MiB |
| Reprocessamento completo | 196,55 s | 622,66 MiB |
| Validação da publicação ativa | 9,21 s | 23,03 MiB |

Foram **175,95 MB brutos** e **573,02 MB tratados**. A primeira ingestão mais o processamento incremental somaram cerca de 176 s. No piloto, o processamento integral levou 32,97 s, com pico de 236,84 MiB e 97,29 MB tratados. Na expansão, ler os fingerprints do cache levou 0,76 s e comparar os 36 pares, 0,47 s. A auditoria complementar levou 113,39 s, incluindo a leitura pareada de origem e saída. A retenção local de sete publicações somou 1,58 GB em CSVs. O cache operacional ocupou mais 744,49 MB. Os números descrevem a execução local e dependem do disco, CPU e conteúdos publicados.

O incremental reutilizou agosto e setembro. O processamento completo reproduziu os **nove SHA-256 de CSV** e o relatório de qualidade do pipeline byte a byte. A reexecução com ordem inversa preservou o manifesto incremental. A validação final conferiu a publicação completa e a pasta ativa com os nove CSVs esperados. Os agregados por arquivo de agosto e setembro permaneceram iguais aos da auditoria do piloto. Python e CSV foram suficientes para esta expansão. Uma janela futura exige medir o disco disponível, controlar o crescimento das publicações locais e comparar novos layouts antes da carga.

## Revisão independente

O reviewer reproduziu as sobreposições com outro algoritmo de hash e uma serialização independente. Também conferiu os hashes dos CSVs, o total anatômico e a regressão de agosto e setembro. Uma interrupção injetada no processamento preservou o manifesto anterior byte a byte, e a reexecução recuperou a janela. A revisão ajustou o denominador dos cruzamentos demográficos, acrescentou o indicador de faixa etária, protegeu cruzamentos raros e separou a repetição interna da presença em arquivos adicionais. A reconciliação dos pares usa as competências como chave, pois o pipeline e a auditoria percorrem os pares em ordens distintas.

A suíte passou com **59 testes**, incluindo os 43 do baseline. Os testes cobriram supressão de cruzamentos, precisão das datas, reconciliação das matrizes, indisponibilidade de arquivo, corrupção, layout incompatível, interrupção e retomada.

## Comparabilidade e decisões pendentes

| Dimensão ou indicador | Situação | Evidência e uso |
|---|---|---|
| Layout, quantidade de linhas e rastreabilidade | Apto para comparação técnica | Mesmo contrato e contagens reconciliadas. Competência nominal identifica o arquivo. |
| Ocorrência e emissão | Aptas com ressalvas | Datas distintas e bem preenchidas. Comparar distribuições condicionadas à publicação e sinalizar as sobreposições e as bordas da janela. |
| Tipo, parte do corpo e elegibilidade da silhueta | Aptos com ressalvas | Classificações observadas estáveis. Usar os registros de cada recorte como denominador e explicitar o que fica fora da figura. |
| CBO, CNAE, natureza da lesão, agente e óbito | Aptos com ressalvas | Campos disponíveis com qualidade documentada por mês. A validação formal dos domínios de códigos ainda é necessária para dimensões consolidadas. |
| Sexo e faixa etária | Restritos a recortes com cobertura explícita | Forte perda conjunta em agosto e setembro. Preservar estado de ausência e denominador. |
| UF e município da sede do empregador | Aptos com ressalvas cadastrais | Semântica distinta da ocorrência. Confirmar chave municipal e aplicar os controles de preenchimento. |
| UF da ocorrência, CID-10 e lateralidade | Bloqueados | A geografia da ocorrência segue sem validação. Maior preenchimento do CID-10 em algum lote não o libera. A fonte não oferece uma coluna de lateralidade. |
| Total de CAT por mês no futuro painel | Dependente de investigação | Emissão, ocorrência e publicação se sobrepõem, inclusive em lotes inteiramente contidos em outros. A cobertura populacional permanece desconhecida. |

Para a Fase 2.3.2, a prioridade é esclarecer com a fonte a composição de maio a julho e aprovar uma regra explícita de escopo de publicação para os indicadores temporais. Também é necessário validar o denominador anatômico e decidir como mostrar ausência demográfica na experiência do usuário. As conclusões desta fase se limitam aos nove recursos homologados.
