# Estratégia de equivalência analítica

## Modelo de consulta e propagação

- A unidade é **Registros de CAT**, uma linha publicada de FatoCAT. Preservar as repetições residuais da Composição B. Usar chaves da estrela, com cardinalidade muitos-para-um e filtro da dimensão para a fato. Testar a unicidade das dimensões e a integridade referencial para impedir multiplicação ou perda de linhas nos joins.
- Derivar o calendário com as chaves, limites, ordenação e granularidade do [modelo dimensional](../docs/arquitetura/modelo-dimensional-cat-2026.md). Ocorrência é o papel ativo. Emissão substitui a relação temporal apenas nas métricas que a pedem. Competência é metadado de publicação. Jan–set/2026 define a janela analítica padrão. Os nove registros de out/2026 ficam no total técnico e a parcialidade aparece na metodologia.
- Modelar filtros por chave e por origem. Dentro da dimensão, combinar seleções do mesmo controle por união e controles distintos por interseção. Entre dimensões, usar interseção. Um filtro limpo é distinto de uma interseção vazia. A dimensão conserva rótulos originais e estados de ausência, desconhecimento, marcador e falta de correspondência. Chave órfã significa problema de integridade da publicação.
- Cada consulta recebe o recorte base, os filtros globais, as seleções externas ao visual e a categoria corrente. Definir por par origem/destino se a ação filtra, destaca ou tem interação desabilitada. No visual emissor, aplicar destaque sem realimentar a própria seleção. O clique em mapa e ranking usa a mesma chave de UF. Anatomia usa a mesma identidade por grupo em todas as vistas. Limpar pelos controles ou pela seleção de origem sem perder filtros independentes.
- Usar SQL sobre a mesma revisão de filtros para cartões, séries, rankings e geometrias. Identificar a revisão na resposta, cancelar ou descartar respostas obsoletas e atualizar a área de forma coordenada. Para opções de filtros, manter opções selecionadas visíveis quando a combinação vigente não trouxer dados.
- Modelar explicitamente estados de resultado: valor válido, contexto sem linhas, denominador zero ou ausente e comparação temporal indisponível. SQL pode devolver zero para `COUNT(*)`, enquanto DAX pode retornar vazio. Traduzir conforme a regra de cada métrica. Preservar o número bruto para validação e aplicar arredondamento pt-BR na apresentação.

## Contextos e denominadores

| Regra | População e comportamento Web |
|---|---|
| Participação no contexto selecionado | Remover a categoria interna do visual do denominador, mantendo a seleção externa mesmo quando usa a mesma dimensão. Validar a população equivalente ao `ALLSELECTED`, inclusive em totais e hierarquias. |
| Participação anatômica geral | Numerador no grupo ou categoria em foco. Denominador retira todos os filtros de DimAnatomia e mantém as demais dimensões, incluindo registros fora da silhueta. |
| Participação anatômica elegível | Numerador elegível na região. Denominador remove DimAnatomia e reaplica a elegibilidade, preservando as demais dimensões. Região inelegível fica sem participação nessa métrica. |
| Cobertura da silhueta | Elegíveis sem filtro anatômico sobre todos os registros do mesmo contexto sem filtro anatômico. O cartão permanece estável ao selecionar uma região. |
| Participação da UF | Numerador da UF ou categoria em foco. Denominador remove a dimensão geográfica, inclusive região, preserva os demais filtros e inclui as ausências. Região no tooltip vem do cadastro do empregador. |
| Preenchimento | Preservar numeradores dos estados documentados e remover apenas a dimensão em questão no denominador conforme cada DAX. CBO `000000`, ausências de sexo e estado indeterminado são distinguíveis. Preenchimento e correspondência são indicadores distintos. |
| Comparações no tempo | Mês anterior exige um único mês completo homologado com anterior homologado. Janeiro, outubro parcial, seleção múltipla ou mês incompleto retornam vazio para a comparação. Para média, exigir ao menos dois meses completos consecutivos homologados. Para acumulados, reproduzir a janela e a disponibilidade da série do catálogo. |
| Rankings | Calcular o universo de categorias com a seleção externa preservada. Usar ordem decrescente e ranking denso, com empate na mesma posição, estabilidade por chave e exclusão de vazios conforme a medida. Top N e desempate visual vêm após o cálculo do ranking. |

Preservar a identificação cadastral da UF, as ressalvas de CBO/CNAE, as categorias anatômicas ambíguas e a ausência de lateralidade validada. Indicação de óbito é atributo do registro. Contagens, preenchimentos e participações descrevem a publicação. Taxas de risco exigem exposição compatível e ficam fora do escopo.

