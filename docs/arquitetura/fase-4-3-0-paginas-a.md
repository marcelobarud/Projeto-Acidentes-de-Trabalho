# Fase 4.3.0 — arquitetura das páginas A

**Escopo deste documento:** planejamento de `Visão geral`, `Anatomia`, `Atividades econômicas` e `Perfil ocupacional e demográfico`, conforme a arquitetura aprovada para a Fase 4.3. Não cria páginas, altera medidas, modelo, dados, PBIP ou snapshot. A implementação de cada página continua condicionada à autorização específica de sua etapa.

**Referência de planejamento:** commit `db0b5706528259bb61967422e9cc6c11880e1f4b`. Este documento considera as estruturas descritas na documentação do modelo e os atributos/medidas encontrados no TMDL local inspecionado em 03/12/2026. O workspace também contém alterações sem commit no modelo semântico; elas foram lidas para identificar nomes atuais e não foram editadas. Antes de implementar, reconfirmar os campos contra o HEAD aprovado e a versão homologada do PBIP.

## Premissas comuns

- A unidade é **Registros de CAT** (`COUNTROWS(FatoCAT)`), conforme a Composição Analítica B. Linhas repetidas entre competências permanecem e não são acidentes, trabalhadores ou estabelecimentos únicos.
- O recorte de referência é ocorrência de janeiro a setembro de 2026. Outubro tem somente nove registros e permanece fora do período analítico homologado. A data usada é `DimCalendario[Data]` pela relação ativa com `FatoCAT[data_acidente]`; medidas explicitamente construídas para emissão usam a relação inativa.
- Os dados não oferecem, no escopo vigente, denominador de população exposta compatível. Contagens, percentuais de participação e posições em ranking descrevem distribuição de registros; não são taxas de incidência, risco relativo nem prova causal.
- Valores ausentes, marcadores, códigos sem correspondência e códigos inválidos devem permanecer identificáveis e não podem ser convertidos silenciosamente em categorias substantivas. Categoria sem registro no contexto pode produzir BLANK, que não significa ausência real de acidentes.
- Filtros de data de ocorrência e tipo de acidente são candidatos prioritários à sincronização entre páginas. A sincronização precisa ser testada com `suppressData: true` nos bookmarks do menu e deve preservar o contexto ao navegar. Os demais filtros só serão compartilhados se tiverem a mesma semântica nas páginas de origem e destino. Cada página mantém seus filtros locais; interações não devem duplicar a contagem.
- Usar o canvas de referência de 1920 × 1200 e o inventário ativo da Fase 4.2.4 como orientação flexível. Reutilizar menu, cartões HTML, identidade cromática, tokens e espaçamentos existentes, sem assumir que os valores do tema experimental estejam aplicados. Confirmar legibilidade em escala de monitor convencional, os estados recolhido/expandido do menu, tooltip, foco e ausência de dados.
- As recomendações visuais abaixo são propostas de planejamento, não design aprovado. Nenhuma página pode ser eliminada ou combinada na Fase 4.3.0.

## Página 1 — Visão geral

### Objetivo e perguntas

Oferecer uma leitura inicial do volume e composição de registros de CAT no período homologado, com acesso às páginas especializadas. Responder: quantos registros existem no recorte? Qual parcela está representada pela silhueta? Como a contagem se distribui ao longo dos meses disponíveis? Quais dimensões ou filtros estão ativos? O que merece investigação nas páginas especializadas?

### Dados e medidas disponíveis

Campos dimensionais adequados para filtros: `DimCalendario[AnoMes]`, `DimCalendario[Mes]`, `DimCalendario[Ano]`, `DimTipoAcidente[Rotulo]`, `DimCNAE[Rotulo]`, `DimCBO[Rotulo]`, `DimSexo[Rotulo]` e `DimFaixaEtaria[Rotulo]`. A data de emissão permanece um papel temporal distinto e não deve ser rotulada como data de ocorrência.

Medidas existentes relevantes:

