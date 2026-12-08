# Catálogo de medidas DAX — CAT 2026

**Inventário estrutural vigente: 69 medidas, observado em 07/12/2026.** As 68 medidas preexistentes foram preservadas; uma medida textual de apresentação, `Região brasileira`, foi acrescentada para o tooltip do Shape Map. Nenhuma medida de negócio ou denominador foi alterado. A matriz abaixo categoriza finalidade, dependências entre medidas e uso estático no PBIR. A contagem estrutural não representa avaliação no motor DAX; ausência de vínculo estático não demonstra, por si só, que uma medida seja dispensável. As descrições e execuções detalhadas mais abaixo documentam historicamente um inventário anterior de 47 medidas e não substituem a matriz atual. “Executada” indica avaliação no motor; “homologada” exige também comparação suficiente com evidência independente e nos contextos indicados. Ver os relatórios da [Fase 5.1](../relatorios/fases/fase-5-1.md) e da [Fase 5.2](../relatorios/fases/fase-5-2.md) para escopo e limites da contagem estrutural.

## Inventário e convenções

### Matriz estrutural vigente — 69 medidas

Os grupos e comentários foram lidos do TMDL. “Vínculo direto” conta visuais com referência estática no PBIR; “dependências DAX” lista medidas que citam a medida na expressão. Nomes em vínculos e dependências são verificações estruturais, não rastreamento do plano de execução do motor.

