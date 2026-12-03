# Fase 4.2.5 — diagnóstico geográfico da composição B

**Data da verificação:** 03/12/2026
**Estado:** diagnóstico reproduzível e proposta de integração, sem alteração do snapshot ativo, do modelo semântico ou do PBIP.

## Escopo

A análise usou a composição **B-2026-v1**, correspondente a 624.852 Registros de CAT nos recursos nominais de janeiro a maio, agosto e setembro de 2026. O script confere o manifesto, os hashes dos sete ZIPs e as contagens do cenário B antes da leitura. Os resultados são marginais dessa composição, sem deduplicação adicional. O snapshot `snapshot-cc577a9d48b9fb090f0d2e7b` não contém P13, P19 ou P20; portanto, este diagnóstico consultou os recursos brutos selecionados pela regra B e não alterou a fato publicada.

O CSV é decodificado e analisado linha a linha em memória para validar o leiaute posicional. São consultadas somente P13 (`Munic Empr`), P19 (`UF Munic. Acidente`) e P20 (`UF Munic. Empregador`). O parser decodifica o registro integral para verificar largura, mas não consulta, agrega, persiste nem exibe os demais campos, incluindo os campos pessoais. Nenhuma linha ou identificador de empregador foi gravado. As exceções publicadas respeitam limiar mínimo de 20 registros; resultados mensais são percentuais arredondados para evitar inferência por diferença entre margens.

As posições e os papéis seguem o [contrato CAT](../dados/contrato-cat-piloto.md) e a [composição analítica](../governanca/composicao-analitica-cat.md). P13 é o município da sede do empregador; P20 é sua UF cadastral. Não representam o município do acidente, a residência do trabalhador ou o local efetivo de trabalho.

## Referências oficiais