- Indicadores e contexto: `[Registros de CAT]`, `[% do contexto selecionado]`, `[Total da publicação homologada]`, `[Unidade de contagem]`.
- Silhueta: `[Registros elegíveis à silhueta]`, `[Registros não elegíveis à silhueta]`, `[Cobertura da silhueta]`, `[Registros no contexto sem filtro anatômico]`.
- Série, se a medida for pertinente ao período selecionado: `[Registros no acumulado do ano]`, `[Registros acumulados no período selecionado]`, `[Registros no período anterior]`, `[Variação absoluta contra período anterior]`, `[Variação percentual contra período anterior]` e `[Média mensal em meses completos homologados]`.
- Cartões de apresentação já existentes: `[HTML | Cartão de registros de CAT]`, `[HTML | Cartão de cobertura da silhueta]`, `[HTML | Cartão de registros elegíveis à silhueta]` e `[HTML | Cartão de registros não elegíveis à silhueta]`.

**Indicadores principais:** `[Registros de CAT]`, `[Cobertura da silhueta]` e contagens elegíveis/não elegíveis. **Complementares:** série mensal, variações e média mensal apenas quando a seleção atender às regras de mês completo do catálogo.

As comparações temporais implementadas retornam BLANK fora de seus limites: apenas meses completos dentro de janeiro–setembro de 2026 são comparáveis; janeiro não tem mês anterior homologado, outubro é parcial; a média exige pelo menos dois meses completos e consecutivos. Não propor medida nova para a página nesta etapa.

### Composição proposta

- Faixa superior: título, janela de referência e filtros visíveis/ativos.
- Primeira linha analítica: quatro cartões HTML de registros, cobertura, elegíveis e não elegíveis.
- Área central: série mensal de registros por `DimCalendario[AnoMes]` e visual anatômico original com escala dinâmica.
- Área inferior ou painel secundário: resumo compacto das dimensões disponíveis e chamada para as páginas especializadas, sem mini rankings redundantes.
- Menu lateral existente à esquerda, mantidos seus dois estados e a área útil correspondente. Os destinos devem ser conectados somente depois de implementadas as páginas correspondentes.

### Filtros e interações

Filtros locais prioritários: período (`AnoMes`, limitado a jan–set/2026), tipo de acidente e, conforme espaço, atividade CNAE/ocupação CBO. Candidatos à sincronização: período de ocorrência e tipo de acidente em todas as páginas; CNAE entre Visão geral, Atividades econômicas e eventuais análises compatíveis; CBO entre Visão geral e Perfil ocupacional. A silhueta deve manter sua identidade e denominadores homologados. Seleção em outro visual não deve transformar inadvertidamente cobertura da silhueta em uma participação anatômica.

Interações: cartões respondem aos filtros analíticos aplicáveis; série temporal filtra visuais somente quando a interação estiver explícita; seleção de anatomia pode filtrar componentes da própria página conforme o comportamento já homologado. Navegação do menu preserva filtros sincronizados. Não usar interação visual como substituto de filtro sincronizado.

### Homologação e limites

Critérios: total do período inicial igual a 624.843; elegíveis 525.062; não elegíveis 99.781; soma reconciliada; a cobertura usa o denominador geral sem filtro anatômico. Comparações mensais e BLANKs respeitam regras do catálogo. Títulos e valores dos cartões não cortam; filtros sincronizados retêm seleção ao navegar e limpar seleção em página de destino produz estado previsível. A homologação visual e interativa do usuário deve ser registrada separadamente dos testes estruturais do Codex.

## Página 2 — Anatomia

### Objetivo e perguntas

Explorar a distribuição de Registros de CAT por região corporal e a cobertura/exclusões da classificação visual: quais grupos anatômicos têm maior contagem? Que parcela do contexto é representada? Quais categorias permanecem fora da silhueta e por quê? Como o padrão muda pelo período ou tipo de acidente?

### Campos e medidas

Dimensão `DimAnatomia`: `parte_corpo_original`, `grupo_anatomico`, `subregiao_anatomica`, `status_mapeamento_anatomico`, `regiao_visualizavel`, `CategoriaExclusao` e `OrdemAnatomica`. A chave técnica fica oculta. Vistas anterior e posterior equivalentes e representações bilaterais continuam com uma identidade analítica por `grupo_anatomico`; não somar segmentos visuais como registros separados nem inferir lado.