| Medida | Categoria | Grupo de finalidade | Finalidade descrita no TMDL | Dependências de medidas | Uso estático observado |
|---|---|---|---|---|---|
| `Registros de CAT` | Medida de negócio | 01 Gerais | Conta as linhas da FatoCAT no contexto atual; a unidade é registros de CAT. | — | 9 visual(is) com vínculo direto |
| `Total da publicação homologada` | Validação técnica | 99 Validação técnica | Referência técnica integral da publicação carregada, removendo todos os filtros do modelo. | `Registros de CAT` | sem vínculo estático PBIR/DAX identificado |
| `Registros elegíveis à silhueta` | Medida de negócio | 03 Anatomia | Conta os registros classificados como elegíveis e mantém outros filtros anatômicos aplicados. | `Registros de CAT` | 2 visual(is) com vínculo direto |
| `Registros não elegíveis à silhueta` | Medida de negócio | 03 Anatomia | Conta os registros fora da silhueta, preservando seus grupos de exclusão e demais filtros. | `Registros de CAT` | sem vínculo estático PBIR/DAX identificado |
| `% do contexto selecionado` | Medida de negócio | 01 Gerais | Participação da categoria no conjunto mantido pelos filtros externos ao visual; a interação deve ser validada no relatório. | `Registros de CAT` | sem vínculo estático PBIR/DAX identificado |
| `Registros no contexto sem filtro anatômico` | Medida de negócio | 03 Anatomia | Total no contexto analítico atual preservando filtros não anatômicos e removendo todos os filtros de DimAnatomia. | `Registros de CAT` | sem vínculo estático PBIR/DAX identificado |
| `% da região no contexto geral` | Medida de negócio | 03 Anatomia | Registros da categoria anatômica divididos por todos os registros do contexto, inclusive os não representáveis; remove filtros de DimAnatomia apenas do denominador. | `Registros de CAT`, `Registros no contexto sem filtro anatômico` | 1 visual(is) com vínculo direto |
| `Elegíveis no contexto sem filtro anatômico` | Medida de negócio | 03 Anatomia | Total elegível para a silhueta no contexto atual, preservando filtros não anatômicos e removendo DimAnatomia. | `Registros elegíveis à silhueta` | sem vínculo estático PBIR/DAX identificado |
| `% da região entre elegíveis` | Medida de negócio | 03 Anatomia | Participação da região somente entre registros elegíveis no mesmo contexto não anatômico; categorias não elegíveis ficam sem contribuição. | `Elegíveis no contexto sem filtro anatômico`, `Registros elegíveis à silhueta` | sem vínculo estático PBIR/DAX identificado |
| `Cobertura da silhueta` | Medida de negócio | 03 Anatomia | Registros elegíveis divididos por todos os registros do contexto não anatômico, incluindo exclusões anatômicas. | `Elegíveis no contexto sem filtro anatômico`, `Registros no contexto sem filtro anatômico` | sem vínculo estático PBIR/DAX identificado |
| `Regiões anatômicas representadas` | Medida de negócio | 03 Anatomia | Conta grupos anatômicos elegíveis com registros no contexto e na seleção atual. | `Registros elegíveis à silhueta` | sem vínculo estático PBIR/DAX identificado |
| `Registros pela data de emissão` | Medida de negócio | 02 Temporais | Conta registros filtrados pela data de emissão da CAT por meio da relação inativa com DimCalendario. | `Registros de CAT` | sem vínculo estático PBIR/DAX identificado |
| `Registros no acumulado do ano` | Medida de negócio | 02 Temporais | Acumula no ano até a última data com ocorrência disponível, sem prolongar valores por meses futuros sem dados. | `Registros de CAT` | sem vínculo estático PBIR/DAX identificado |
| `Registros acumulados no período selecionado` | Medida de negócio | 02 Temporais | Acumula registros de ocorrência até a data do contexto usando a seleção externa do calendário; meses sem registros na publicação retornam vazio. | `Registros de CAT` | sem vínculo estático PBIR/DAX identificado |
| `Registros no período anterior` | Medida de negócio | 02 Temporais | Compara somente um mês completo selecionado dentro de jan-set/2026 com o mês calendário anterior; outubro parcial, janeiro sem mês anterior homologado e períodos múltiplos ficam vazios. | `Registros de CAT` | sem vínculo estático PBIR/DAX identificado |
| `Variação absoluta contra período anterior` | Medida de negócio | 02 Temporais | Diferença de registros frente ao intervalo anterior de mesma duração; fica vazia quando a comparação não está disponível. | `Registros de CAT`, `Registros no período anterior` | sem vínculo estático PBIR/DAX identificado |
| `Variação percentual contra período anterior` | Medida de negócio | 02 Temporais | Variação absoluta dividida pelo total anterior; não calcula quando o período anterior não tem registros. | `Registros de CAT`, `Registros no período anterior`, `Variação absoluta contra período anterior` | sem vínculo estático PBIR/DAX identificado |
| `Média mensal em meses completos homologados` | Medida de negócio | 02 Temporais | Média mensal apenas quando o contexto cobre dois ou mais meses completos e consecutivos entre jan-set/2026; períodos parciais ou fora da janela ficam vazios. | `Registros de CAT` | sem vínculo estático PBIR/DAX identificado |
| `Registros com CNAE informado` | Medida de negócio | 10 Qualidade dos dados | Conta registros cujo código CNAE foi informado; não representa risco ou taxa por atividade. | `Registros de CAT` | sem vínculo estático PBIR/DAX identificado |
| `Registros sem CNAE informado` | Medida de negócio | 10 Qualidade dos dados | Conta registros sem código CNAE informado no contexto. | `Registros de CAT` | sem vínculo estático PBIR/DAX identificado |
| `% preenchimento CNAE` | Medida de negócio | 10 Qualidade dos dados | Registros com código CNAE informado divididos pelos registros do contexto sem filtro da dimensão CNAE. | `Registros com CNAE informado`, `Registros de CAT` | sem vínculo estático PBIR/DAX identificado |
| `Registros com CBO informado` | Medida de negócio | 10 Qualidade dos dados | Conta registros com código CBO informado, excluindo ausência e o marcador 000000. | `Registros de CAT` | sem vínculo estático PBIR/DAX identificado |
| `Registros com marcador CBO 000000` | Medida de negócio | 10 Qualidade dos dados | Conta separadamente ocorrências do marcador 000000 preservado no código CBO. | `Registros de CAT` | sem vínculo estático PBIR/DAX identificado |
| `Registros sem CBO informado` | Medida de negócio | 10 Qualidade dos dados | Conta registros sem código CBO informado, sem agrupar o marcador 000000 nesta medida. | `Registros de CAT` | sem vínculo estático PBIR/DAX identificado |
| `% preenchimento CBO` | Medida de negócio | 10 Qualidade dos dados | Registros com código CBO informado e diferente do marcador 000000 divididos pelo contexto sem filtro de CBO. | `Registros com CBO informado`, `Registros de CAT` | sem vínculo estático PBIR/DAX identificado |
| `Registros com sexo informado` | Medida de negócio | 06 Demografia | Conta somente categorias úteis de sexo; Sem informação, Não Informado e Indeterminado permanecem separáveis e não são imputados. | `Registros de CAT` | sem vínculo estático PBIR/DAX identificado |
| `Registros sem valor de sexo` | Medida de negócio | 06 Demografia | Conta somente registros na categoria técnica sem valor de sexo, distinta de Não Informado e Indeterminado. | `Registros de CAT` | sem vínculo estático PBIR/DAX identificado |
| `Registros com sexo Não Informado` | Medida de negócio | 06 Demografia | Conta separadamente a categoria original Não Informado. | `Registros de CAT` | sem vínculo estático PBIR/DAX identificado |
| `Registros com sexo Indeterminado` | Medida de negócio | 06 Demografia | Conta separadamente a categoria original Indeterminado. | `Registros de CAT` | sem vínculo estático PBIR/DAX identificado |
| `Registros sem informação útil de sexo` | Medida de negócio | 06 Demografia | Soma as três categorias não úteis de sexo, mantendo suas medidas detalhadas disponíveis. | `Registros com sexo Indeterminado`, `Registros com sexo Não Informado`, `Registros sem valor de sexo` | sem vínculo estático PBIR/DAX identificado |
| `% preenchimento sexo` | Medida de negócio | 06 Demografia | Registros com sexo informado divididos pelo total do contexto sem filtro da dimensão sexo. | `Registros com sexo informado`, `Registros de CAT` | sem vínculo estático PBIR/DAX identificado |
| `Registros com faixa etária informada` | Medida de negócio | 06 Demografia | Conta registros com faixa etária calculada; mantém a categoria sem informação separada. | `Registros de CAT` | sem vínculo estático PBIR/DAX identificado |
| `Registros sem faixa etária informada` | Medida de negócio | 06 Demografia | Conta registros classificados sem informação de faixa etária. | `Registros de CAT` | sem vínculo estático PBIR/DAX identificado |
| `% preenchimento faixa etária` | Medida de negócio | 06 Demografia | Registros com faixa etária calculada divididos pelo total do contexto sem filtro da dimensão etária. | `Registros com faixa etária informada`, `Registros de CAT` | sem vínculo estático PBIR/DAX identificado |
| `Registros com natureza da lesão informada` | Medida de negócio | 08 Lesões | Conta registros com categoria de natureza da lesão informada. | `Registros de CAT` | sem vínculo estático PBIR/DAX identificado |
| `% preenchimento natureza da lesão` | Medida de negócio | 10 Qualidade dos dados | Registros com natureza da lesão informada divididos pelo total do contexto sem filtro da dimensão. | `Registros com natureza da lesão informada`, `Registros de CAT` | sem vínculo estático PBIR/DAX identificado |
| `Registros com agente causador informado` | Medida de negócio | 08 Lesões | Conta registros com categoria de agente causador informada. | `Registros de CAT` | sem vínculo estático PBIR/DAX identificado |
| `% preenchimento agente causador` | Medida de negócio | 10 Qualidade dos dados | Registros com agente causador informado divididos pelo total do contexto sem filtro da dimensão. | `Registros com agente causador informado`, `Registros de CAT` | sem vínculo estático PBIR/DAX identificado |
| `Ranking anatômico por registros` | Medida de negócio | 03 Anatomia | Ordena grupos ou categorias anatômicas pela contagem conforme o atributo visível; empates são densos e categorias vazias ficam sem posição. | `Registros de CAT` | sem vínculo estático PBIR/DAX identificado |
| `Ranking CNAE por registros` | Medida de negócio | 07 Atividades econômicas | Ordena rótulos ou códigos CNAE; empates são densos e categorias vazias ficam sem posição. | `Registros de CAT` | sem vínculo estático PBIR/DAX identificado |
| `Ranking CBO por registros` | Medida de negócio | 07 Ocupações | Ordena rótulos ou códigos CBO; empates são densos e categorias vazias ficam sem posição. | `Registros de CAT` | sem vínculo estático PBIR/DAX identificado |
| `Ranking natureza da lesão por registros` | Medida de negócio | 08 Lesões | Ordena rótulos ou descrições de natureza da lesão; empates são densos e categorias vazias ficam sem posição. | `Registros de CAT` | sem vínculo estático PBIR/DAX identificado |
| `Ranking agente causador por registros` | Medida de negócio | 08 Lesões | Ordena rótulos ou descrições de agente causador; empates são densos e categorias vazias ficam sem posição. | `Registros de CAT` | sem vínculo estático PBIR/DAX identificado |
| `Registros com indicação de óbito` | Medida de negócio | 09 Gravidade | Conta registros de CAT com indicação publicada Sim; não representa óbitos únicos. | `Registros de CAT` | sem vínculo estático PBIR/DAX identificado |
| `Registros sem indicação de óbito` | Medida de negócio | 09 Gravidade | Conta registros de CAT com indicação publicada Não. | `Registros de CAT` | sem vínculo estático PBIR/DAX identificado |
| `% de registros com indicação de óbito` | Medida de negócio | 09 Gravidade | Participação dos registros com indicação Sim entre as categorias de óbito no mesmo contexto, sem contar eventos únicos. | `Registros com indicação de óbito`, `Registros de CAT` | sem vínculo estático PBIR/DAX identificado |
| `Unidade de contagem` | Interface | 11 Interface | Texto de apresentação da unidade dos indicadores do modelo. | — | sem vínculo estático PBIR/DAX identificado |
| `HTML \| Cartão de registros de CAT` | Interface | 11 Interface | Apresentação HTML do cartão de registros; usa a medida de negócio existente e informa quando não há registros no contexto. | `Registros de CAT` | 1 visual(is) com vínculo direto |
| `HTML \| Cartão de cobertura da silhueta` | Interface | 11 Interface | Apresentação HTML da cobertura; testa ausência no contexto sem filtro anatômico, alinhado ao denominador da medida homologada. | `Cobertura da silhueta`, `Registros no contexto sem filtro anatômico` | 1 visual(is) com vínculo direto |
| `HTML \| Cartão de registros elegíveis à silhueta` | Interface | 11 Interface | Apresentação HTML da contagem elegível; usa a medida anatômica existente e mantém o contexto recebido. | `Registros de CAT`, `Registros elegíveis à silhueta` | 1 visual(is) com vínculo direto |
| `HTML \| Cartão de registros não elegíveis à silhueta` | Interface | 11 Interface | Apresentação HTML da contagem fora da silhueta; usa a classificação anatômica publicada sem recalculá-la. | `Registros de CAT`, `Registros não elegíveis à silhueta` | 1 visual(is) com vínculo direto |
| `% da UF no contexto não geográfico` | Medida de negócio | 04 Geografia | Participação da categoria geográfica no contexto completo, removendo apenas filtros de UF/região do empregador; ausências geográficas permanecem no denominador. | `Registros de CAT` | 1 visual(is) com vínculo direto |
| `Região brasileira` | Apresentação | 12 Apresentação | Retorna a região brasileira da UF em foco para o tooltip do Shape Map; medida de apresentação sem alterar contagens ou denominadores. | — | 1 visual(is) com vínculo direto |
| `HTML \| Metodologia \| Cobertura anatômica` | Interface | 11 Interface | Apresentação fixa da cobertura anatômica no snapshot v3, jan-set/2026, cenário B; não responde a filtros do relatório. | — | 1 visual(is) com vínculo direto |
| `HTML \| Metodologia \| Cobertura geográfica` | Interface | 11 Interface | Apresentação fixa da cobertura geográfica pela UF cadastral do empregador no snapshot v3, jan-set/2026, cenário B; não responde a filtros. | — | 1 visual(is) com vínculo direto |
| `HTML \| Metodologia \| Correspondência CBO` | Interface | 11 Interface | Apresentação fixa da correspondência CBO exata no snapshot v3, jan-set/2026, cenário B; ausências, não correspondências e marcador permanecem identificados. | — | 1 visual(is) com vínculo direto |
| `HTML \| Metodologia \| Correspondência CNAE` | Interface | 11 Interface | Apresentação fixa da atribuição CNAE por prefixo estrutural unívoco no snapshot v3, jan-set/2026, cenário B; ausências e falhas de correspondência não são imputadas. | — | 1 visual(is) com vínculo direto |
| `HTML \| Metodologia \| Fluxo de dados` | Interface | 11 Interface | Infográfico fixo das seis etapas de proveniência e tratamento da análise; apresenta o processo documentado, sem interação com filtros. | — | sem vínculo estático PBIR/DAX identificado |
| `HTML \| Metodologia \| Resumo fonte` | Interface | 11 Interface | Cartão HTML estático com a fonte primária do bloco superior de Metodologia. | — | 1 visual(is) com vínculo direto |
| `HTML \| Metodologia \| Resumo período` | Interface | 11 Interface | Cartão HTML estático com o período analítico do bloco superior de Metodologia. | — | 1 visual(is) com vínculo direto |
| `HTML \| Metodologia \| Resumo registros` | Interface | 11 Interface | Cartão HTML estático com a unidade e total de registros no bloco superior de Metodologia. | — | 1 visual(is) com vínculo direto |
| `HTML \| Metodologia \| Resumo composição` | Interface | 11 Interface | Cartão HTML estático com a composição analítica do bloco superior de Metodologia. | — | 1 visual(is) com vínculo direto |
| `HTML \| Metodologia \| Etapa 01` | Interface | 11 Interface | Cartão HTML independente de uma etapa do fluxo metodológico; o conteúdo é fixo. | — | 1 visual(is) com vínculo direto |
| `HTML \| Metodologia \| Etapa 02` | Interface | 11 Interface | Cartão HTML independente de uma etapa do fluxo metodológico; o conteúdo é fixo. | — | 1 visual(is) com vínculo direto |
| `HTML \| Metodologia \| Etapa 03` | Interface | 11 Interface | Cartão HTML independente de uma etapa do fluxo metodológico; o conteúdo é fixo. | — | 1 visual(is) com vínculo direto |
| `HTML \| Metodologia \| Etapa 04` | Interface | 11 Interface | Cartão HTML independente de uma etapa do fluxo metodológico; o conteúdo é fixo. | — | 1 visual(is) com vínculo direto |
| `HTML \| Metodologia \| Etapa 05` | Interface | 11 Interface | Cartão HTML independente de uma etapa do fluxo metodológico; o conteúdo é fixo. | — | 1 visual(is) com vínculo direto |
| `HTML \| Metodologia \| Etapa 06` | Interface | 11 Interface | Cartão HTML independente de uma etapa do fluxo metodológico; o conteúdo é fixo. | — | 1 visual(is) com vínculo direto |
| `HTML \| Filtros aplicados` | Interface | 11 Interface | Apresenta apenas filtros diretos dos campos dos segmentadores; FILTERS evita contar reduções indiretas por relacionamentos. DAX não distingue segmentador de seleção em gráfico quando ambos filtram a mesma coluna. | — | 2 visual(is) com vínculo direto |

- Comparação histórica da versão com 47 medidas: 4 preservadas, 43 criadas e 0 removidas; esse resultado não descreve o inventário atual de 69 medidas.
- O grão da `FatoCAT` é um registro da publicação analítica. `COUNTROWS(FatoCAT)` conta registros de CAT e preserva as repetições da composição B; não representa acidentes ou trabalhadores únicos.
- A data do acidente usa a relação ativa do calendário. A emissão usa a relação inativa, ativada por `USERELATIONSHIP`.
- As duas participações anatômicas e a cobertura removem `DimAnatomia` de seus denominadores e mantêm os filtros não anatômicos. Uma seleção deliberada de região afeta o numerador, mas não o denominador. O motor não distingue a origem/intenção da seleção anatômica; interação com visuais será validada na Fase 4.2.
- `% do contexto selecionado` usa `ALLSELECTED()` sem coluna e depende da consulta/interações do relatório. Seu resultado não define sozinho quais filtros são “externos” para toda configuração visual.
- `DIVIDE` retorna BLANK se o denominador for zero ou ausente. Categorias sem linhas também aparecem como BLANK; interpretar isso como contexto sem registro/categoria, nunca como inexistência de acidentes.
- A comparação contra mês anterior exige mês completo em jan–set/2026 e mês anterior completo dentro da janela homologada. Janeiro não tem mês anterior homologado; outubro é parcial. A média exige dois ou mais meses completos e consecutivos nessa janela. O YTD e o acumulado selecionado são medidas distintas; ambos ficam vazios quando não há registros.
- Categorias de ausência, desconhecidas e marcadores permanecem distintas conforme as dimensões. CBO 000000 não conta como código CBO preenchido. Não há imputação demográfica.
- Rankings são densos (`DENSE`) e respeitam o contexto de seleção definido na expressão. A posição observada para uma categoria não mede risco; contagens de CAT não têm denominador de exposição compatível.