## Casos de referência

| Cenário | Evidência esperada |
|---|---|
| Publicação integral / janela principal | 624.852 no snapshot. Jan–set: 624.843, com 525.062 elegíveis e 99.781 fora da silhueta. Cobertura 84,0% na apresentação. |
| Seleção Mãos | 174.698. No contexto-base, denominadores de 624.843 e 525.062, respectivamente, para participação geral e elegível. Selecionar vistas equivalentes não duplica a contagem. |
| Doença / Doença + Mãos | 17.605 no tipo, com 7.767 elegíveis e 9.838 fora. Interseção com Mãos: 589. Participações 3,3% geral e 7,6% entre elegíveis, arredondadas. |
| CNAE chave 8610 | 56.402 registros, 48.694 elegíveis, 7.708 fora, Mãos 23.464. |
| Geografia | 602.404 com UF identificada e 22.439 sem informação. SP 210.843, cerca de 33,7434% dos 624.843. |

Fontes dos agregados: [anatomia e combinações](../docs/pesquisas/fase-4-3-1-reconciliacao.md), [contextos adicionais e série mensal](../docs/pesquisas/fase-4-3-1-1-reconciliacao.md), [geografia](../docs/pesquisas/fase-4-3-2-1-reconciliacao-uf.md) e [qualidade](../docs/pesquisas/fase-4-3-3-qualidade.md).

Na implementação, comparar inteiros exatamente, razões pelo par numerador/denominador e, quando disponível, valor bruto por tolerância absoluta proposta de 1e-9 na escala 0–1. Validar arredondamento, nulos, ordenação e ranking à parte. Incluir filtro único, múltiplo, combinado, interseção vazia, limpeza, troca mapa/ranking, ausência de código, competência distinta de ocorrência e comparações inválidas. Para cenários sem referência final documentada, consultar o baseline no Desktop e confrontar com uma agregação independente dos CSVs, anotando filtros, divergências e versões.

## Classificação das 69 medidas

As 46 regras de negócio devem ser representadas nas consultas à medida que seus casos de uso entrem no escopo aprovado. As regras podem compartilhar os mesmos cálculos de contagem, proporção e ranking. As 21 medidas de interface viram componentes e conteúdo editorial. Há um controle técnico e um atributo para apresentação. A matriz é um inventário de migração. A homologação histórica varia por medida e contexto. [Catálogo de origem](../docs/arquitetura/catalogo-medidas-cat-2026.md)