| Referência | Edição e identificação | Hash e estado |
|---|---|---|
| IBGE — [Divisão Territorial Brasileira (DTB)](https://www.ibge.gov.br/geociencias/organizacao-do-territorio/estrutura-territorial/23701-divisao-territorialbrasileira); pacote oficial [DTB_2025.zip](https://geoftp.ibge.gov.br/organizacao_do_territorio/estrutura_territorial/divisao_territorial/2025/DTB_2025.zip) | `RELATORIO_DTB_BRASIL_2025_MUNICIPIOS.ods`; data-base 31/12/2025; lista municipal com código completo, UF e regiões imediatas/intermediárias. | ZIP SHA-256 `d077a0e48c36cf18bcc96268b4a436200c014c6b8522c1a62d894acaf39dad27`; ODS SHA-256 `a0606b9706c248138131511287e582a9293ba786096e0395192be36108d029fa`. A tabela contém 5.571 prefixos municipais de seis dígitos, todos únicos. |
| IBGE — [API de localidades/estados](https://servicodados.ibge.gov.br/api/v1/localidades/estados) | Códigos, siglas, nomes de UF e região brasileira; 27 unidades retornadas na consulta de 03/12/2026. | JSON SHA-256 `7ca1368dea3af83cba1af84ae8a7e88f1173c97586831d086cc8b3c1ba9c6596`. Códigos e nomes foram reconciliados com a DTV 2025. |

O pacote DTV, a tabela municipal extraída e o JSON de UFs ficam no cache local ignorado `data/referencias-oficiais/ibge-dtb-2025/`. Cópias temporárias anteriores foram preservadas em `data/temporarios/ibge-dtb-2025/`. O script valida o hash fixo do ZIP da edição 2025. Uma edição com hash diferente exige revisão e não é aceita silenciosamente. A referência fica em cache local; atualizações do Power BI não consultam a internet.

## Resultados — composição B

| Campo/checagem | Resultado agregado | Leitura |
|---|---:|---|
| Total da composição B | 624.852 | Reconcilia com o manifesto e as sete contagens de recurso. |
| UF cadastral P20 reconhecida pelo nome oficial | 96,41%; valores ausentes 3,59% | Os rótulos reconhecidos cobrem 27 UFs. Não foram encontrados valores fora do domínio entre os valores não ausentes. Código IBGE de UF, sigla, nome e região brasileira podem ser associados por correspondência determinística do rótulo normalizado. |
| Município P13 com código de seis dígitos e correspondência IBGE única | 602.185 (96,37% do total) | Todos os códigos de seis dígitos observados correspondem a exatamente um prefixo dos 5.571 códigos municipais IBGE de sete dígitos. Não houve colisão de prefixo. |
| Coerência código municipal–UF cadastral | Todos os 602.185 códigos P13 correspondentes concordam com P20 | O prefixo de UF do código IBGE da DTV concordou com a UF empregadora publicada em todas as linhas com código municipal utilizável. Não se substituiu P20 pelo prefixo. |
| Código P13 `000000-Ignorado` | 22.469 | Marcador de ausência, não município. |
| Outros valores P13 fora do formato esperado | 198 | Permanecem sem correspondência; não foram corrigidos nem inferidos. |
| Descrição municipal da CAT igual ou prefixo textual do nome IBGE | 582.836 (96,79% dos códigos municipais válidos) | Comparação exata após retirar apenas a sigla final de UF quando ela concorda com o código e normalizar acentos/espaços. O restante é sinalizado. |
| Descrição municipal divergente | 19.349 (3,21% dos códigos municipais válidos) | Há abreviações, truncamentos e diferenças de grafia. Não foi utilizado fuzzy match nem correção automática. O vínculo pelo código permanece separado da concordância do rótulo. |
| P19 e P20 ambos reconhecidos | 409.947 | Em apenas 39 registros os rótulos de UF coincidem; em 409.908 diferem. A coincidência corresponde a 0,0095% dos registros com ambas as UFs reconhecidas. P19 permanece bloqueada. |

### Estabilidade por competência

As taxas ficaram próximas nas sete competências selecionadas. A tabela publica somente proporções (duas casas), sem contagens mensais cruzáveis entre campos.

| Competência | P20 reconhecida | P20 ausente | Código P13 ligado à DTV | Rótulo CAT igual/prefixo do nome IBGE entre códigos ligados | Rótulo divergente entre códigos ligados |
|---|---:|---:|---:|---:|---:|
| 2026-01 | 96,44% | 3,56% | 96,38% | 96,66% | 3,34% |
| 2026-02 | 96,24% | 3,76% | 96,21% | 96,81% | 3,19% |
| 2026-03 | 96,47% | 3,53% | 96,42% | 96,72% | 3,28% |
| 2026-04 | 96,56% | 3,44% | Suprimido¹ | 96,78% | 3,22% |
| 2026-05 | 96,44% | 3,56% | 96,41% | 96,80% | 3,20% |
| 2026-08 | 96,25% | 3,75% | 96,21% | 96,80% | 3,20% |
| 2026-09 | 96,38% | 3,62% | 96,35% | 96,86% | 3,14% |

¹ Percentual da correspondência municipal suprimido por controle complementar: a diferença entre a margem de P20 reconhecida e os códigos municipais ligados ficou abaixo do limiar de 20. A taxa geral de município segue publicada no agregado B.

## Proposta de integração

1. **Integrar a UF empregadora em dimensão própria.** Mapear somente P20 que corresponda, após normalização semântica conservadora, ao nome oficial. Associar código numérico IBGE, sigla, nome e região brasileira. Preservar o valor CAT de origem e manter chaves ausentes/desconhecidas identificáveis. Os percentuais por competência são estáveis, e a associação não depende de P19 nem de imputação municipal.
2. **Integrar o município empregador por código exato para os registros correspondentes.** A correspondência observada é o prefixo de seis dígitos de um código municipal oficial de sete dígitos, com unicidade e concordância com P20 em toda a parcela codificada. Pode-se incorporar nome oficial, código completo e regiões imediata/intermediária da DTV; preservar o código e rótulo originais e um estado explícito de divergência de descrição. Não associar os marcadores `000000`, valores fora do formato ou códigos sem correspondência. As descrições divergentes precisam continuar visíveis no detalhe para auditoria; não aplicar correspondência aproximada.
3. **Manter localização da ocorrência bloqueada.** P19 tem coincidência quase nula com P20 quando ambas são nominalmente válidas. Essa comparação não demonstra qual coluna está correta nem permite substituição. A UF do empregador não deve ser exposta como UF do acidente, residência ou local de trabalho.
4. **Manter P13 e P20 separados na modelagem.** Recomenda-se dimensões/relacionamentos de empregador apropriados a cada grão, sem converter P20 em geografia de ocorrência ou derivar uma informação da outra. A chave de município poderá ficar ausente nos registros em que P13 não forneça código válido, ainda que haja uma UF P20 utilizável.

Os resultados sustentam a associação cadastral por município para códigos P13 válidos, mas não autorizam uma geografia de ocorrência nem uma taxa territorial. A atualização da referência deve ser versionada por edição, URL, data, hash e revisão de mudanças; alterações na edição ou no hash devem reaplicar os testes antes de gerar nova publicação. A integração UF/região abaixo existe somente como candidato local isolado; não foi ativada no snapshot B nem no modelo semântico.

## Candidato local UF/região

Foi materializado `data/temporarios/candidato-geografia-b-56794be90aa7/`, identidade `56794be90aa7d52aca241b433d3dbb6790d9ac94c67b1d19dde6aca7e6dc0fa2`, contrato `cat-geografia-candidato-v2`, estado `candidato_local_nao_promovido`. A base é o candidato v3 inativo `snapshot-v3-a484a1c2c059e3bb4275ebe0`. A geração não alterou esse snapshot, o ponteiro ativo ou o PBIP. A versão v2 acrescenta prova explícita de reexecução da projeção bruto→plano em cada linha.

O candidato da fato preserva os 12 atributos anteriores por linha e acrescenta `posicao_linha_origem` e `uf_empregador_key`. A chave técnica composta `(arquivo_origem, posicao_linha_origem)` é única e aponta à posição no recurso publicado; não identifica uma CAT, acidente, trabalhador ou estabelecimento único. `DimUFEmpregador` tem 27 membros oficiais e estados explícitos de ausência e não correspondência, com código IBGE, sigla, nome oficial, região brasileira e `StatusCorrespondenciaUF`. O valor P20 original e seu status por posição ficam em `AuditoriaGeografiaUF.csv`, um artefato local fora do modelo analítico e da exportação documental.

### Reconciliação individual

O materializador abre os sete ZIPs brutos da B, a publicação plana e a fato-base v3. Confere hashes, recurso, competência e ordinal. Para cada uma das 624.852 linhas, reexecuta a projeção da transformação nos 18 campos publicados, usando os mesmos helpers versionados da transformação CAT, e compara campo a campo com a linha plana. Assim, o ordinal não é a única evidência de alinhamento bruto/plano. Em seguida, reconstrói da publicação plana e das dimensões os 12 campos preexistentes da fato — datas, óbito, arquivo, anatomia e sete chaves dimensionais — e compara com a fato-base antes de anexar a geografia. O valor P20 original e o estado da correspondência no sidecar são conferidos com o mesmo ordinal do bruto. Mudança de hash, reordenação, divergência em qualquer campo projetado, chave órfã ou valor P20 fora do domínio interrompe a preparação do candidato.

A projeção reproduz `recurso_id`, ordinal, competência, datas, tipo, mapeamento anatômico, sexo, faixa etária, CNAE, CBO, natureza, agente, óbito e descrição original da parte do corpo. A data de nascimento (P24) é decodificada e consultada somente em memória para reproduzir a faixa etária; não é gravada nem exibida. Outros campos pessoais não são usados na projeção. O CSV bruto é decodificado integralmente pelo parser, portanto valores pessoais podem existir transitoriamente na memória durante a leitura, sem serem serializados para o candidato ou para evidências.

**Limite da prova:** a comparação reproduz a transformação vigente reutilizando os helpers de `scripts/cat/transformacao.py`; é uma reconciliação integral do conteúdo publicado contra a implementação atual, mas não constitui uma implementação independente da regra de transformação. Os testes unitários cobrem projeção sintética e detecção de divergência, não uma revisão semântica independente de cada regra CAT. Isso sustenta a integridade de correspondência para este candidato, não sua promoção automática à produção.

A validação reabriu os arquivos e repetiu a comparação por linha contra bruto, projeção plana, fato-base e auditoria, incluindo a reexecução dos 18 campos bruto→plano. Foram conferidas 624.852 linhas: 602.412 correspondências oficiais e 22.440 ausências, sem registros fora do domínio. Os atributos preexistentes permaneceram idênticos em cada linha; nenhuma linha foi removida, acrescentada ou multiplicada. O candidato continua local e não promovido; não houve validação no Desktop.

### Impacto e proposta de interface

| Artefato | Base v3 | Candidato | Variação |
|---|---:|---:|---:|
| FatoCAT | 80.818.733 bytes | 86.680.737 bytes | +5.862.004 bytes (+7,25%) |
| DimUFEmpregador | — | 1.651 bytes; 29 linhas | dimensão pequena |
| AuditoriaGeografiaUF | — | 66.218.897 bytes; 624.852 linhas | sidecar local, fora do modelo |

Na interface existente, a proposta é oferecer **UF do empregador** e **Região do empregador**, com hierarquia Região → UF. O relacionamento previsto é `DimUFEmpregador[Chave]` (1) → `FatoCAT[uf_empregador_key]` (*), ativo e unidirecional. Na publicação v3 integrada, `posicao_linha_origem` permanece somente na auditoria local, fora da fato e do modelo; a fato acrescenta apenas `uf_empregador_key`. Ausências aparecem como `Sem informação`. Nenhum campo é denominado UF de ocorrência, e não se cria nova página. Os indicadores existentes devem responder ao filtro cadastral sem alterar as medidas ou denominadores.

O candidato cobre apenas UF/região; P13 municipal não foi acrescentado à fato. O Desktop não foi aberto para testar relacionamento, filtro, renderização ou atualização. A promoção depende da revisão do orquestrador e da homologação manual do usuário.

## Reprodução e validações

Com Python 3.11+, execute a partir da raiz:

```powershell
python -X utf8 scripts/cat/geografia_integracao.py --raiz .
python -X utf8 scripts/cat/geografia_testes.py
python -X utf8 scripts/cat/geografia_materializacao_testes.py
```

O comando usa as referências locais em `data/referencias-oficiais/ibge-dtb-2025/`. Para atualizar explicitamente os recursos oficiais:

```powershell
python -X utf8 scripts/cat/geografia_integracao.py --raiz . --atualizar-referencias
```

O script confirma o hash e as contagens dos recursos B, os 624.852 registros, o layout posicional de 27 colunas, a assinatura DTV 2025, a unicidade dos prefixos, o domínio de 27 UFs, a correspondência cruzada DTV–API e o limiar de publicação. A saída em JSON contém somente percentuais mensais, dimensões oficiais de UF sem contagens e agregados com células maiores que o mínimo. Não grava dados de CAT ou informações pessoais.

Validações executadas em 03/12/2026: compilação Python (`py_compile`) aprovada; cinco testes unitários do diagnóstico e seis testes unitários da materialização aprovados (incluindo igualdade da projeção sintética e bloqueio de divergência sem expor valores); diagnóstico B/DTV aprovado; materialização e revalidação do candidato geográfico para 624.852 linhas; 18 campos da projeção bruto→plano reconciliados linha a linha; hashes das referências conferidos; controle de células pequenas aprovado; `git diff --check` aprovado. Nenhuma rotina do PBIP, modelo semântico ou atualização no Power BI foi executada nesta investigação.

## Limitações

- A DTV utilizada tem data-base 31/12/2025; ela não confirma a vigência histórica de um endereço cadastral no momento de cada CAT.
- O vínculo municipal se apoia no código de seis dígitos CAT e no prefixo único de um código municipal oficial de sete dígitos; o arquivo não permite validar estabelecimento, endereço ou município da ocorrência.
- Divergência de descrição em 3,21% dos códigos vinculados exige status e preservação do rótulo original. A associação pelo código não autoriza corrigir o texto fonte.
- P19 permanece tecnicamente bloqueada; a relação de discordância com P20 é evidência de qualidade, não uma resolução semântica.
- O candidato UF/região não foi promovido à publicação dimensional ativa, PBIP ou Power BI. Sua integração final depende de revisão do contrato, homologação do usuário e testes gerais da Fase 4.2.5.
- A reconciliação bruto→plano compartilha helpers com a transformação oficial atual; alterações futuras nesses helpers ou no leiaute exigem regenerar e revalidar o candidato. Não se declara liberação para produção ou promoção automática.


**Distinção da publicação integrada:** as dimensões e tamanhos acima descrevem o candidato geográfico intermediário. No snapshot v3 integrado, a fato preserva os 12 atributos anteriores e acrescenta somente `uf_empregador_key`; o ordinal permanece exclusivamente na auditoria local ignorada, que não é importada pelo Power BI nem exportada.