Medidas existentes:

- `[Registros de CAT]`, `[Registros elegíveis à silhueta]`, `[Registros não elegíveis à silhueta]`, `[Registros no contexto sem filtro anatômico]`, `[Elegíveis no contexto sem filtro anatômico]`.
- `[% da região no contexto geral]` (inclui o universo não representável no denominador), `[% da região entre elegíveis]` (denominador restrito aos elegíveis) e `[Cobertura da silhueta]` (elegíveis sobre o total, sem filtro anatômico).
- `[Regiões anatômicas representadas]` e `[Ranking anatômico por registros]`.
- `[Registros de CAT]` por `CategoriaExclusao` permite detalhar categorias não elegíveis sem criar cálculo novo.

**Indicadores principais:** `[Registros de CAT]`, `[Registros elegíveis à silhueta]`, `[Registros não elegíveis à silhueta]`, `[% da região no contexto geral]` e `[Cobertura da silhueta]`. **Complementares:** `[% da região entre elegíveis]`, `[Regiões anatômicas representadas]` e `[Ranking anatômico por registros]`.

Não são necessárias novas medidas propostas. A seleção deliberada e a interação cruzada da dimensão anatômica afetam numeradores; as medidas removem `DimAnatomia` dos denominadores, mas não distinguem tecnicamente filtros de visual de filtros externos. Validar comportamento após configurar a página.

### Visualização, filtros e layout

Composição sugerida: título e faixa de contexto; filtros locais de `DimCalendario[AnoMes]` e `DimTipoAcidente[Rotulo]`; visual Anatômico original central, mantendo geometria; cartões compactos de registros, elegíveis e cobertura; ranking por grupo ao lado/abaixo; matriz ou tabela de categorias fora da silhueta usando `CategoriaExclusao`, descrição original e contagem.

Filtros candidatos à sincronização: período de ocorrência, tipo, e CNAE/CBO quando os filtros forem definidos como globais comuns. Filtro anatômico é local desta página e não deve propagar-se a outras páginas por padrão. Interação entre silhueta e ranking pode selecionar grupo; tabela de exclusões não deve desaparecer silenciosamente quando o grupo visual não elegível for escolhido. Um detalhamento pode navegar `grupo_anatomico` → `subregiao_anatomica` → `parte_corpo_original`, respeitando `regiao_visualizavel` e categoria de exclusão.

### Limites e aceitação

Não declarar lateralidade inexistente; não tratar vistas/segmentos como unidades de contagem. Manter separados percentual sobre todos os registros do contexto e percentual entre elegíveis. Não substituir o total do contexto por total só de elegíveis. Critérios: geometria sem alteração; correspondências anterior/posterior e bilaterais com o mesmo valor para a mesma identidade; total inicial 624.843 = 525.062 elegíveis + 99.781 fora; as participações reconciliam com o denominador correto; selecionar e limpar região atualiza os visuais esperados, sem remover filtros não anatômicos; tooltips exibem grupo e contagem com formatação pt-BR, sem inferência lateral; categoria genérica, partes múltiplas, sistemas/aparelhos e não localizadas continuam identificáveis como exclusões conforme o mapeamento validado.

## Página 3 — Atividades econômicas

### Objetivo e perguntas

Descrever os Registros de CAT por atividade CNAE associada ao empregador: quais seções, divisões, grupos ou classes concentram mais registros? Qual parcela das linhas tem código CNAE informado? Como os totais variam por período, tipo, ocupação ou outras dimensões? A página não responde sobre o risco da atividade nem a atividade exercida no local do acidente.

### Campos e medidas

