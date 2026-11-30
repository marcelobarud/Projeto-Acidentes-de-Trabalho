# Proposta de consumo da CAT 2026 no Power BI

Contrato de consumo baseado na composição B, aprovada provisoriamente para a Fase 3.1. O recorte padrão é de ocorrências de janeiro a setembro de 2026. A cauda parcial de outubro está disponível separadamente e os dois denominadores anatômicos foram aprovados. [Composição e cobertura](../governanca/composicao-analitica-cat.md) · [Fase 3.1](../relatorios/fases/fase-3-1.md)

A partir da Fase 3.1.1, o Power BI usa os CSVs do [contrato dimensional](contrato-dimensional-cat-2026.md). A publicação plana descrita aqui é uma entrada verificável e regenerável para a materialização.

## Publicação e esquema de importação

O pipeline usa `data/qualidade/cat/manifesto.json` como ponteiro do **tratado integral**. A futura camada analítica deve ter um manifesto próprio com identificador e estado de aprovação, cenário adotado e versão da política, data de geração, referência à publicação integral, versão de contrato, recursos escolhidos, SHA-256, caminhos relativos, contagens esperadas e indicadores de cobertura. O manifesto e os CSVs ficam fora do Git. Uma aprovação vale para o conjunto de versões verificado.

O processo de atualização deve resolver o manifesto uma vez e restringir a leitura aos CSVs nele enumerados na mesma publicação. A etapa local anterior ao Power BI verifica SHA-256, schema, arquivos esperados, contagem, procedência e proibição de arquivos externos e links. O conector Pasta ou uma lista parametrizada de CSVs pode ser usado com a publicação analítica verificada. Como o conector Pasta inclui subpastas, a origem não deve apontar para o diretório pai que retém publicações antigas. Em caso de falha de validação, manter a última publicação aprovada. [Conector Pasta do Power Query](https://learn.microsoft.com/power-query/connectors/folder) · [Conector Texto/CSV](https://learn.microsoft.com/power-query/connectors/text-csv)

O grão proposto é **uma linha da CAT presente na composição aprovada**, com repetições remanescentes. `recurso_id` e `posicao_linha_origem` identificam a posição no conjunto de versões fixado pelo manifesto. A dimensão técnica de recurso registra a versão por SHA-256. Se duas versões do mesmo recurso puderem aparecer no futuro, a chave precisa incluir explicitamente a versão. Nenhuma chave deve ser apresentada como identificador de evento ou trabalhador.

| Grupo | Campos e tipos propostos |
|---|---|
| Proveniência | `recurso_id` texto, `posicao_linha_origem` inteiro, `competencia_nominal` mês `AAAA-MM`. SHA-256 e data de atualização podem ficar na dimensão de recurso, uma vez por versão. |
| Datas | `data_acidente` e `data_emissao_cat` como datas ISO, com dimensões por papel claramente rotuladas. Se nova fonte tiver precisão mensal, tratar a precisão à parte e preservar o valor, sem inventar dia. |
| Anatomia | `grupo_anatomico`, `subregiao_anatomica` e `status_mapeamento_anatomico` como texto. `regiao_visualizavel` como indicador lógico derivado do valor do CSV. Dimensão anatômica inclui estados fora da silhueta. |
| Classificações | `tipo_acidente_original`, `cnae_codigo`, `cbo_codigo`, `natureza_lesao_original`, `agente_causador_original`, `indicador_obito_acidente`, `sexo_original` e `faixa_etaria_na_ocorrencia`. Códigos são texto, incluindo zeros significativos. |
| Geografia opcional | Município e UF da sede do empregador entram somente após conferência do domínio cadastral. Títulos e descrições devem dizer “sede do empregador”. |

A projeção simulada das 17 colunas em UTF-8 com `;` e fim de linha LF estimou **160,66 MB** para A e **120,81 MB** para B. Mantendo os lotes selecionados por B, o CSV integral correspondente soma 430,10 MB. A projeção representa redução de aproximadamente 72% em bytes CSV para o mesmo conjunto de registros de B. Não foi medido o tamanho do modelo, o pico de memória ou a duração do refresh no Power BI. Na primeira prova, medir separadamente o tempo para ler os CSVs e o tamanho importado. [Estimativas reprodutíveis](../dados/cenarios-cat-2026.json)

## Matriz de utilização

| Campo | Classificação | Aplicação e aviso recomendado |
|---|---|---|
| Tipo de acidente | Apto | Domínio observado típico, trajeto e doença. Manter categoria desconhecida se ocorrer em nova versão. |
| Região, sub-região e status anatômico | Apto com ressalvas | Grupo visual e status do mapeamento são atributos diferentes. Mostrar cobertura da figura e detalhes fora dela. |
| Sexo e faixa etária | Restritos a competências com cobertura explícita | Priorizar comparações demográficas entre lotes nominais de jan–jul. Em ago–set, exibir cobertura e grupo sem informação. O lote de setembro teve 43,81% sem sexo útil e sem nascimento diário. O mês de ocorrência pode reunir linhas de diferentes lotes e exige calcular a cobertura dentro do próprio recorte. |
| CNAE | Apto com ressalvas | Código textual do cadastro do empregador, mantendo ausência de código `0000` e descrições a validar antes de adotar dimensões oficiais. |
| CBO | Apto com ressalvas | Código textual observado. `000000` fica como ausência de código útil para apresentação. Preservar o original no tratado. Validar a relação código–descrição antes de detalhar ocupações. |
| Natureza da lesão e agente causador | Aptos com ressalvas | Usar os rótulos originais com categoria de ausência. Controlar truncamentos e variantes antes de agregar. |
| Indicador de óbito | Apto com ressalvas | Usar como atributo dos registros de CAT. A chave pública não identifica óbitos únicos. |
| CID-10 | Bloqueado | Jan–jul tem valores, mas ago–set fica sem preenchimento útil. Mantido em auditoria até esclarecimento. |
| UF de ocorrência | Bloqueada | A qualidade da coluna permanece inconclusiva. Excluir do modelo de apresentação. |
| Município e UF da sede | Aptos com ressalvas | Uso cadastral, sujeito a validação de código municipal. A ocorrência tem geografia própria indisponível para o painel. |
| Lateralidade | Bloqueada | Campo inexistente no layout homologado. Evitar leitura por lado. |
| Cobertura populacional mensal | Pendente de esclarecimento | Relatar o recorte e a atualização das fontes, sem inferir totais anuais completos. |

Restringir a importação a campos analíticos e chaves necessárias. Datas de nascimento, identificadores do empregador, valores brutos de campos bloqueados, fingerprints e metadados operacionais de linha ficam fora do modelo de apresentação. O arquivo tratado preserva as referências autorizadas para auditoria fora do Power BI.

## Denominadores anatômicos propostos

Considere `T` como o total de registros da composição aprovada sob os filtros relevantes de ocorrência, emissão quando aplicável, motivo e demais recortes. Considere `E` como as linhas elegíveis à silhueta no mesmo contexto, e `R` como as linhas desse contexto atribuídas à região visual escolhida. O ano inicial de ocorrência integra o contexto padrão.

| Indicador | Regra |
|---|---|
| Principal · participação no total | `R / T` |
| Complementar · participação entre os elegíveis | `R / E` |
| Cobertura da silhueta | `E / T`, com `E`, `T` e a quantidade fora da figura visíveis |

O contexto dos denominadores é o imediatamente anterior à seleção visual da região. A seleção anatômica restringe o numerador e a tabela de detalhes. Seus filtros devem ser isolados dos filtros que compõem `T` e `E`. A implementação poderá usar uma seleção anatômica independente do contexto-base e manter os demais filtros quando a seleção mudar. Filtros deliberados de página precisam ter seu efeito documentado. Se houver seleção simultânea de regiões, somar o numerador de grupos disjuntos uma única vez. Denominador zero deve aparecer como indisponível.

Exemplo de aceite do cenário B, considerando todos os registros simulados de ocorrência de 2026, inclusive a cauda parcial de outubro, e nenhum outro filtro. Mãos reúne 174.701 dos 624.852 registros (27,96%) e 174.701 dos 525.070 elegíveis (33,27%). A cobertura da figura é 84,03% antes e depois de clicar em Mãos. Se o usuário restringir o período a jan–set ou o motivo a trajeto, recalcular os três componentes a partir desse novo contexto. A cobertura de 2026 continua parcial.

As regiões amplas entram na figura somente quando há região legítima e já homologada no dicionário. Partes múltiplas sem forma própria, sistemas/aparelhos, grupos amplos sem forma e lesões sem localização continuam no denominador principal. Usar tabela ou gráfico complementar para explicar as exclusões, com contagem por status e grupo, e denominador rotulado. Manter a relação de uma linha para no máximo uma região visual.

## Aceite da próxima fase

Validar os totais por competência, as duas datas, a cobertura visual sob filtros, uma região selecionada, exclusões relevantes, contexto sem dados, recorte parcial de outubro e versão de fonte alterada. Aprovar as regras antes de criar a publicação analítica e aplicar alterações ao modelo semântico.
