# Fase 4.3.1.1 — revisão analítica da proposta QHD

**Escopo:** reconciliação agregada dos contextos apresentados na página experimental. Fonte: publicação local snapshot-v3 `snapshot-v3-e1149bf47c195f5c515ab2fb`. Cada linha de `FatoCAT.csv` conta como um Registro de CAT; janela de ocorrência `data_acidente` de 01/01/2026 a 30/09/2026. Não houve deduplicação nem alteração de dados, PBIP, modelo ou pipeline.

## Diagnóstico dos visuais de sexo duplicados

Na definição inicial da QHD, dois visuais usavam a mesma categoria `DimSexo[Rotulo]`, mas medidas distintas: um agrupava por `[Registros elegíveis à silhueta]` e o outro por `[Registros de CAT]`. Isso explica a diferença aparente de contexto. O primeiro excluía categorias anatômicas não representáveis; o segundo contava todas as linhas do contexto externo. Não eram duplicatas da fato nem o mesmo indicador repetido.

| Categoria de sexo | Registros totais | Elegíveis à silhueta | Fora da silhueta | % do total jan–set | % dos elegíveis |
|---|---:|---:|---:|---:|---:|
| Masculino | 360.672 | 306.875 | 53.797 | 57,72% | 58,45% |
| Feminino | 225.226 | 185.240 | 39.986 | 36,05% | 35,28% |
| Não Informado | 37.856 | 31.998 | 5.858 | 6,06% | 6,09% |
| Indeterminado | 1.089 | 949 | 140 | 0,17% | 0,18% |
| **Total** | **624.843** | **525.062** | **99.781** | **100,00%** | **100,00%** |

A categoria “Não Informado” e “Indeterminado” está incluída nos totais, pois o visual utilizava `Registros de CAT`, não a medida `Registros com sexo informado`. O rótulo “sexo informado” seria incorreto para esse agrupamento. A simplificação deve remover o visual elegível duplicado e, caso mantenha uma distribuição de sexo, usar um único visual com `[Registros de CAT]` e título que deixe explícito o universo completo. A escolha final de manter ou retirar esse visual pertence ao componente de composição da página.

## Reconciliação dos contextos

| Visual / agrupamento | Medida/denominador | Valores de referência no recorte |
|---|---|---|
| Cartão de registros | `[Registros de CAT]` | 624.843 |
| Cartão de elegíveis | `[Registros elegíveis à silhueta]` | 525.062 |
| Cartão de fora | `[Registros não elegíveis à silhueta]` | 99.781 |
| Cartão de cobertura | elegíveis / total sem filtro anatômico | 84,0% |
| Silhueta e ranking anatômico | grupos `DimAnatomia[grupo_anatomico]`, elegíveis | 11 grupos somam 525.062 |
| Evolução mensal | `DimCalendario[AnoMes]`, `[Registros de CAT]` | Jan 69.676; Fev 69.599; Mar 74.163; Abr 73.624; Mai 75.130; Jun 73.193; Jul 63.916; Ago 67.011; Set 58.531; soma 624.843 |
| Tipo de acidente | `DimTipoAcidente[Rotulo]`, `[Registros de CAT]` | Típico 444.422; Trajeto 162.816; Doença 17.605; total 624.843 |
| Sexo, universo completo | `DimSexo[Rotulo]`, `[Registros de CAT]` | Masculino 360.672; Feminino 225.226; Não Informado 37.856; Indeterminado 1.089; total 624.843 |
| Faixa etária na ocorrência | `DimFaixaEtaria[Rotulo]`, `[Registros de CAT]` | 18–29: 198.548; 30–39: 154.327; 40–49: 132.686; 50–59: 75.897; Sem informação: 37.856; 60+: 22.212; 0–17: 3.317; total 624.843 |
| Exploração por CNAE | dimensão CNAE, `[Registros de CAT]` | chave 8610: 56.402; ausente: 21.896 |
| Exploração por CBO | dimensão CBO, `[Registros de CAT]` | chave 322205: 39.898 |
| Exploração por UF cadastral | `DimUFEmpregador`, `[Registros de CAT]` | SP: 210.843 |
| Exploração por região cadastral | `DimUFEmpregador[RegiaoBrasileira]` | Sudeste 325.771; Sul 138.294; Nordeste 65.350; Centro-Oeste 48.669; Norte 24.320; ausência 22.439 |
| Exclusões anatômicas | `CategoriaExclusao`, `[Registros não elegíveis à silhueta]` | Região ampla 42.607; Partes múltiplas 38.251; Status desconhecido 10.816; Lesão sem localização 5.938; Sistemas e aparelhos 2.169; soma 99.781 |

A seleção anatômica Mãos soma 174.698; em Doença, Mãos 589. Tipo Doença totaliza 17.605. A cobertura não muda com seleção de região: sua medida remove filtros de `DimAnatomia` no numerador e denominador, mas preserva filtros externos. O número 624.843 não deve ser repetido em cada categoria; cada barra precisa receber o filtro de sua dimensão e contexto próprios.

## Ranking por parâmetro de campos

A proposta original usava `[Explorar por Fields]` como campo categórico do ranking. A especificação estática não demonstra que o Power BI reconheceu a metadata do parâmetro ou que o item selecionado está sendo aplicado como eixo analítico. A saída relatada pelo usuário — nomes técnicos e o total 624.843 repetido em cada barra — é compatível com a dimensão selecionada não estar filtrando o valor apresentado, e deve ser tratada como falha do ranking, não como resultado analítico. O Power BI pode exibir os nomes dos campos nos metadados dos parâmetros; a medida total no contexto de página permanece repetida se não houver granularidade de categoria válida no eixo.

Na versão estrutural inspecionada durante esta reconciliação, o visual 51 foi convertido para um ranking convencional fixo por `DimAnatomia[grupo_anatomico]` com `[Registros elegíveis à silhueta]` e ordenação pela própria medida; a seleção isolada da dimensão é a solução conservadora até que o parâmetro seja homologado em runtime. Valores esperados do ranking fixo são os 11 grupos descritos no relatório de reconciliação anterior, totalizando 525.062. Ainda não há validação de renderização ou de interação no Desktop.

## Proveniência e limites

Contagens calculadas por agregação Python independente sobre a fato e dimensões locais, associadas pelas chaves do modelo. A validação formal da configuração do snapshot v3 foi executada em etapa anterior e está descrita em `fase-4-3-1-1-reconciliacao.md`; este documento não relê dados brutos nem apresenta identificadores individuais. Os resultados não confirmam que um visual específico os renderiza corretamente. A série mensal usa composição B, com sobreposição entre competências; não representa uma tendência independente nem incidência. UF e região são atributos cadastrais do empregador, não localização do acidente.