Dimensão `DimCNAE`: `cnae_codigo`, `SituacaoCodigo`, `codigo_secao_ibge`/`descricao_secao_ibge`, `codigo_divisao_ibge`/`descricao_divisao_ibge`, `codigo_grupo_ibge`/`descricao_grupo_ibge`, `codigo_classe_ibge`/`descricao_classe_ibge`, `resultado`, `edicao_referencia`, `url_referencia` e `AtividadeExibicao`. A hierarquia ativa de modelo lista seção, divisão, grupo e classe; confirmar se uma página futura usará a coluna `cnae_codigo` local junto à classe, sem rotulá-la como subclasse. Categorias ausente e sem correspondência permanecem separadas pelo estado e resultado da correspondência.

Medidas existentes: `[Registros de CAT]`, `[% do contexto selecionado]`, `[Ranking CNAE por registros]`, `[Registros com CNAE informado]`, `[Registros sem CNAE informado]` e `[% preenchimento CNAE]`. O denominador do preenchimento remove `DimCNAE`, mas preserva os outros filtros. Contagens por hierarquia são agregadas com `[Registros de CAT]`; não adicionar medidas nesta fase de planejamento.

**Indicadores principais:** `[Registros de CAT]` por nível CNAE e distribuição por hierarquia. **Complementares:** `[Ranking CNAE por registros]`, `[% do contexto selecionado]`, `[Registros com CNAE informado]`, `[Registros sem CNAE informado]` e `[% preenchimento CNAE]`.

### Visualização, filtros e layout

Composição sugerida: filtros de ocorrência/tipo e estado de código; faixa superior com registros e preenchimento CNAE; treemap ou barras horizontais por seção/divisão para visão de conjunto; ranking em barras das classes, ordenado por `[Ranking CNAE por registros]`; tabela compacta para navegar código/descrição/hierarquia e situação da correspondência. Treemap pode perder legibilidade nos níveis menores; barras ordenadas são alternativa preferida para comparação de valores. Não há necessidade de mapa ou gráfico de dispersão para a pergunta primária.

Filtros locais: hierarquia CNAE, `SituacaoCodigo`/`resultado` e nível de detalhe; filtro opcional CBO para exploração conjunta, sem afirmar que identifica uma ocupação no mesmo estabelecimento/evento; período e tipo devem ser candidatos à sincronização. CNAE pode ser candidato sincronizado com a Visão geral somente se a semântica de filtro for idêntica. Interação entre seção e ranking desce um nível mantendo contexto; tooltip deve exibir código, nome, nível, registros, participação no conjunto selecionado e estado de correspondência. O percentual `[% do contexto selecionado]` depende de `ALLSELECTED()` e deve ser testado na consulta real do visual.

### Observações, hipóteses e recomendações metodológicas

- **Observação documental:** a dimensão v3 apresenta correspondência CNAE 2.0 à classe por prefixo estrutural; a reconciliação documentada contabiliza 602.633 registros correspondidos, 322 sem correspondência e 21.897 ausentes (total 624.852). CNAE `8610` corresponde estruturalmente à classe `86101` no crosswalk registrado. Isso não prova equivalência semântica histórica do campo de origem.
- **Hipótese não confirmada:** a chave de quatro dígitos parece se alinhar a prefixo de classe CNAE; a auditoria diz que a transformação local não removeu um dígito verificador. Não afirmar a causa/semântica cadastral sem documentação do INSS.
- **Recomendação:** rotular sempre “atividade econômica do empregador (CNAE)” e registrar código original, nível de classe, edição, status e proveniência; não completar subclasse, CNAE de estabelecimento, atividade no evento, exposição, risco nem taxa. Antes de implementação, confirmar edição, licença e rastreabilidade da referência contra a documentação da integração v3 homologada.

### Aceitação

Validar os subtotais de seção/divisão contra o total de suas classes; o total sem filtros de CNAE é 624.852 para snapshot integral e 624.843 para jan–set. Sob jan–set, CNAE 8610 deve reproduzir 56.402 na semântica do filtro atual. `[% preenchimento CNAE]` compara informados ao contexto sem filtro da dimensão, não ao número de classes representadas. Categorias ausentes/sem correspondência não somem nem viram classe fictícia. Drill e limpeza preservam período/tipo; tooltip mostra nível e nomenclatura corretamente; barra/tabela ordena de acordo com a medida. Não interpretar posição como risco.