## Evidências históricas do inventário de 47 medidas

Os resultados e tempos abaixo pertencem à versão histórica com **47 medidas**, executada em uma cópia carregada. Não são evidência de execução do inventário atual de 69 medidas. Consultas agregadas e de ranking foram executadas; refresh observado: 26,5 s. Tempos daquela rodada variaram de 15,6 a 250,9 ms, sem controle de cache nem repetição estatística.

A referência Python independente confirma os recortes principais, elegibilidade e filtros de referência (integral 624.852; elegíveis 525.070; fora 99.782; ocorrência jan–set 624.843; outubro 9; emissão jan–set 624.653; Mãos 174.701; CNAE 8610 56.402; CBO 322205 39.898; Feminino 225.233; CNAE ausente 21.897). No contexto integral também foram reconciliados: CNAE informado/ausente 602.955/21.897; CBO informado/marcador 624.846/6, sem ausência observada; sexo útil 585.907, Não Informado 37.856 e Indeterminado 1.089; faixa etária informada/ausente 586.996/37.856; natureza informada/ausente 624.846/6; agente informado/ausente 620.722/4.130; indicação de óbito Sim/Não 2.699/622.153. As participações de tipo e preenchimento foram recalculadas dessas contagens. Outros resultados abaixo foram observados em DAX; a reconciliação Python específica continua pendente salvo quando identificada expressamente.

Os tempos acima não são um benchmark comparável. O refresh desta cópia foi aproximadamente 26,5 s; a fase anterior mediu outro conjunto e método. Evitar concluir que uma medida isolada causa o tempo do refresh.

## Medidas por grupo

### 01 Gerais

#### `Registros de CAT`

- **Finalidade:** Conta as linhas da fato no contexto aplicado, preservando o grão de um registro da publicação.
- **Formato:** `#,0`
- **Dependências:** Nenhuma medida explícita.
- **Contexto de filtro:** Preserva os filtros recebidos, salvo alterações expressas na fórmula.
- **Denominador:** Não se aplica.
- **Limitações:** A unidade é registro de CAT; não interpretar como eventos ou pessoas únicas.
- **Exemplo de uso:** Usar em cartão ou visual com a categoria dimensional pertinente.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** Integral 624.852; jan–set 624.843; outubro 9; série mensal e contexto sem registros também executados.
- **Homologação:** Reconciliação independente e DAX coincidem nos recortes integrais, jan–set, outubro e filtros de referência; contexto vazio retorna BLANK.

```DAX
COUNTROWS(FatoCAT)
```

#### `% do contexto selecionado`

- **Finalidade:** Divide os registros da categoria pelos registros mantidos por ALLSELECTED no contexto da consulta.
- **Formato:** `0.0%;-0.0%;-`
- **Dependências:** `[Registros de CAT]`
- **Contexto de filtro:** Preserva os filtros recebidos, salvo alterações expressas na fórmula.
- **Denominador:** `CALCULATE([Registros de CAT], ALLSELECTED())`.
- **Limitações:** A unidade é registro de CAT; não interpretar como eventos ou pessoas únicas.
- **Exemplo de uso:** Usar em cartão ou visual com a categoria dimensional pertinente.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** Participação por tipo: Típico 71,13%; Trajeto 26,06%; Doença 2,82%.
- **Homologação:** Contagens Python e DAX coincidem: Típico 444.426, Trajeto 162.818 e Doença 17.608. As participações recalculadas das contagens são 71,13%, 26,06% e 2,82%; interações visuais pendentes.

```DAX
DIVIDE([Registros de CAT], CALCULATE([Registros de CAT], ALLSELECTED()))
```

### 99 Validação técnica

#### `Total da publicação homologada`

- **Finalidade:** Mostra o total técnico da publicação carregada, removendo todos os filtros do modelo.
- **Formato:** `#,0`
- **Dependências:** `[Registros de CAT]`
- **Contexto de filtro:** Remove todos os filtros do modelo.
- **Denominador:** Não se aplica.
- **Limitações:** Referência técnica da publicação, não substitui o total no recorte filtrado.
- **Exemplo de uso:** Usar em cartão/consulta técnica de reconciliação.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** 624.852 no contexto integral.
- **Homologação:** Reconciliação de referência confirmada para o total da composição B.

```DAX
CALCULATE([Registros de CAT], REMOVEFILTERS())
```

### 03 Anatomia

#### `Registros elegíveis à silhueta`

- **Finalidade:** Conta os registros cuja categoria anatômica foi marcada como representável na silhueta.
- **Formato:** `#,0`
- **Dependências:** `[Registros de CAT]`
- **Contexto de filtro:** Contexto anatômico aplicado ao numerador; denominadores das medidas percentuais removem a dimensão anatômica e mantêm filtros não anatômicos.
- **Denominador:** Não se aplica.
- **Limitações:** Filtros anatômicos deliberados e cruzados não podem ser distinguidos pela medida; validar interações. Categorias não representáveis permanecem fora da silhueta.
- **Exemplo de uso:** Usar junto a região/grupo anatômico e ao recorte temporal ou demográfico escolhido.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** Integral 525.070; jan–set 525.062; outubro 8.
- **Homologação:** Agregação independente Python e DAX coincidem nesses recortes.

```DAX
CALCULATE([Registros de CAT], KEEPFILTERS(DimAnatomia[regiao_visualizavel] = TRUE()))
```

#### `Registros não elegíveis à silhueta`

- **Finalidade:** Conta os registros classificados fora da silhueta, mantendo seus grupos de exclusão.
- **Formato:** `#,0`
- **Dependências:** `[Registros de CAT]`
- **Contexto de filtro:** Contexto anatômico aplicado ao numerador; denominadores das medidas percentuais removem a dimensão anatômica e mantêm filtros não anatômicos.
- **Denominador:** Não se aplica.
- **Limitações:** Filtros anatômicos deliberados e cruzados não podem ser distinguidos pela medida; validar interações. Categorias não representáveis permanecem fora da silhueta.
- **Exemplo de uso:** Usar junto a região/grupo anatômico e ao recorte temporal ou demográfico escolhido.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** Integral 99.782; jan–set 99.781; outubro 1.
- **Homologação:** Agregação independente Python e DAX coincidem nesses recortes.

```DAX
CALCULATE([Registros de CAT], KEEPFILTERS(DimAnatomia[regiao_visualizavel] = FALSE()))
```

#### `Registros no contexto sem filtro anatômico`

- **Finalidade:** Conta registros após remover todos os filtros de DimAnatomia e preservar os demais filtros.
- **Formato:** `#,0`
- **Dependências:** `[Registros de CAT]`
- **Contexto de filtro:** Contexto anatômico aplicado ao numerador; denominadores das medidas percentuais removem a dimensão anatômica e mantêm filtros não anatômicos.
- **Denominador:** Não se aplica.
- **Limitações:** Filtros anatômicos deliberados e cruzados não podem ser distinguidos pela medida; validar interações. Categorias não representáveis permanecem fora da silhueta.
- **Exemplo de uso:** Usar junto a região/grupo anatômico e ao recorte temporal ou demográfico escolhido.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** Denominador geral sob Mãos: 624.852; sob Mãos + Feminino: 225.233. No contexto combinado Mãos + Pés, CNAE 8610 e Feminino, total 21.874 e denominador geral 42.844; DAX = Python.
- **Homologação:** A Python independente e o DAX coincidem no contexto combinado Mãos + Pés, CNAE 8610 e Feminino: 21.874 registros e denominador geral 42.844; seleção anatômica ainda exige teste de interação visual.

```DAX
CALCULATE([Registros de CAT], REMOVEFILTERS(DimAnatomia))
```

#### `% da região no contexto geral`

- **Finalidade:** Calcula a participação da categoria anatômica em todos os registros do contexto não anatômico.
- **Formato:** `0.0%;-0.0%;-`
- **Dependências:** `[Registros de CAT]`, `[Registros no contexto sem filtro anatômico]`
- **Contexto de filtro:** Contexto anatômico aplicado ao numerador; denominadores das medidas percentuais removem a dimensão anatômica e mantêm filtros não anatômicos.
- **Denominador:** `[Registros no contexto sem filtro anatômico]`.
- **Limitações:** Filtros anatômicos deliberados e cruzados não podem ser distinguidos pela medida; validar interações. Categorias não representáveis permanecem fora da silhueta.
- **Exemplo de uso:** Usar junto a região/grupo anatômico e ao recorte temporal ou demográfico escolhido.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** Mãos: 27,96% geral; Mãos + Feminino: 26,08%. No contexto Mãos + Pés, CNAE 8610 e Feminino: DAX e Python 21.874/42.844 = 51,05%, arredondado a duas casas.
- **Homologação:** DAX e Python coincidem nas contagens do contexto combinado e o percentual calculado é 51,05%. Testar origem dos filtros anatômicos na prototipação.

```DAX
DIVIDE([Registros de CAT], [Registros no contexto sem filtro anatômico])
```

#### `Elegíveis no contexto sem filtro anatômico`

- **Finalidade:** Conta registros elegíveis após remover DimAnatomia e preservar os filtros restantes.
- **Formato:** `#,0`
- **Dependências:** `[Registros elegíveis à silhueta]`
- **Contexto de filtro:** Contexto anatômico aplicado ao numerador; denominadores das medidas percentuais removem a dimensão anatômica e mantêm filtros não anatômicos.
- **Denominador:** Não se aplica.
- **Limitações:** Filtros anatômicos deliberados e cruzados não podem ser distinguidos pela medida; validar interações. Categorias não representáveis permanecem fora da silhueta.
- **Exemplo de uso:** Usar junto a região/grupo anatômico e ao recorte temporal ou demográfico escolhido.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** Denominador elegível sob Mãos: 525.070; sob Mãos + Feminino: 185.246. No contexto Mãos + Pés, CNAE 8610 e Feminino, o denominador elegível é 37.161; DAX = Python.
- **Homologação:** Python e DAX coincidem no contexto combinado Mãos + Pés, CNAE 8610 e Feminino: denominador elegível 37.161.