| Medida | Classificação Web | Tratamento |
|---|---|---|
| `Registros de CAT` | Traduzir regra | Contexto geral · Conta as linhas da FatoCAT no contexto atual; a unidade é registros de CAT. |
| `Total da publicação homologada` | Validar | Conferir o total integral fora dos filtros em teste de integridade. |
| `Registros elegíveis à silhueta` | Traduzir regra | Anatomia · Conta os registros classificados como elegíveis e mantém outros filtros anatômicos aplicados. |
| `Registros não elegíveis à silhueta` | Traduzir regra | Anatomia · Conta os registros fora da silhueta, preservando seus grupos de exclusão e demais filtros. |
| `% do contexto selecionado` | Traduzir regra | Contexto geral · Participação da categoria no conjunto mantido pelos filtros externos ao visual; a interação deve ser validada no relatório. |
| `Registros no contexto sem filtro anatômico` | Traduzir regra | Anatomia · Total no contexto analítico atual preservando filtros não anatômicos e removendo todos os filtros de DimAnatomia. |
| `% da região no contexto geral` | Traduzir regra | Anatomia · Registros da categoria anatômica divididos por todos os registros do contexto, inclusive os não representáveis; remove filtros de DimAnatomia apenas do denominador. |
| `Elegíveis no contexto sem filtro anatômico` | Traduzir regra | Anatomia · Total elegível para a silhueta no contexto atual, preservando filtros não anatômicos e removendo DimAnatomia. |
| `% da região entre elegíveis` | Traduzir regra | Anatomia · Participação da região somente entre registros elegíveis no mesmo contexto não anatômico; categorias não elegíveis ficam sem contribuição. |
| `Cobertura da silhueta` | Traduzir regra | Anatomia · Registros elegíveis divididos por todos os registros do contexto não anatômico, incluindo exclusões anatômicas. |
| `Regiões anatômicas representadas` | Traduzir regra | Anatomia · Conta grupos anatômicos elegíveis com registros no contexto e na seleção atual. |
| `Registros pela data de emissão` | Traduzir regra | Tempo · Conta registros filtrados pela data de emissão da CAT por meio da relação inativa com DimCalendario. |
| `Registros no acumulado do ano` | Traduzir regra | Tempo · Acumula no ano até a última data com ocorrência disponível, sem prolongar valores por meses futuros sem dados. |
| `Registros acumulados no período selecionado` | Traduzir regra | Tempo · Acumula registros de ocorrência até a data do contexto usando a seleção externa do calendário; meses sem registros na publicação retornam vazio. |
| `Registros no período anterior` | Traduzir regra | Tempo · Compara somente um mês completo selecionado dentro de jan-set/2026 com o mês calendário anterior; outubro parcial, janeiro sem mês anterior homologado e períodos múltiplos ficam vazios. |
| `Variação absoluta contra período anterior` | Traduzir regra | Tempo · Diferença de registros frente ao intervalo anterior de mesma duração; fica vazia quando a comparação não está disponível. |
| `Variação percentual contra período anterior` | Traduzir regra | Tempo · Variação absoluta dividida pelo total anterior; não calcula quando o período anterior não tem registros. |
| `Média mensal em meses completos homologados` | Traduzir regra | Tempo · Média mensal apenas quando o contexto cobre dois ou mais meses completos e consecutivos entre jan-set/2026; períodos parciais ou fora da janela ficam vazios. |
| `Registros com CNAE informado` | Traduzir regra | Preenchimento · Conta registros cujo código CNAE foi informado; não representa risco ou taxa por atividade. |
| `Registros sem CNAE informado` | Traduzir regra | Preenchimento · Conta registros sem código CNAE informado no contexto. |
| `% preenchimento CNAE` | Traduzir regra | Preenchimento · Registros com código CNAE informado divididos pelos registros do contexto sem filtro da dimensão CNAE. |
| `Registros com CBO informado` | Traduzir regra | Preenchimento · Conta registros com código CBO informado, excluindo ausência e o marcador 000000. |
| `Registros com marcador CBO 000000` | Traduzir regra | Preenchimento · Conta separadamente ocorrências do marcador 000000 preservado no código CBO. |
| `Registros sem CBO informado` | Traduzir regra | Preenchimento · Conta registros sem código CBO informado, sem agrupar o marcador 000000 nesta medida. |
| `% preenchimento CBO` | Traduzir regra | Preenchimento · Registros com código CBO informado e diferente do marcador 000000 divididos pelo contexto sem filtro de CBO. |
| `Registros com sexo informado` | Traduzir regra | Demografia · Conta somente categorias úteis de sexo; Sem informação, Não Informado e Indeterminado permanecem separáveis e não são imputados. |
| `Registros sem valor de sexo` | Traduzir regra | Demografia · Conta somente registros na categoria técnica sem valor de sexo, distinta de Não Informado e Indeterminado. |
| `Registros com sexo Não Informado` | Traduzir regra | Demografia · Conta separadamente a categoria original Não Informado. |
| `Registros com sexo Indeterminado` | Traduzir regra | Demografia · Conta separadamente a categoria original Indeterminado. |
| `Registros sem informação útil de sexo` | Traduzir regra | Demografia · Soma as três categorias não úteis de sexo, mantendo suas medidas detalhadas disponíveis. |
| `% preenchimento sexo` | Traduzir regra | Demografia · Registros com sexo informado divididos pelo total do contexto sem filtro da dimensão sexo. |
| `Registros com faixa etária informada` | Traduzir regra | Demografia · Conta registros com faixa etária calculada; mantém a categoria sem informação separada. |
| `Registros sem faixa etária informada` | Traduzir regra | Demografia · Conta registros classificados sem informação de faixa etária. |
| `% preenchimento faixa etária` | Traduzir regra | Demografia · Registros com faixa etária calculada divididos pelo total do contexto sem filtro da dimensão etária. |
| `Registros com natureza da lesão informada` | Traduzir regra | Lesões e rankings · Conta registros com categoria de natureza da lesão informada. |
| `% preenchimento natureza da lesão` | Traduzir regra | Preenchimento · Registros com natureza da lesão informada divididos pelo total do contexto sem filtro da dimensão. |
| `Registros com agente causador informado` | Traduzir regra | Lesões e rankings · Conta registros com categoria de agente causador informada. |
| `% preenchimento agente causador` | Traduzir regra | Preenchimento · Registros com agente causador informado divididos pelo total do contexto sem filtro da dimensão. |
| `Ranking anatômico por registros` | Traduzir regra | Anatomia · Ordena grupos ou categorias anatômicas pela contagem conforme o atributo visível; empates são densos e categorias vazias ficam sem posição. |
| `Ranking CNAE por registros` | Traduzir regra | Rankings · Ordena rótulos ou códigos CNAE; empates são densos e categorias vazias ficam sem posição. |
| `Ranking CBO por registros` | Traduzir regra | Rankings · Ordena rótulos ou códigos CBO; empates são densos e categorias vazias ficam sem posição. |
| `Ranking natureza da lesão por registros` | Traduzir regra | Lesões e rankings · Ordena rótulos ou descrições de natureza da lesão; empates são densos e categorias vazias ficam sem posição. |
| `Ranking agente causador por registros` | Traduzir regra | Lesões e rankings · Ordena rótulos ou descrições de agente causador; empates são densos e categorias vazias ficam sem posição. |
| `Registros com indicação de óbito` | Traduzir regra | Gravidade · Conta registros de CAT com indicação publicada Sim; não representa óbitos únicos. |
| `Registros sem indicação de óbito` | Traduzir regra | Gravidade · Conta registros de CAT com indicação publicada Não. |
| `% de registros com indicação de óbito` | Traduzir regra | Gravidade · Participação dos registros com indicação Sim entre as categorias de óbito no mesmo contexto, sem contar eventos únicos. |
| `Unidade de contagem` | Reconstruir interface | Apresentar o rótulo Registros de CAT. |
| `HTML \| Cartão de registros de CAT` | Reconstruir interface | Renderizar a medida de negócio e seu estado vazio. |
| `HTML \| Cartão de cobertura da silhueta` | Reconstruir interface | Renderizar a medida de negócio e seu estado vazio. |
| `HTML \| Cartão de registros elegíveis à silhueta` | Reconstruir interface | Renderizar a medida de negócio e seu estado vazio. |
| `HTML \| Cartão de registros não elegíveis à silhueta` | Reconstruir interface | Renderizar a medida de negócio e seu estado vazio. |
| `% da UF no contexto não geográfico` | Traduzir regra | Geografia · Participação da categoria geográfica no contexto completo, removendo apenas filtros de UF/região do empregador; ausências geográficas permanecem no denominador. |
| `Região brasileira` | Adaptar atributo | Ler o atributo de região de DimUFEmpregador no mapa e no ranking. |
| `HTML \| Metodologia \| Cobertura anatômica` | Reconstruir interface | Renderizar conteúdo ou agregado fixo identificado por snapshot. |
| `HTML \| Metodologia \| Cobertura geográfica` | Reconstruir interface | Renderizar conteúdo ou agregado fixo identificado por snapshot. |
| `HTML \| Metodologia \| Correspondência CBO` | Reconstruir interface | Renderizar conteúdo ou agregado fixo identificado por snapshot. |
| `HTML \| Metodologia \| Correspondência CNAE` | Reconstruir interface | Renderizar conteúdo ou agregado fixo identificado por snapshot. |
| `HTML \| Metodologia \| Fluxo de dados` | Reconstruir interface | Renderizar conteúdo ou agregado fixo identificado por snapshot. |
| `HTML \| Metodologia \| Resumo fonte` | Reconstruir interface | Renderizar conteúdo ou agregado fixo identificado por snapshot. |
| `HTML \| Metodologia \| Resumo período` | Reconstruir interface | Renderizar conteúdo ou agregado fixo identificado por snapshot. |
| `HTML \| Metodologia \| Resumo registros` | Reconstruir interface | Renderizar conteúdo ou agregado fixo identificado por snapshot. |
| `HTML \| Metodologia \| Resumo composição` | Reconstruir interface | Renderizar conteúdo ou agregado fixo identificado por snapshot. |
| `HTML \| Metodologia \| Etapa 01` | Reconstruir interface | Renderizar conteúdo ou agregado fixo identificado por snapshot. |
| `HTML \| Metodologia \| Etapa 02` | Reconstruir interface | Renderizar conteúdo ou agregado fixo identificado por snapshot. |
| `HTML \| Metodologia \| Etapa 03` | Reconstruir interface | Renderizar conteúdo ou agregado fixo identificado por snapshot. |
| `HTML \| Metodologia \| Etapa 04` | Reconstruir interface | Renderizar conteúdo ou agregado fixo identificado por snapshot. |
| `HTML \| Metodologia \| Etapa 05` | Reconstruir interface | Renderizar conteúdo ou agregado fixo identificado por snapshot. |
| `HTML \| Metodologia \| Etapa 06` | Reconstruir interface | Renderizar conteúdo ou agregado fixo identificado por snapshot. |
| `HTML \| Filtros aplicados` | Reconstruir interface | Derivar os filtros explícitos do estado da aplicação. |