## Página 4 — Perfil ocupacional e demográfico

### Objetivo e perguntas

Descrever como os registros se distribuem por ocupação CBO, sexo e faixa etária na população registrada: quais grupos ocupacionais e faixas têm mais registros? Como as distribuições diferem entre as categorias observadas? Qual é a completude de cada atributo? O usuário deve poder separar distribuição conhecida de categorias sem informação, não informadas, indeterminadas e códigos técnicos.

### Campos e medidas

Dimensão `DimCBO`: `cbo_codigo`, `Rotulo`, `SituacaoCodigo`, `TituloOficialCBO`, `OcupacaoExibicao`, `CodigoGrandeGrupoCBO`/`TituloGrandeGrupoCBO`, `CodigoSubgrupoPrincipalCBO`/`TituloSubgrupoPrincipalCBO`, `CodigoSubgrupoCBO`/`TituloSubgrupoCBO`, `CodigoFamiliaCBO`/`TituloFamiliaCBO` e `Hierarquia oficial CBO`. Títulos de origem e oficial devem ser distinguíveis até haver decisão sobre substituição; `000000` permanece marcador próprio. Dimensões `DimSexo[sexo_original]`, `DimSexo[Rotulo]`, `DimFaixaEtaria[faixa_etaria_na_ocorrencia]` e `DimFaixaEtaria[Rotulo]`. A idade representa faixa na ocorrência, derivada conforme o pipeline e não idade atual.

Medidas existentes:

- Ocupação: `[Registros de CAT]`, `[Ranking CBO por registros]`, `[Registros com CBO informado]`, `[Registros com marcador CBO 000000]`, `[Registros sem CBO informado]`, `[% preenchimento CBO]`.
- Demografia por sexo: `[Registros de CAT]`, `[Registros com sexo informado]`, `[Registros sem valor de sexo]`, `[Registros com sexo Não Informado]`, `[Registros com sexo Indeterminado]`, `[Registros sem informação útil de sexo]`, `[% preenchimento sexo]`.
- Demografia por faixa etária: `[Registros de CAT]`, `[Registros com faixa etária informada]`, `[Registros sem faixa etária informada]`, `[% preenchimento faixa etária]`.
- Para participação nas categorias, `[% do contexto selecionado]` existe, mas usa `ALLSELECTED()` sem coluna. Confirmar comportamento e denominador para cada visual; não apresentar como “percentual de pessoas” ou “participação de empregados”.

**Indicadores principais:** `[Registros de CAT]` por categoria da hierarquia CBO, sexo e faixa etária. **Complementares:** `[Ranking CBO por registros]`, medidas de registros preenchidos/ausentes, marcadores e percentuais de completude de CBO, sexo e faixa etária.

### Visualização, filtros e layout

Composição sugerida: topo com filtros de período/tipo, indicadores de registros e completude; coluna ocupacional com barras horizontais dos grandes grupos e ranking navegável até ocupação; eixo complementar por sexo e faixa etária em pequenos múltiplos ou matriz de calor; matriz selecionável para cruzamento CBO × faixa etária ou sexo com valores absolutos, inicialmente agregada em níveis amplos para evitar uma grande quantidade de células pequenas. Pirâmide demográfica só é opção se o significado da dimensão for claramente explicado e as duas categorias forem comparáveis; usar barras lado a lado ou pequenos múltiplos como alternativa neutra. Não usar Sankey sem pergunta de fluxo/ordem que o modelo não fornece.

Filtros locais: hierarquia CBO; status/código; sexo; faixa etária. Candidatos à sincronização: período de ocorrência e tipo de acidente; CBO pode sincronizar a partir da página Visão geral onde a mesma chave e semântica forem usadas. Não sincronizar `Sexo`/`FaixaEtaria` com páginas que não oferecem essas dimensões, exceto se os estados sincronizados forem explicitamente testados. Interação de seleção ocupa → medidas de distribuição demográfica; seleção em sexo/faixa etária pode filtrar ranking ocupacional. Diferenciar filtros que reduzem o denominador de medidas de completude dos filtros ignorados/removidos pela expressão. Drill CBO segue Grande grupo → Subgrupo principal → Subgrupo → Família → Ocupação; evitar permitir que o usuário interprete a hierarquia como estrutura de chefia ou progressão profissional.