```DAX
CALCULATE([Registros elegíveis à silhueta], REMOVEFILTERS(DimAnatomia))
```

#### `% da região entre elegíveis`

- **Finalidade:** Calcula a participação da região entre os registros elegíveis no contexto não anatômico.
- **Formato:** `0.0%;-0.0%;-`
- **Dependências:** `[Registros elegíveis à silhueta]`, `[Elegíveis no contexto sem filtro anatômico]`
- **Contexto de filtro:** Contexto anatômico aplicado ao numerador; denominadores das medidas percentuais removem a dimensão anatômica e mantêm filtros não anatômicos.
- **Denominador:** `[Elegíveis no contexto sem filtro anatômico]`.
- **Limitações:** Filtros anatômicos deliberados e cruzados não podem ser distinguidos pela medida; validar interações. Categorias não representáveis permanecem fora da silhueta.
- **Exemplo de uso:** Usar junto a região/grupo anatômico e ao recorte temporal ou demográfico escolhido.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** Mãos: 33,27% entre elegíveis; Mãos + Feminino: 31,70%. No contexto Mãos + Pés, CNAE 8610 e Feminino: DAX e Python 21.874/37.161 = 58,86%, arredondado a duas casas.
- **Homologação:** DAX e Python coincidem nas contagens do contexto combinado e o percentual calculado é 58,86%. Testar origem dos filtros anatômicos na prototipação.

```DAX
DIVIDE([Registros elegíveis à silhueta], [Elegíveis no contexto sem filtro anatômico])
```

#### `Cobertura da silhueta`

- **Finalidade:** Calcula a parcela de registros elegíveis entre todos os registros do contexto não anatômico.
- **Formato:** `0.0%;-0.0%;-`
- **Dependências:** `[Elegíveis no contexto sem filtro anatômico]`, `[Registros no contexto sem filtro anatômico]`
- **Contexto de filtro:** Contexto anatômico aplicado ao numerador; denominadores das medidas percentuais removem a dimensão anatômica e mantêm filtros não anatômicos.
- **Denominador:** `[Registros no contexto sem filtro anatômico]`.
- **Limitações:** Filtros anatômicos deliberados e cruzados não podem ser distinguidos pela medida; validar interações. Categorias não representáveis permanecem fora da silhueta.
- **Exemplo de uso:** Usar junto a região/grupo anatômico e ao recorte temporal ou demográfico escolhido.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** 84,03% integral; contexto sem registros retorna BLANK.
- **Homologação:** Contagens do numerador e denominador reconciliadas independentemente; o percentual integral de 84,03% foi observado no motor. Contexto sem registros retorna BLANK.

```DAX
DIVIDE([Elegíveis no contexto sem filtro anatômico], [Registros no contexto sem filtro anatômico])
```

#### `Regiões anatômicas representadas`

- **Finalidade:** Conta grupos anatômicos elegíveis com pelo menos um registro no contexto e seleção atuais.
- **Formato:** `#,0`
- **Dependências:** `[Registros elegíveis à silhueta]`
- **Contexto de filtro:** Contexto anatômico aplicado ao numerador; denominadores das medidas percentuais removem a dimensão anatômica e mantêm filtros não anatômicos.
- **Denominador:** Não se aplica.
- **Limitações:** Filtros anatômicos deliberados e cruzados não podem ser distinguidos pela medida; validar interações. Categorias não representáveis permanecem fora da silhueta.
- **Exemplo de uso:** Usar junto a região/grupo anatômico e ao recorte temporal ou demográfico escolhido.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** 11 grupos com registros no contexto integral.
- **Homologação:** Resultado observado no motor; seleções múltiplas e interações visuais ainda pendentes.

```DAX
COUNTROWS(FILTER(ALLSELECTED(DimAnatomia[grupo_anatomico]), CALCULATE([Registros elegíveis à silhueta]) > 0))
```

#### `Ranking anatômico por registros`

- **Finalidade:** Classifica grupos anatômicos ou descrições visíveis pela contagem de registros, com empates densos.
- **Formato:** `#,0`
- **Dependências:** `[Registros de CAT]`
- **Contexto de filtro:** Contexto anatômico aplicado ao numerador; denominadores das medidas percentuais removem a dimensão anatômica e mantêm filtros não anatômicos.
- **Denominador:** Não se aplica.
- **Limitações:** Filtros anatômicos deliberados e cruzados podem mudar os candidatos e não são diferenciados pela medida. Ranking por descrição em hierarquia de grupos ainda requer validação visual. A captura preliminar com posição 1 para todos é obsoleta; resultado corrigido foi reproduzido e revisado.
- **Exemplo de uso:** Usar junto a região/grupo anatômico e ao recorte temporal ou demográfico escolhido.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** Consulta corrigida por grupo e ordem confirmou os 17 grupos, com Mãos 1 (174.701), Pés 2 (79.038), Braços 3 (64.846) e Cabeça 4 (64.639); Python confirma as contagens. O ranking por descrição também foi executado.
- **Homologação:** Consulta corrigida e posições dos 17 grupos observadas; revisão independente verificou a relação um a um entre grupo e ordem. Testar o ranking por descrição em hierarquias e com filtros anatômicos externos na Fase 4.2.

```DAX
VAR RegistrosAtuais = [Registros de CAT]
VAR GrupoEmEscopo = ISINSCOPE(DimAnatomia[grupo_anatomico])
VAR CategoriaEmEscopo = ISINSCOPE(DimAnatomia[parte_corpo_original])
RETURN
IF(
NOT ISBLANK(RegistrosAtuais),
SWITCH(
TRUE(),
CategoriaEmEscopo, RANKX(ALLSELECTED(DimAnatomia), [Registros de CAT], , DESC, DENSE),
GrupoEmEscopo, RANKX(ALLSELECTED(DimAnatomia[grupo_anatomico], DimAnatomia[OrdemAnatomica]), [Registros de CAT], , DESC, DENSE),
BLANK()
)
)
```

### 02 Temporais

#### `Registros pela data de emissão`

- **Finalidade:** Conta registros usando a relação inativa entre data de emissão e calendário.
- **Formato:** `#,0`
- **Dependências:** `[Registros de CAT]`
- **Contexto de filtro:** Calendário por data de ocorrência, salvo medida pela emissão. Filtros de calendário seguem a expressão DAX.
- **Denominador:** Não se aplica.
- **Limitações:** Comparação/média somente em meses completos homologados jan–set/2026; outubro parcial e janeiro sem mês anterior homologado ficam sem comparação. Seleções descontínuas ou sem linhas podem retornar BLANK.
- **Exemplo de uso:** Usar por AnoMes; ler ocorrência e emissão como papéis temporais distintos.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** 624.653 emissões de janeiro a setembro.
- **Homologação:** Reconciliação DAX e agregação independente para o papel da data de emissão.

```DAX
CALCULATE([Registros de CAT], USERELATIONSHIP(FatoCAT[data_emissao_cat], DimCalendario[Data]))
```

#### `Registros no acumulado do ano`

- **Finalidade:** Acumula registros desde 1º de janeiro até a data contextual, limitada à última ocorrência disponível.
- **Formato:** `#,0`
- **Dependências:** `[Registros de CAT]`
- **Contexto de filtro:** Calendário por data de ocorrência, salvo medida pela emissão. Filtros de calendário seguem a expressão DAX.
- **Denominador:** Não se aplica.
- **Limitações:** Comparação/média somente em meses completos homologados jan–set/2026; outubro parcial e janeiro sem mês anterior homologado ficam sem comparação. Seleções descontínuas ou sem linhas podem retornar BLANK.
- **Exemplo de uso:** Usar por AnoMes; ler ocorrência e emissão como papéis temporais distintos.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** Por mês: jan 69.676; fev 139.275; mar 213.438; abr 287.062; mai 362.192; jun 435.385; jul 499.301; ago 566.312; set 624.843; out 624.852. Sem registros retorna BLANK.
- **Homologação:** Executada na cópia final por mês e em contexto sem dados. A série corresponde aos totais mensais observados; comparação independente específica do acumulado não está documentada.

```DAX
VAR RegistrosNoContextoAtual = [Registros de CAT]
VAR DataFinalContexto = MAX(DimCalendario[Data])
VAR DataMaximaDisponivel = CALCULATE(MAX(FatoCAT[data_acidente]), REMOVEFILTERS(DimCalendario))
VAR DataFinalYTD = MIN(DataFinalContexto, DataMaximaDisponivel)
RETURN
IF(
NOT ISBLANK(RegistrosNoContextoAtual) && NOT ISBLANK(DataFinalYTD),
CALCULATE(
[Registros de CAT],
FILTER(
ALL(DimCalendario),
DimCalendario[Data] >= DATE(YEAR(DataFinalYTD), 1, 1)
&& DimCalendario[Data] <= DataFinalYTD
)
)
)
```

#### `Registros acumulados no período selecionado`

- **Finalidade:** Acumula registros de ocorrência até a data atual dentro das datas selecionadas externamente.
- **Formato:** `#,0`
- **Dependências:** `[Registros de CAT]`
- **Contexto de filtro:** Calendário por data de ocorrência, salvo medida pela emissão. Filtros de calendário seguem a expressão DAX.
- **Denominador:** Não se aplica.
- **Limitações:** Comparação/média somente em meses completos homologados jan–set/2026; outubro parcial e janeiro sem mês anterior homologado ficam sem comparação. Seleções descontínuas ou sem linhas podem retornar BLANK.
- **Exemplo de uso:** Usar por AnoMes; ler ocorrência e emissão como papéis temporais distintos.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** Série jan–out chega a 624.843 em setembro e 624.852 em outubro; novembro sem dados retorna BLANK.
- **Homologação:** Executada no motor. Seleção descontínua e períodos sem registros também testados; reconciliação independente específica da medida pendente.