### Limitações e cautelas

- **CBO:** classificação de identificação ocupacional para fins classificatórios em registros administrativos e domiciliares. Não regulamenta profissões; o MTE declara que efeitos classificatórios não regulam relação de trabalho. A referência obtida foi intitulada CBO2002, mas o próprio inventário do projeto encontrou divergência entre quantidade de títulos indicada na página geral do MTE e quantidade do arquivo de downloads; vigência por competência CAT e redistribuição/licença permanecem ressalvas. Títulos classificados não atestam tarefa efetivamente exercida no momento do acidente.
- **Sexo/idade:** dimensões têm categorias `Sem informação`, `Não Informado` e `Indeterminado`, que não são intercambiáveis. A faixa etária é derivada para a ocorrência; cobertura não é completa e a ausência não pode ser imputada. Não inferir identidade de gênero, exposição ou causalidade.
- **Proteção de células:** evitar publicar ou destacar células pequenas e combinações raras de ocupação × sexo × faixa etária. Usar agregações amplas, limiar de supressão e supressão complementar conforme a política documentada; não exibir exportações capazes de reconstruir células protegidas por diferença.
- **Indicadores:** número de Registros de CAT não é número de trabalhadores únicos, empregos, horas trabalhadas ou população ocupada. Não calcular razão “por ocupação”, risco, taxa ou comparar “probabilidade” sem denominador compatível e revisão metodológica.

### Aceitação

Conferir no contexto integral documentado: total 624.852; CBO informado 624.846, marcador `000000` seis, ausência de código CBO observada igual a zero; preenchimento útil de sexo 585.907, `Não Informado` 37.856, `Indeterminado` 1.089 e faixa etária informada 586.996/ausente 37.856. No recorte jan–set, CBO 322205 “Técnico de enfermagem” = 39.898 segundo agregação registrada; reproduzir os totais da versão do snapshot em validação, pois a Fase 4.2.5 reporta a homologação manual do v3. Testar subtotal hierárquico, rótulos e status, BLANK/sem dados, limpeza de filtros e proteção de células. Validar que o ranking é de registros com empates densos e não uma classificação de risco.

## Referências oficiais inspecionadas para este planejamento

As páginas web abaixo foram consultadas em **03/12/2026**; os resultados técnicos do enriquecimento, incluindo bytes, hashes, mapeamentos e limitações, estão nos documentos de fonte da Fase 4.2.5. O snapshot e os arquivos oficiais brutos são locais/ignorados; este plano não os reexporta.