```DAX
VAR DataFinal = MAX(DimCalendario[Data])
VAR DatasSelecionadas = ALLSELECTED(DimCalendario)
VAR RegistrosNoContextoAtual = [Registros de CAT]
RETURN
IF(NOT ISBLANK(RegistrosNoContextoAtual), CALCULATE([Registros de CAT], FILTER(DatasSelecionadas, DimCalendario[Data] <= DataFinal)))
```

#### `Registros no período anterior`

- **Finalidade:** Retorna o total do mês calendário anterior para um único mês completo comparável.
- **Formato:** `#,0`
- **Dependências:** `[Registros de CAT]`
- **Contexto de filtro:** Calendário por data de ocorrência, salvo medida pela emissão. Filtros de calendário seguem a expressão DAX.
- **Denominador:** Não se aplica.
- **Limitações:** Comparação/média somente em meses completos homologados jan–set/2026; outubro parcial e janeiro sem mês anterior homologado ficam sem comparação. Seleções descontínuas ou sem linhas podem retornar BLANK.
- **Exemplo de uso:** Usar por AnoMes; ler ocorrência e emissão como papéis temporais distintos.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** Janeiro e outubro parcial retornam BLANK; fevereiro–setembro comparam com o mês calendário anterior; seleção jan+mar e meses múltiplos sem comparação retornam BLANK.
- **Homologação:** Contextos temporais exercitados no motor; comparação independente específica pendente.

```DAX
VAR DatasAtuais = VALUES(DimCalendario[Data])
VAR QuantidadeDias = COUNTROWS(DatasAtuais)
VAR DataInicial = MINX(DatasAtuais, DimCalendario[Data])
VAR DataFinal = MAXX(DatasAtuais, DimCalendario[Data])
VAR MesesNoIntervalo = DATEDIFF(EOMONTH(DataInicial, 0), EOMONTH(DataFinal, 0), MONTH) + 1
VAR MesUnico = MesesNoIntervalo = 1
VAR PeriodoCompleto =
QuantidadeDias > 0
&& MesUnico
&& DataInicial = DATE(YEAR(DataInicial), MONTH(DataInicial), 1)
&& DataFinal = EOMONTH(DataFinal, 0)
&& QuantidadeDias = DATEDIFF(DataInicial, DataFinal, DAY) + 1
&& DISTINCTCOUNT(DimCalendario[AnoMes]) = MesesNoIntervalo
VAR JanelaHomologada = DataInicial >= DATE(2026, 1, 1) && DataFinal <= DATE(2026, 9, 30)
VAR InicioAnterior = EOMONTH(DataInicial, -2) + 1
VAR FimAnterior = EOMONTH(DataInicial, -1)
VAR AnteriorNaJanela = InicioAnterior >= DATE(2026, 1, 1) && FimAnterior <= DATE(2026, 9, 30)
VAR ResultadoAnterior =
IF(
PeriodoCompleto && JanelaHomologada && AnteriorNaJanela,
CALCULATE(
[Registros de CAT],
REMOVEFILTERS(DimCalendario),
DATESBETWEEN(DimCalendario[Data], InicioAnterior, FimAnterior)
)
)
RETURN
IF(NOT ISBLANK(ResultadoAnterior) && ResultadoAnterior > 0, ResultadoAnterior)
```

#### `Variação absoluta contra período anterior`

- **Finalidade:** Calcula a diferença de registros entre o mês completo atual e o mês anterior disponível.
- **Formato:** `#,0;-#,0;-`
- **Dependências:** `[Registros no período anterior]`, `[Registros de CAT]`
- **Contexto de filtro:** Calendário por data de ocorrência, salvo medida pela emissão. Filtros de calendário seguem a expressão DAX.
- **Denominador:** Não se aplica.
- **Limitações:** Comparação/média somente em meses completos homologados jan–set/2026; outubro parcial e janeiro sem mês anterior homologado ficam sem comparação. Seleções descontínuas ou sem linhas podem retornar BLANK.
- **Exemplo de uso:** Usar por AnoMes; ler ocorrência e emissão como papéis temporais distintos.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** Janeiro e outubro retornam BLANK; fevereiro–setembro retornam diferenças; seleção descontínua retorna BLANK.
- **Homologação:** Contextos temporais exercitados no motor; comparação independente específica pendente.

```DAX
VAR Anterior = [Registros no período anterior]
VAR Atual = [Registros de CAT]
RETURN IF(NOT ISBLANK(Atual) && NOT ISBLANK(Anterior), Atual - Anterior)
```

#### `Variação percentual contra período anterior`

- **Finalidade:** Divide a variação absoluta pelo total do mês anterior comparável.
- **Formato:** `0.0%;-0.0%;-`
- **Dependências:** `[Registros no período anterior]`, `[Registros de CAT]`, `[Variação absoluta contra período anterior]`
- **Contexto de filtro:** Calendário por data de ocorrência, salvo medida pela emissão. Filtros de calendário seguem a expressão DAX.
- **Denominador:** Não se aplica.
- **Limitações:** Comparação/média somente em meses completos homologados jan–set/2026; outubro parcial e janeiro sem mês anterior homologado ficam sem comparação. Seleções descontínuas ou sem linhas podem retornar BLANK.
- **Exemplo de uso:** Usar por AnoMes; ler ocorrência e emissão como papéis temporais distintos.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** Janeiro e outubro retornam BLANK; fevereiro–setembro retornam percentuais; seleção descontínua retorna BLANK.
- **Homologação:** Contextos temporais exercitados no motor; comparação independente específica pendente.

```DAX
VAR Anterior = [Registros no período anterior]
VAR Atual = [Registros de CAT]
RETURN IF(NOT ISBLANK(Atual) && NOT ISBLANK(Anterior), DIVIDE([Variação absoluta contra período anterior], Anterior))
```

#### `Média mensal em meses completos homologados`

- **Finalidade:** Calcula a média de registros por mês em uma seleção de pelo menos dois meses completos consecutivos da janela homologada.
- **Formato:** `#,0.0`
- **Dependências:** `[Registros de CAT]`
- **Contexto de filtro:** Calendário por data de ocorrência, salvo medida pela emissão. Filtros de calendário seguem a expressão DAX.
- **Denominador:** Não se aplica.
- **Limitações:** Comparação/média somente em meses completos homologados jan–set/2026; outubro parcial e janeiro sem mês anterior homologado ficam sem comparação. Seleções descontínuas ou sem linhas podem retornar BLANK.
- **Exemplo de uso:** Usar por AnoMes; ler ocorrência e emissão como papéis temporais distintos.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** Jan–set: 69.427 registros por mês.
- **Homologação:** Resultado executado no motor. Verificação independente específica da média e outros intervalos pendente.

```DAX
VAR DatasAtuais = VALUES(DimCalendario[Data])
VAR QuantidadeDias = COUNTROWS(DatasAtuais)
VAR DataInicial = MINX(DatasAtuais, DimCalendario[Data])
VAR DataFinal = MAXX(DatasAtuais, DimCalendario[Data])
VAR MesesNoIntervalo = DATEDIFF(EOMONTH(DataInicial, 0), EOMONTH(DataFinal, 0), MONTH) + 1
VAR PeriodoCompleto =
QuantidadeDias > 0
&& DataInicial = DATE(YEAR(DataInicial), MONTH(DataInicial), 1)
&& DataFinal = EOMONTH(DataFinal, 0)
&& QuantidadeDias = DATEDIFF(DataInicial, DataFinal, DAY) + 1
&& DISTINCTCOUNT(DimCalendario[AnoMes]) = MesesNoIntervalo
VAR JanelaHomologada = DataInicial >= DATE(2026, 1, 1) && DataFinal <= DATE(2026, 9, 30)
RETURN
IF(PeriodoCompleto && JanelaHomologada && MesesNoIntervalo > 1, DIVIDE([Registros de CAT], MesesNoIntervalo))
```

### 10 Qualidade dos dados

#### `Registros com CNAE informado`

- **Finalidade:** Conta registros cuja situação do código CNAE está classificada como informada.
- **Formato:** `#,0`
- **Dependências:** `[Registros de CAT]`
- **Contexto de filtro:** A situação do campo define o numerador; percentuais retiram filtro da dimensão correspondente no denominador.
- **Denominador:** Não se aplica.
- **Limitações:** Preenchimento não atesta validade substantiva nem risco. Ausências e marcadores seguem separados.
- **Exemplo de uso:** Usar com dimensão do campo e período para inspecionar completude observada.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** 602.955 no contexto integral.
- **Homologação:** Python e DAX coincidem: 602.955 registros com CNAE informado no snapshot.

```DAX
CALCULATE([Registros de CAT], KEEPFILTERS(DimCNAE[SituacaoCodigo] = "Informado"))
```

#### `Registros sem CNAE informado`

- **Finalidade:** Conta registros cuja situação do código CNAE é ausência.
- **Formato:** `#,0`
- **Dependências:** `[Registros de CAT]`
- **Contexto de filtro:** A situação do campo define o numerador; percentuais retiram filtro da dimensão correspondente no denominador.
- **Denominador:** Não se aplica.
- **Limitações:** Preenchimento não atesta validade substantiva nem risco. Ausências e marcadores seguem separados.
- **Exemplo de uso:** Usar com dimensão do campo e período para inspecionar completude observada.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** 21.897 no contexto integral.
- **Homologação:** Python e DAX coincidem: 602.955 informados e 21.897 ausentes; preenchimento recalculado é 96,4957%.

```DAX
CALCULATE([Registros de CAT], KEEPFILTERS(DimCNAE[SituacaoCodigo] = "Ausente"))
```

#### `% preenchimento CNAE`

- **Finalidade:** Divide registros com CNAE informado pelo total do contexto sem filtro da dimensão CNAE.
- **Formato:** `0.0%;-0.0%;-`
- **Dependências:** `[Registros com CNAE informado]`, `[Registros de CAT]`
- **Contexto de filtro:** A situação do campo define o numerador; percentuais retiram filtro da dimensão correspondente no denominador.
- **Denominador:** `CALCULATE([Registros de CAT], REMOVEFILTERS(DimCNAE))`.
- **Limitações:** Preenchimento não atesta validade substantiva nem risco. Ausências e marcadores seguem separados.
- **Exemplo de uso:** Usar com dimensão do campo e período para inspecionar completude observada.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** 96,4957% no contexto integral.
- **Homologação:** Python (602.955/624.852) e DAX coincidem em 96,4957% no integral.

```DAX
DIVIDE([Registros com CNAE informado], CALCULATE([Registros de CAT], REMOVEFILTERS(DimCNAE)))
```

#### `Registros com CBO informado`

- **Finalidade:** Conta códigos CBO informados, excluindo ausência e o marcador 000000.
- **Formato:** `#,0`
- **Dependências:** `[Registros de CAT]`
- **Contexto de filtro:** A situação do campo define o numerador; percentuais retiram filtro da dimensão correspondente no denominador.
- **Denominador:** Não se aplica.
- **Limitações:** Preenchimento não atesta validade substantiva nem risco. Ausências e marcadores seguem separados.
- **Exemplo de uso:** Usar com dimensão do campo e período para inspecionar completude observada.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** 624.846 no contexto integral.
- **Homologação:** Python e DAX coincidem em 624.846 códigos informados no integral; os seis códigos 000000 ficam fora desta contagem.

```DAX
CALCULATE([Registros de CAT], KEEPFILTERS(DimCBO[SituacaoCodigo] = "Código informado"))
```

#### `Registros com marcador CBO 000000`

- **Finalidade:** Conta separadamente os registros com o marcador CBO 000000.
- **Formato:** `#,0`
- **Dependências:** `[Registros de CAT]`
- **Contexto de filtro:** A situação do campo define o numerador; percentuais retiram filtro da dimensão correspondente no denominador.
- **Denominador:** Não se aplica.
- **Limitações:** Preenchimento não atesta validade substantiva nem risco. Ausências e marcadores seguem separados.
- **Exemplo de uso:** Usar com dimensão do campo e período para inspecionar completude observada.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** 6 no contexto integral.
- **Homologação:** Python e DAX coincidem: seis registros com o marcador 000000, separado de códigos informados e ausências.

```DAX
CALCULATE([Registros de CAT], KEEPFILTERS(DimCBO[SituacaoCodigo] = "Marcador 000000"))
```

#### `Registros sem CBO informado`

- **Finalidade:** Conta registros com código CBO ausente; não inclui o marcador 000000.
- **Formato:** `#,0`
- **Dependências:** `[Registros de CAT]`
- **Contexto de filtro:** A situação do campo define o numerador; percentuais retiram filtro da dimensão correspondente no denominador.
- **Denominador:** Não se aplica.
- **Limitações:** Preenchimento não atesta validade substantiva nem risco. Ausências e marcadores seguem separados.
- **Exemplo de uso:** Usar com dimensão do campo e período para inspecionar completude observada.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** A consulta retorna BLANK; não há registros na categoria de código ausente no snapshot.
- **Homologação:** BLANK no motor e nenhuma categoria CBO ausente na publicação verificada; ausência não é observada neste snapshot.

```DAX
CALCULATE([Registros de CAT], KEEPFILTERS(DimCBO[SituacaoCodigo] = "Código ausente"))
```

#### `% preenchimento CBO`

- **Finalidade:** Divide CBOs preenchidos e diferentes de 000000 pelo total sem filtro da dimensão CBO.
- **Formato:** `0.0%;-0.0%;-`
- **Dependências:** `[Registros com CBO informado]`, `[Registros de CAT]`
- **Contexto de filtro:** A situação do campo define o numerador; percentuais retiram filtro da dimensão correspondente no denominador.
- **Denominador:** `CALCULATE([Registros de CAT], REMOVEFILTERS(DimCBO))`.
- **Limitações:** Preenchimento não atesta validade substantiva nem risco. Ausências e marcadores seguem separados.
- **Exemplo de uso:** Usar com dimensão do campo e período para inspecionar completude observada.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** 99,9990% no contexto integral; cálculo independente (624.846/624.852), marcador 000000 fora do numerador.
- **Homologação:** Python e DAX coincidem: 624.846/624.852 = 99,9990%; o marcador 000000 fica fora do numerador.

```DAX
DIVIDE([Registros com CBO informado], CALCULATE([Registros de CAT], REMOVEFILTERS(DimCBO)))
```

#### `% preenchimento natureza da lesão`

- **Finalidade:** Divide registros com natureza de lesão informada pelo total sem filtro da dimensão correspondente.
- **Formato:** `0.0%;-0.0%;-`
- **Dependências:** `[Registros com natureza da lesão informada]`, `[Registros de CAT]`
- **Contexto de filtro:** A situação do campo define o numerador; percentuais retiram filtro da dimensão correspondente no denominador.
- **Denominador:** `CALCULATE([Registros de CAT], REMOVEFILTERS(DimNaturezaLesao))`.
- **Limitações:** Preenchimento não atesta validade substantiva nem risco. Ausências e marcadores seguem separados.
- **Exemplo de uso:** Usar com dimensão do campo e período para inspecionar completude observada.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** 99,9990% no contexto integral (624.846/624.852).
- **Homologação:** Python e DAX coincidem: 624.846/624.852 = 99,9990% no integral.

```DAX
DIVIDE([Registros com natureza da lesão informada], CALCULATE([Registros de CAT], REMOVEFILTERS(DimNaturezaLesao)))
```

#### `% preenchimento agente causador`

- **Finalidade:** Divide registros com agente informado pelo total sem filtro da dimensão correspondente.
- **Formato:** `0.0%;-0.0%;-`
- **Dependências:** `[Registros com agente causador informado]`, `[Registros de CAT]`
- **Contexto de filtro:** A situação do campo define o numerador; percentuais retiram filtro da dimensão correspondente no denominador.
- **Denominador:** `CALCULATE([Registros de CAT], REMOVEFILTERS(DimAgenteCausador))`.
- **Limitações:** Preenchimento não atesta validade substantiva nem risco. Ausências e marcadores seguem separados.
- **Exemplo de uso:** Usar com dimensão do campo e período para inspecionar completude observada.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** 99,3390% no contexto integral (620.722/624.852).
- **Homologação:** Python e DAX coincidem: 620.722/624.852 = 99,3390% no integral.

```DAX
DIVIDE([Registros com agente causador informado], CALCULATE([Registros de CAT], REMOVEFILTERS(DimAgenteCausador)))
```

### 06 Demografia

#### `Registros com sexo informado`

- **Finalidade:** Conta somente as categorias Feminino e Masculino, consideradas úteis para este indicador.
- **Formato:** `#,0`
- **Dependências:** `[Registros de CAT]`
- **Contexto de filtro:** Filtros demográficos e não demográficos são mantidos; percentuais removem a dimensão do campo apenas no denominador.
- **Denominador:** Não se aplica.
- **Limitações:** Não imputa ausência. Sem informação, Não Informado e Indeterminado não são intercambiáveis; preenchimento reduzido não prova mudança real de perfil.
- **Exemplo de uso:** Exibir contagem útil, categorias sem informação e preenchimento com o período.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** 585.907 no contexto integral.
- **Homologação:** Python e DAX coincidem: Feminino + Masculino = 585.907 registros no integral.

```DAX
CALCULATE(
[Registros de CAT],
KEEPFILTERS(DimSexo[Rotulo] <> "Sem informação"),
KEEPFILTERS(DimSexo[Rotulo] <> "Não Informado"),
KEEPFILTERS(DimSexo[Rotulo] <> "Indeterminado")
)
```

#### `Registros sem valor de sexo`

- **Finalidade:** Conta o estado técnico de ausência de valor na dimensão sexo.
- **Formato:** `#,0`
- **Dependências:** `[Registros de CAT]`
- **Contexto de filtro:** Filtros demográficos e não demográficos são mantidos; percentuais removem a dimensão do campo apenas no denominador.
- **Denominador:** Não se aplica.
- **Limitações:** Não imputa ausência. Sem informação, Não Informado e Indeterminado não são intercambiáveis; preenchimento reduzido não prova mudança real de perfil.
- **Exemplo de uso:** Exibir contagem útil, categorias sem informação e preenchimento com o período.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** BLANK; não há registros na categoria técnica “Sem informação” no contexto integral.
- **Homologação:** BLANK no motor e ausência técnica não observada no snapshot; “Não Informado” e “Indeterminado” são categorias distintas.

```DAX
CALCULATE([Registros de CAT], KEEPFILTERS(DimSexo[Rotulo] = "Sem informação"))
```

#### `Registros com sexo Não Informado`

- **Finalidade:** Conta separadamente a categoria publicada Não Informado.
- **Formato:** `#,0`
- **Dependências:** `[Registros de CAT]`
- **Contexto de filtro:** Filtros demográficos e não demográficos são mantidos; percentuais removem a dimensão do campo apenas no denominador.
- **Denominador:** Não se aplica.
- **Limitações:** Não imputa ausência. Sem informação, Não Informado e Indeterminado não são intercambiáveis; preenchimento reduzido não prova mudança real de perfil.
- **Exemplo de uso:** Exibir contagem útil, categorias sem informação e preenchimento com o período.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** 37.856 no contexto integral.
- **Homologação:** Python e DAX coincidem: 37.856 registros na categoria publicada Não Informado.

```DAX
CALCULATE([Registros de CAT], KEEPFILTERS(DimSexo[Rotulo] = "Não Informado"))
```

#### `Registros com sexo Indeterminado`

- **Finalidade:** Conta separadamente a categoria publicada Indeterminado.
- **Formato:** `#,0`
- **Dependências:** `[Registros de CAT]`
- **Contexto de filtro:** Filtros demográficos e não demográficos são mantidos; percentuais removem a dimensão do campo apenas no denominador.
- **Denominador:** Não se aplica.
- **Limitações:** Não imputa ausência. Sem informação, Não Informado e Indeterminado não são intercambiáveis; preenchimento reduzido não prova mudança real de perfil.
- **Exemplo de uso:** Exibir contagem útil, categorias sem informação e preenchimento com o período.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** 1.089 no contexto integral.
- **Homologação:** Python e DAX coincidem: 1.089 registros na categoria publicada Indeterminado.

```DAX
CALCULATE([Registros de CAT], KEEPFILTERS(DimSexo[Rotulo] = "Indeterminado"))
```

#### `Registros sem informação útil de sexo`