| Instituição e recurso | Edição / granularidade | Disponibilidade, cobertura e evidência | URL e consulta | Limite para a página |
|---|---|---|---|---|
| Instituto Nacional do Seguro Social (INSS), CAT em dados abertos | Recurso público de comunicações registradas no CATWEB ou no contexto de concessão de benefício acidentário; microdados por recurso/competência segundo o catálogo e a auditoria do projeto. Cobertura nacional informada na ficha institucional. | Ficha gov.br declara origem CATWEB/benefício e cobertura Brasil. A página legado consultada informa atualização final julho/2021 e aparece expirada, portanto não é prova de disponibilidade atual do lote v3. A disponibilidade/edição aplicada ao dashboard é a do catálogo moderno, manifesto e snapshot documentados na Fase 4.2.5; modelo usa contagem de registros, sem inferir eventos únicos. | [Página gov.br INSS — CAT](https://www.gov.br/inss/pt-br/acesso-a-informacao/dados-abertos/comunicacoes-de-acidente-do-trabalho-2013-cat), consulta 03/12/2026. Catálogo/referência moderna: [dataset CAT no portal do INSS](https://dadosabertos.inss.gov.br/dataset/inss-comunicacao-de-acidente-de-trabalho-cat), consultado no projeto em 02/12/2026. | Página antiga pode estar obsoleta; para execução usar somente o snapshot selecionado e sua proveniência/manifesto. A composição B preserva sobreposição entre competências. |
| Ministério do Trabalho e Emprego (MTE), Classificação Brasileira de Ocupações (CBO) | CBO instituída em 2002; hierarquia oficial em grandes grupos, subgrupos, famílias e ocupações. Título/código consultados; pacote de downloads observado no projeto foi rotulado CBO2002. | O portal descreve finalidade de identificação classificatória em registros administrativos e domiciliares e separa essa finalidade da regulamentação legal de profissões. Referência atualizada por downloads; discrepância entre página descritiva e arquivo e versão aplicável à CAT 2026 permanecem não resolvidas. | [Portal CBO do MTE](https://www.gov.br/trabalho-e-emprego/pt-br/assuntos/cbo), consulta 03/12/2026; [downloads](https://www.gov.br/trabalho-e-emprego/pt-br/assuntos/cbo/servicos/downloads/downloads), coleta e hash do pacote documentados em `docs/pesquisas/fase-4-2-5-cbo.md`, consulta 02/12/2026. | Não é licença profissional nem prova de função executada; vigência histórica e termos de redistribuição precisam ser confirmados. |
| Instituto Brasileiro de Geografia e Estatística (IBGE), Comissão Nacional de Classificação (CONCLA), CNAE | CNAE versão 2.0; níveis nacionais de seção, divisão, grupo, classe e subclasse. A dimensão local contém hierarquia até classe. | CONCLA identifica o IBGE como gestor e informa uso estatístico e por órgãos federais em registros administrativos. A API consultada na auditoria retornou 673 classes com hierarquia; payload e SHA-256 estão registrados em `docs/pesquisas/fase-4-2-5-cnae.md`. A CNAE-Subclasses e suas edições de administração pública não devem ser confundidas com CNAE estatística. | [Classificação CNAE 2.0 — IBGE/CONCLA](https://cnae.ibge.gov.br/classificacoes/por-tema/atividades-economicas/classificacao-nacional-de-atividades-economicas.html), consulta 03/12/2026; [API CNAE v2](https://servicodados.ibge.gov.br/api/v2/cnae/classes), coleta e hash em `docs/pesquisas/fase-4-2-5-cnae.md`, consulta 02/12/2026. | A relação local a classe por prefixo é estrutural e não prova equivalência semântica, subclasse, atividade no estabelecimento ou atividade no evento. CNAE observado é atributo do empregador. |

## Critérios gerais para implementação posterior

1. Revalidar os campos e medidas contra a versão aprovada e homologada do semantic model antes de criar visuais; separar material sem commit no modelo de evidência versionada.
2. Construir cada página na fase específica, preservando todas as oito páginas previstas na arquitetura aprovada. A sequência registrada é 4.3.1 Anatomia, 4.3.2 Atividades econômicas, 4.3.3 Perfil ocupacional/demográfico, 4.3.4 Geografia dos empregadores, 4.3.5 Características dos acidentes, 4.3.6 Evolução temporal, 4.3.7 Metodologia e fontes, 4.3.8 consolidação da Visão geral/navegação e 4.3.9 avaliação crítica. Esta sequência não autoriza automaticamente qualquer implementação.
3. Para sincronização de filtros, elaborar matriz de origem, destino, campo, efeito e forma de limpeza; validar bookmarks do menu e evitar que seleção de uma página especializada produza subconjunto invisível nas demais.
4. Reconciliar cada número destacado com agregação independente no mesmo snapshot e contexto; testar integral, janeiro–setembro, Doença e ao menos uma combinação de filtros. Registrar BLANK, ausência e supressão.
5. Entregar roteiro de homologação manual com ação, resultado esperado e critério de aceite. A metodologia vigente atribui ao Codex implementação, inspeção estrutural, análise DAX, reconciliação independente, testes automatizados e revisão técnica; testes visuais/interativos são predominantemente do usuário e devem ser reportados por ele, sem atribuí-los ao Codex.