- **Finalidade:** Agrega a ausência técnica, Não Informado e Indeterminado sem imputar categoria.
- **Formato:** `#,0`
- **Dependências:** `[Registros sem valor de sexo]`, `[Registros com sexo Não Informado]`, `[Registros com sexo Indeterminado]`
- **Contexto de filtro:** Filtros demográficos e não demográficos são mantidos; percentuais removem a dimensão do campo apenas no denominador.
- **Denominador:** Não se aplica.
- **Limitações:** Não imputa ausência. Sem informação, Não Informado e Indeterminado não são intercambiáveis; preenchimento reduzido não prova mudança real de perfil.
- **Exemplo de uso:** Exibir contagem útil, categorias sem informação e preenchimento com o período.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** 38.945, soma de Sem informação, Não Informado e Indeterminado.
- **Homologação:** Python e DAX coincidem: 37.856 Não Informado + 1.089 Indeterminado = 38.945; não há ausência técnica observada.

```DAX
[Registros sem valor de sexo] + [Registros com sexo Não Informado] + [Registros com sexo Indeterminado]
```

#### `% preenchimento sexo`

- **Finalidade:** Divide registros nas categorias Feminino e Masculino pelo total sem filtro da dimensão sexo.
- **Formato:** `0.0%;-0.0%;-`
- **Dependências:** `[Registros com sexo informado]`, `[Registros de CAT]`
- **Contexto de filtro:** Filtros demográficos e não demográficos são mantidos; percentuais removem a dimensão do campo apenas no denominador.
- **Denominador:** `CALCULATE([Registros de CAT], REMOVEFILTERS(DimSexo))`.
- **Limitações:** Não imputa ausência. Sem informação, Não Informado e Indeterminado não são intercambiáveis; preenchimento reduzido não prova mudança real de perfil.
- **Exemplo de uso:** Exibir contagem útil, categorias sem informação e preenchimento com o período.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** 93,7673% no contexto integral.
- **Homologação:** Python e DAX coincidem: 585.907/624.852 = 93,7673% no integral; recortes temporais ainda precisam ser comparados.

```DAX
DIVIDE([Registros com sexo informado], CALCULATE([Registros de CAT], REMOVEFILTERS(DimSexo)))
```

#### `Registros com faixa etária informada`

- **Finalidade:** Conta registros com faixa etária disponível e calculada no preparo dos dados.
- **Formato:** `#,0`
- **Dependências:** `[Registros de CAT]`
- **Contexto de filtro:** Filtros demográficos e não demográficos são mantidos; percentuais removem a dimensão do campo apenas no denominador.
- **Denominador:** Não se aplica.
- **Limitações:** Não imputa ausência. Sem informação, Não Informado e Indeterminado não são intercambiáveis; preenchimento reduzido não prova mudança real de perfil.
- **Exemplo de uso:** Exibir contagem útil, categorias sem informação e preenchimento com o período.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** 586.996 no contexto integral.
- **Homologação:** Python e DAX coincidem: 586.996 registros com faixa etária calculada.

```DAX
CALCULATE([Registros de CAT], KEEPFILTERS(DimFaixaEtaria[Rotulo] <> "Sem informação"))
```

#### `Registros sem faixa etária informada`

- **Finalidade:** Conta registros classificados como Sem informação na dimensão faixa etária.
- **Formato:** `#,0`
- **Dependências:** `[Registros de CAT]`
- **Contexto de filtro:** Filtros demográficos e não demográficos são mantidos; percentuais removem a dimensão do campo apenas no denominador.
- **Denominador:** Não se aplica.
- **Limitações:** Não imputa ausência. Sem informação, Não Informado e Indeterminado não são intercambiáveis; preenchimento reduzido não prova mudança real de perfil.
- **Exemplo de uso:** Exibir contagem útil, categorias sem informação e preenchimento com o período.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** 37.856 no contexto integral.
- **Homologação:** Python e DAX coincidem: 37.856 registros sem faixa etária calculada.

```DAX
CALCULATE([Registros de CAT], KEEPFILTERS(DimFaixaEtaria[Rotulo] = "Sem informação"))
```

#### `% preenchimento faixa etária`

- **Finalidade:** Divide registros com faixa calculada pelo total sem filtro da dimensão faixa etária.
- **Formato:** `0.0%;-0.0%;-`
- **Dependências:** `[Registros com faixa etária informada]`, `[Registros de CAT]`
- **Contexto de filtro:** Filtros demográficos e não demográficos são mantidos; percentuais removem a dimensão do campo apenas no denominador.
- **Denominador:** `CALCULATE([Registros de CAT], REMOVEFILTERS(DimFaixaEtaria))`.
- **Limitações:** Não imputa ausência. Sem informação, Não Informado e Indeterminado não são intercambiáveis; preenchimento reduzido não prova mudança real de perfil.
- **Exemplo de uso:** Exibir contagem útil, categorias sem informação e preenchimento com o período.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** 93,9416% no contexto integral.
- **Homologação:** Python e DAX coincidem: 586.996/624.852 = 93,9416% no integral.

```DAX
DIVIDE([Registros com faixa etária informada], CALCULATE([Registros de CAT], REMOVEFILTERS(DimFaixaEtaria)))
```

### 08 Lesões

#### `Registros com natureza da lesão informada`

- **Finalidade:** Conta registros com categoria de natureza da lesão diferente do estado de ausência.
- **Formato:** `#,0`
- **Dependências:** `[Registros de CAT]`
- **Contexto de filtro:** Segue filtros dimensionais de natureza da lesão ou agente causador.
- **Denominador:** Não se aplica.
- **Limitações:** Contagens e rankings preservam categorias publicadas; não são taxas de risco.
- **Exemplo de uso:** Usar com categoria publicada e, se necessário, região, tipo ou período.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** 624.846 no contexto integral.
- **Homologação:** Python e DAX coincidem: 624.846 informados e seis ausentes; preenchimento integral 99,9990%.

```DAX
CALCULATE([Registros de CAT], KEEPFILTERS(DimNaturezaLesao[Rotulo] <> "Sem informação"))
```

#### `Registros com agente causador informado`

- **Finalidade:** Conta registros com categoria de agente causador diferente do estado de ausência.
- **Formato:** `#,0`
- **Dependências:** `[Registros de CAT]`
- **Contexto de filtro:** Segue filtros dimensionais de natureza da lesão ou agente causador.
- **Denominador:** Não se aplica.
- **Limitações:** Preenchimento não atesta validade substantiva nem risco. A ausência é um estado publicado; preserve categorias desconhecidas.
- **Exemplo de uso:** Usar com categoria publicada e, se necessário, região, tipo ou período.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** 620.722 no contexto integral.
- **Homologação:** Python e DAX coincidem: 620.722 registros com agente informado e 4.130 ausentes.

```DAX
CALCULATE([Registros de CAT], KEEPFILTERS(DimAgenteCausador[Rotulo] <> "Sem informação"))
```

#### `Ranking natureza da lesão por registros`

- **Finalidade:** Classifica categorias de natureza da lesão pela contagem, respeitando a seleção dimensional.
- **Formato:** `#,0`
- **Dependências:** `[Registros de CAT]`
- **Contexto de filtro:** Segue filtros dimensionais de natureza da lesão ou agente causador.
- **Denominador:** Não se aplica.
- **Limitações:** Contagens e rankings preservam categorias publicadas; não são taxas de risco.
- **Exemplo de uso:** Usar com categoria publicada e, se necessário, região, tipo ou período.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** Lesão Imediata em 1º (103.527); Corte/Laceração em 2º (99.062). Python confirma as contagens; fora do escopo retorna BLANK.
- **Homologação:** As contagens dos dois primeiros lugares coincidem entre Python e DAX. DENSE, filtros externos e hierarquias adicionais ainda requerem validação visual.

```DAX
VAR RegistrosAtuais = [Registros de CAT]
VAR AtributoEmEscopo = ISINSCOPE(DimNaturezaLesao[Rotulo]) || ISINSCOPE(DimNaturezaLesao[natureza_lesao_original])
RETURN IF(AtributoEmEscopo && NOT ISBLANK(RegistrosAtuais), RANKX(ALLSELECTED(DimNaturezaLesao), [Registros de CAT], , DESC, DENSE))
```

#### `Ranking agente causador por registros`

- **Finalidade:** Classifica categorias de agente causador pela contagem, respeitando a seleção dimensional.
- **Formato:** `#,0`
- **Dependências:** `[Registros de CAT]`
- **Contexto de filtro:** Segue filtros dimensionais de natureza da lesão ou agente causador.
- **Denominador:** Não se aplica.
- **Limitações:** Contagens e rankings preservam categorias publicadas; não são taxas de risco.
- **Exemplo de uso:** Usar com categoria publicada e, se necessário, região, tipo ou período.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** Motocicleta/Motoneta em 1º (53.564); Via/Rua em 2º (38.955). Python confirma as contagens; fora do escopo retorna BLANK.
- **Homologação:** As contagens dos dois primeiros lugares coincidem entre Python e DAX. Cinco agentes têm contagem unitária no snapshot; Top N pode incluir empates.

```DAX
VAR RegistrosAtuais = [Registros de CAT]
VAR AtributoEmEscopo = ISINSCOPE(DimAgenteCausador[Rotulo]) || ISINSCOPE(DimAgenteCausador[agente_causador_original])
RETURN IF(AtributoEmEscopo && NOT ISBLANK(RegistrosAtuais), RANKX(ALLSELECTED(DimAgenteCausador), [Registros de CAT], , DESC, DENSE))
```

### 07 Atividades econômicas

#### `Ranking CNAE por registros`

- **Finalidade:** Classifica categorias CNAE visíveis pela contagem de registros, sem interpretar a posição como risco.
- **Formato:** `#,0`
- **Dependências:** `[Registros de CAT]`
- **Contexto de filtro:** Segue filtros do modelo e a seleção de rótulo/código CNAE na expressão.
- **Denominador:** Não se aplica.
- **Limitações:** Ranking por contagens não é risco econômico; empate denso e categoria sem registros requerem interpretação contextual.
- **Exemplo de uso:** Usar por CNAE ou código com filtros temporais e analíticos.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** 8610 em 1º (56.402); 4711 em 2º (25.419); ausência em 3º (21.897). Sob seleção de 8610, 8621 e 8622 ocupam 2º e 3º. Python confirma as contagens. Há 18 categorias unitárias empatadas; fora do escopo retorna BLANK.
- **Homologação:** Python e DAX coincidem nas posições e contagens destacadas. Empate mínimo denso de 18 categorias unitárias foi confirmado pelo agregado Python; Top N pode incluir categorias empatadas. Categoria ausente é estado, não risco.

```DAX
VAR RegistrosAtuais = [Registros de CAT]
VAR AtributoEmEscopo = ISINSCOPE(DimCNAE[Rotulo]) || ISINSCOPE(DimCNAE[cnae_codigo])
RETURN IF(AtributoEmEscopo && NOT ISBLANK(RegistrosAtuais), RANKX(ALLSELECTED(DimCNAE), [Registros de CAT], , DESC, DENSE))
```

### 07 Ocupações

#### `Ranking CBO por registros`

- **Finalidade:** Classifica categorias CBO visíveis pela contagem de registros, sem interpretar a posição como risco.
- **Formato:** `#,0`
- **Dependências:** `[Registros de CAT]`
- **Contexto de filtro:** Segue filtros do modelo e seleção de rótulo/código CBO na expressão.
- **Denominador:** Não se aplica.
- **Limitações:** Ranking por contagens não é risco ocupacional; categorias sem dados podem retornar BLANK.
- **Exemplo de uso:** Usar por código ou rótulo CBO com recorte explícito.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** 322205 em 1º (39.898); 784205 em 2º (38.955). Python confirma as contagens; 215 categorias têm contagem unitária e fora do escopo retorna BLANK.
- **Homologação:** Python e DAX coincidem nas duas maiores contagens destacadas. Empates densos permanecem; 215 categorias unitárias podem ampliar um Top N.

```DAX
VAR RegistrosAtuais = [Registros de CAT]
VAR AtributoEmEscopo = ISINSCOPE(DimCBO[Rotulo]) || ISINSCOPE(DimCBO[cbo_codigo])
RETURN IF(AtributoEmEscopo && NOT ISBLANK(RegistrosAtuais), RANKX(ALLSELECTED(DimCBO), [Registros de CAT], , DESC, DENSE))
```

### 09 Gravidade

#### `Registros com indicação de óbito`

- **Finalidade:** Conta registros de CAT cujo indicador publicado de óbito contém Sim.
- **Formato:** `#,0`
- **Dependências:** `[Registros de CAT]`
- **Contexto de filtro:** Filtros analíticos são mantidos; percentual remove a coluna indicadora no denominador.
- **Denominador:** Não se aplica.
- **Limitações:** Indicação publicada em registro de CAT não representa óbito único, mortalidade ou risco.
- **Exemplo de uso:** Usar por período e tipo, rotulando como registros com indicação.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** 2.699 com “Sim” no contexto integral.
- **Homologação:** Python e DAX coincidem: 2.699 registros com Sim; a unidade é registros de CAT.

```DAX
CALCULATE([Registros de CAT], KEEPFILTERS(FatoCAT[indicador_obito_acidente] = "Sim"))
```

#### `Registros sem indicação de óbito`

- **Finalidade:** Conta registros de CAT cujo indicador publicado de óbito contém Não.
- **Formato:** `#,0`
- **Dependências:** `[Registros de CAT]`
- **Contexto de filtro:** Filtros analíticos são mantidos; percentual remove a coluna indicadora no denominador.
- **Denominador:** Não se aplica.
- **Limitações:** Indicação publicada em registro de CAT não representa óbito único, mortalidade ou risco.
- **Exemplo de uso:** Usar por período e tipo, rotulando como registros com indicação.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** 622.153 com “Não” no contexto integral.
- **Homologação:** Python e DAX coincidem: 622.153 registros com Não; a medida não conta óbitos únicos.

```DAX
CALCULATE([Registros de CAT], KEEPFILTERS(FatoCAT[indicador_obito_acidente] = "Não"))
```

#### `% de registros com indicação de óbito`

- **Finalidade:** Divide registros com indicação Sim pelo total após remover o filtro do indicador de óbito.
- **Formato:** `0.0%;-0.0%;-`
- **Dependências:** `[Registros com indicação de óbito]`, `[Registros de CAT]`
- **Contexto de filtro:** Filtros analíticos são mantidos; percentual remove a coluna indicadora no denominador.
- **Denominador:** `CALCULATE([Registros de CAT], REMOVEFILTERS(FatoCAT[indicador_obito_acidente]))`.
- **Limitações:** Indicação publicada em registro de CAT não representa óbito único, mortalidade ou risco.
- **Exemplo de uso:** Usar por período e tipo, rotulando como registros com indicação.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** 0,4319% no contexto integral (2.699/624.852).
- **Homologação:** Python e DAX coincidem: 2.699/624.852 = 0,4319% no integral. Não representa mortalidade, risco ou óbitos únicos.

```DAX
DIVIDE([Registros com indicação de óbito], CALCULATE([Registros de CAT], REMOVEFILTERS(FatoCAT[indicador_obito_acidente])))
```

### 11 Interface

#### `Unidade de contagem`

- **Finalidade:** Retorna o rótulo textual da unidade usada pelos indicadores: Registros de CAT.
- **Formato:** `Não definido`
- **Dependências:** Nenhuma medida explícita.
- **Contexto de filtro:** Preserva os filtros recebidos, salvo alterações expressas na fórmula.
- **Denominador:** Não se aplica.
- **Limitações:** A unidade é registro de CAT; não interpretar como eventos ou pessoas únicas.
- **Exemplo de uso:** Usar em cartão ou visual com a categoria dimensional pertinente.
- **Execução no motor:** Confirmada na cópia carregada da versão com 47 medidas.
- **Resultado/contexto observado:** Texto “Registros de CAT”.
- **Homologação:** Execução textual confirmada no motor.

```DAX
"Registros de CAT"
```

## Limitações e validações transferidas

A comparação independente Python reproduz as contagens-base, filtros de referência e agregados de qualidade, demografia, tipo de acidente e indicação de óbito listados acima. O contexto combinado Mãos + Pés, CNAE 8610 e Feminino também foi reconciliado independentemente. Posições selecionadas dos rankings foram comparadas com Python; a reconciliação integral de todas as posições e interações permanece pendente. A captura preliminar de ranking anatômico com posição 1 para todos é obsoleta; o resultado corrigido foi consultado e revisado independentemente.

### Checklist para a Fase 4.2

- Selecionar uma região na silhueta e conferir numerador, participação geral, participação entre elegíveis e cobertura.
- Selecionar duas ou mais regiões, limpar a seleção e confirmar que os denominadores preservam todos os registros do contexto não anatômico.
- Comparar filtros anatômicos aplicados diretamente com seleção cruzada de outro visual; definir e verificar quais interações a interface deve manter.
- Combinar período, tipo de acidente, CNAE, CBO, sexo, faixa etária, natureza e agente, verificando que filtros não anatômicos permanecem nos denominadores.
- Conferir categorias não representáveis, desconhecidas, ausência e contextos sem registros; verificar BLANK versus zero sem inferir inexistência de acidentes.
- Testar rankings anatômicos por grupo e descrição em hierarquias, empates, filtros externos e seleção anatômica; testar também dimensões CNAE, CBO, natureza e agente nas colunas efetivamente usadas pelo visual.
- Verificar os dois denominadores em cartões e visuais cruzados, inclusive ao limpar filtros e ao alternar entre ocorrência e emissão.
- Testar interação dos cartões com a silhueta e demais visuais, e ausência de dupla contagem quando uma região bilateral aparecer em vistas frontal e dorsal.

Essas validações dependem da página e das interações visuais, que ainda não foram construídas.

### Validações analíticas ainda pendentes

- Reconciliar percentuais anatômicos e rankings com agregados independentes quando a ordenação e as seleções externas estiverem definidas; os totais de preenchimento, demografia, natureza, agente, óbito e tipo já foram comparados ao Python no contexto integral.
- Comparar acumulados e médias com séries Python em intervalos adicionais e em meses parciais, respeitando a janela homologada e a cauda parcial de outubro.
- Repetir medições em condições controladas, com cache e execuções identificados, antes de orientar otimização.

A unidade continua **Registros de CAT**. Ausência de registros na publicação não demonstra inexistência de acidentes; rankings e contagens não expressam risco.


### 04 Geografia

#### `% da UF no contexto não geográfico`

- **Finalidade:** calcula a participação da categoria geográfica atual no total de registros do contexto analítico, incluindo os registros sem UF.
- **Formato:** `0.0%;-0.0%;-`
- **Dependências:** `[Registros de CAT]`.
- **Contexto de filtro:** mantém período, tipo de acidente, CNAE, CBO e as demais dimensões; remove apenas os filtros de `DimUFEmpregador` no denominador.
- **Denominador:** `CALCULATE([Registros de CAT], REMOVEFILTERS(DimUFEmpregador))`.
- **Limitações:** representa UF/região cadastral do empregador, não localização do acidente. O filtro geográfico deve vir da dimensão `DimUFEmpregador`; filtros diretos aplicados às colunas de fato não são removidos por esta fórmula.
- **Exemplo de uso:** tooltip do Shape Map agrupado por UF, mantendo no denominador as CAT sem informação geográfica.
- **Execução no motor:** pendente de abertura da página UF no Power BI Desktop.
- **Reconciliação independente:** no contexto jan–set/2026, SP = 210.843 / 624.843 = 33,7434%, arredondado para 33,7%; total do denominador inclui 22.439 registros sem UF.
- **Homologação:** validação estrutural da expressão e reconciliação aritmética independentes concluídas; execução DAX e interação visual pendentes.

```DAX
DIVIDE(
    [Registros de CAT],
    CALCULATE([Registros de CAT], REMOVEFILTERS(DimUFEmpregador))
)
```

## Dimensões v3 integradas

CBO e CNAE do empregador expõem descrições oficiais com fallback para rótulos originais; UF/região descreve a localização cadastral do empregador, não a ocorrência. A integração v3 não alterou as medidas existentes. O usuário confirmou manualmente a atualização do PBIP principal com snapshot v3, funcionamento dos filtros e ausência de perda de funcionalidade anterior. Essa aprovação geral não confirma individualmente cada cenário. Consulte o [relatório](../relatorios/fases/fase-4-2-5.md) e o [inventário de referências](../pesquisas/fase-4-2-5-referencias.md).
