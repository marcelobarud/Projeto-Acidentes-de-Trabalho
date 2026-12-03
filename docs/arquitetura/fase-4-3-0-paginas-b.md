# Fase 4.3.0 — planejamento analítico das páginas 5 a 8

**Estado:** planejamento; nenhuma página ou medida foi implementada nesta entrega.
**Referência do modelo inspecionado:** HEAD `db0b5706528259bb61967422e9cc6c11880e1f4b`, com alterações locais em TMDL já salvas pelo usuário. Campos e medidas foram conferidos nos arquivos TMDL locais em 03/12/2026; alterações locais foram tratadas como referência de leitura e não foram editadas.
**Recorte inicial proposto:** snapshot dimensional v3, Composição B, janeiro a setembro de 2026, contagem de **Registros de CAT**.

Este documento detalha somente as páginas **Geografia dos empregadores**, **Características dos acidentes**, **Evolução temporal** e **Metodologia e fontes**, correspondentes às etapas futuras 4.3.4 a 4.3.7. A aprovação para planejar oito páginas não autoriza sua implementação: cada etapa continua dependente de autorização específica. A especificação geral de identidade, navegação, filtros comuns e consolidação permanece no plano da Fase 4.3.0 e nos documentos centrais.

## Regras comuns

- A medida base é `[Registros de CAT] = COUNTROWS(FatoCAT)`. Um registro da publicação não equivale necessariamente a acidente ou pessoa únicos; não deduplicar.
- Usar `data_acidente` como período da ocorrência por padrão e declarar o papel de data no título/subtítulo. A medida `[Registros pela data de emissão]` ativa a relação inativa com a data de emissão; ela não deve ser misturada silenciosamente com ocorrências.
- Apresentar as categorias de ausência, marcador, não informado e sem correspondência como estados distintos, sempre que aplicável. `BLANK`/ausência de linha não quer dizer zero nem inexistência de ocorrências.
- Padrão de entrada: 01/01/2026–30/09/2026. Outubro contém apenas nove registros e é parcial no snapshot consultado; não deve ser exibido como mês completo nem comparado diretamente com meses completos.
- Os filtros comuns candidatos à sincronização são período de ocorrência, tipo de acidente, CNAE, CBO, sexo e faixa etária. O comportamento de sincronização, limpeza, retenção de seleção e interações precisa ser homologado no PBIP; não há decisão aqui para mudar a implementação vigente.
- Denominadores percentuais precisam remover apenas a dimensão cuja distribuição se está exibindo e preservar os filtros externos. Medidas com `ALLSELECTED()` dependem da consulta do visual e precisam de teste no relatório antes de serem usadas como proporção universal.
- Nenhuma contagem de CAT sem população/exposição compatível deve ser rotulada como taxa, risco, incidência ou probabilidade. Associações descritivas não estabelecem causalidade.
- Manter dimensões de página, menu lateral retrátil, escala tipográfica, paleta, cartões HTML e padrões de interação do DESIGN.md, sem reconstruir componentes já homologados.

## Página 5 — Geografia dos empregadores

### Objetivo e perguntas

Descrever como os registros se distribuem por **UF/região cadastral do empregador** no período e nos filtros escolhidos. Responder: quais UFs/regiões concentram mais registros no contexto? Qual a participação de cada uma no total filtrado? Quanto do recorte está classificado como sem informação ou sem correspondência? Como a distribuição muda por tipo, atividade econômica, ocupação ou período?

Não responder onde ocorreu o acidente, onde reside o trabalhador ou qual UF tem maior risco. A geografia integrada identifica a localização cadastral do empregador, não a unidade/estabelecimento necessariamente associado ao evento.

### Campos reais e medidas

- `DimUFEmpregador[RegiaoBrasileira]`, `[SiglaUF]`, `[NomeUFOficial]`, `[CodigoIBGE_UF]`, `[StatusCorrespondenciaUF]`; `Chave` é técnica/oculta.
- `FatoCAT[uf_empregador_key]` relaciona a dimensão UF à fato; o modelo contém 29 membros de UF. A agregação v3 de referência para jan–set/2026 em SP é 210.843 registros.
- Dimensões de contexto existentes: `DimCalendario`, `DimTipoAcidente`, `DimCNAE`, `DimCBO`, `DimSexo`, `DimFaixaEtaria`, `DimAnatomia`, `DimNaturezaLesao` e `DimAgenteCausador`.
- Medida existente: `[Registros de CAT]`. Também existe `% do contexto selecionado`, porém seu denominador `ALLSELECTED()` deve ser validado no visual e não substitui automaticamente uma medida territorial de participação.
- Não existe atualmente medida específica de participação geográfica nem geometria de mapa no modelo. Eventual medida nova deverá ter especificação de filtro explícita e teste independente; exemplos de nome para uma proposta futura: `% dos registros no contexto sem filtro de UF do empregador` e contagem de registros com/sem correspondência cadastral. Não são medidas implementadas nem aprovadas.

### Visualizações e organização conceitual

1. Faixa superior com título, rótulo explícito “localização cadastral do empregador” e filtros temporais/tipo.
2. Cartões: registros de CAT no contexto; UFs presentes com registros (se a medida for formalizada); parcela classificada/ausente (somente após especificar e validar a medida).
3. Área principal: ranking horizontal de UF com contagem; seleção de uma UF pode filtrar os demais visuais. Ordenação descendente, rótulos de valor e eixo começando em zero.
4. Área complementar: distribuição por Grande Região; pode usar barras empilhadas ou treemap, com tamanho proporcional explicitamente rotulado como contagem, sem sugerir superfície/população.
5. Tabela compacta ou matriz Região → UF com código, nome, contagem, participação (se aprovada) e estado de correspondência. A categoria “Sem informação” permanece visível; valores pequenos seguem política de divulgação definida no projeto.
6. Mapa coroplético é apenas uma opção condicional para uma etapa futura: a dimensão atual não traz polígonos/coordenadas. Só considerar após validar a malha, versão territorial, chave IBGE e comportamento de ausências; não descarregar mapas externos em runtime nem criar uma aparência geográfica sem dado espacial.

### Filtros, interações e detalhamento

- Filtros locais: Região do empregador, UF, intervalo de data de ocorrência, tipo de acidente; opcionais e sujeitos a espaço: CNAE e CBO.
- Candidatos à sincronização: data, tipo, CNAE e CBO conforme padrão global. Região/UF deve permanecer local por evitar que a seleção geográfica contamine outras páginas sem intenção; avaliar sincronização explicitamente.
- Seleção em barras ou matriz cruza os demais visuais da página. Clique em região pode filtrar UFs da tabela; clique em UF deve manter o destaque de contexto e oferecer limpeza visível. Tooltips informam “Registros de CAT” e a natureza cadastral do recorte.
- Drill hierárquico Região → UF; não há drill para município no modelo integrado. Drillthrough para “Características” pode preservar UF/Região somente se a navegação e o contexto forem testados e expuserem claramente a localização do empregador.

### Limites e homologação proposta

O mapa pode refletir endereço cadastral e não local do acidente, residência ou local de trabalho. A UF não mede exposição, número de trabalhadores, horas trabalhadas, população coberta nem risco. Município, CID-10 e UF de ocorrência continuam bloqueados/não integrados; não substituir UF de ocorrência por UF do empregador. A base geográfica documentada foi reconciliada para a Composição B atual, mas o processo não deve ser tratado como genérico para novos snapshots sem revalidação.

Critérios: soma de UFs mais estados de ausência/correspondência reconcilia com total do contexto; SP em jan–set/2026 retorna 210.843 no snapshot de referência; soma das regiões coincide com UFs; nenhuma visualização se intitula geografia do acidente; filtros de data/tipo/CNAE/CBO preservam contagens esperadas; mapa fica fora do aceite se não houver geometria validada; tooltip e seleção/limpeza testadas manualmente no Desktop.

## Página 6 — Características dos acidentes

### Objetivo e perguntas

Caracterizar o conteúdo publicado nas CAT por tipo do acidente, natureza da lesão, agente causador e indicação de óbito. Responder: quais categorias aparecem com maior frequência? Como variam entre tipo de acidente, ocupação, setor, anatomia e tempo? Qual a completude observada em cada campo?

### Campos reais, indicadores existentes e lacunas

- `DimTipoAcidente[Rotulo]`, `[tipo_acidente_original]`.
- `DimNaturezaLesao[Rotulo]`, `[natureza_lesao_original]`.
- `DimAgenteCausador[Rotulo]`, `[agente_causador_original]`.
- `FatoCAT[indicador_obito_acidente]` com estados publicados; não é identificador de morte única.
- Contexto cruzado pode usar `DimAnatomia[grupo_anatomico]`/atributos originais validados, `DimCBO`, `DimCNAE`, `DimCalendario`, `DimSexo` e `DimFaixaEtaria`.
- Medidas existentes: `[Registros de CAT]`, `[Ranking natureza da lesão por registros]`, `[Ranking agente causador por registros]`, `[Registros com natureza da lesão informada]`, `[% preenchimento natureza da lesão]`, `[Registros com agente causador informado]`, `[% preenchimento agente causador]`, `[Registros com indicação de óbito]`, `[Registros sem indicação de óbito]`, `[% de registros com indicação de óbito]`.
- Medidas de ranking do modelo são densas e respeitam `ALLSELECTED`; hierarquias/empates e os filtros cruzados do desenho proposto precisam de validação. Não existe ranking próprio por tipo, nem medidas específicas de participação em tipo; qualquer nova medida deve ser proposta e reconciliada, não presumida.

### Visuais, filtros e interação

Composição proposta: topo com cartões de registros e completude (natureza/agente); duas colunas principais com rankings horizontais para natureza e agente, com rótulos integrais e opção Top N; faixa inferior com barras empilhadas 100% ou matriz para categorias por tipo de acidente e uma visualização simples da indicação de óbito, sempre com contagem e rótulos. Evitar Sankey: as dimensões não indicam transições ou sequências entre eventos. Evitar dispersão de categorias sem variável quantitativa ou exposição comparável.

Filtros locais: tipo, natureza, agente e, opcionalmente, grupo anatômico. Filtros sincronizados candidatos: data de ocorrência, tipo, CNAE, CBO, sexo e faixa etária. Selecionar uma categoria filtra os rankings paralelos apenas se a relação for substantivamente útil e legível; por padrão, interação cruzada entre natureza e agente deve ser destaque ou filtro explicitamente decidido, não associação causal implícita. Drill de natureza/agente até o rótulo original só pode usar campos da dimensão atual; proteger espaço e preservar diferenças entre ausência, marcador e “Não informado”.

### Limites e homologação proposta

“Típico”, “Trajeto” e “Doença” são classificações publicadas no recorte CAT; tabelas de natureza/agente e sua ordenação descrevem registros, não mecanismo causal, gravidade clínica ou risco. “Indicação de óbito” no registro não conta óbitos únicos nem é uma medida de mortalidade. Ausências, descrições desconhecidas e categorias genéricas não devem ser escondidas em “Outros”. Percentual de preenchimento é medida de disponibilidade do campo, não de sua validade substantiva.

Critérios: cada ranking ordena pela contagem correta após filtros; contagens e preenchimento coincidem com as medidas homologadas; estados não informados continuam discerníveis; seleção simples, múltipla, limpeza e filtros combinados mantêm denominadores esperados; tooltips usam rótulos de origem/oficiais com proveniência quando pertinente; os títulos não usam “causa”, “risco” ou “mortalidade” sem medida e evidência correspondentes.

## Página 7 — Evolução temporal

### Objetivo e perguntas

Mostrar como os registros são distribuídos no tempo segundo a data de ocorrência, com cortes por tipo, CNAE, CBO, região/UF do empregador e categorias selecionadas. Responder: quais meses completos tiveram mais registros? Como evolui o acumulado dentro da seleção? Como o perfil mensal por tipo se distribui? A quantidade por data de emissão difere em que período, quando esta perspectiva for explicitamente selecionada?

### Campos e medidas reais

- `DimCalendario[Data]`, `[Ano]`, `[Trimestre]`, `[MesNumero]`, `[Mes]`, `[AnoMes]`. `Mes` ordena por `MesNumero`.
- `FatoCAT[data_acidente]` usa a relação ativa; `FatoCAT[data_emissao_cat]` usa relação inativa ativada pela medida de emissão.
- Medidas existentes: `[Registros de CAT]`, `[Registros pela data de emissão]`, `[Registros no acumulado do ano]`, `[Registros acumulados no período selecionado]`, `[Registros no período anterior]`, `[Variação absoluta contra período anterior]`, `[Variação percentual contra período anterior]` e `[Média mensal em meses completos homologados]`.
- A lógica de período anterior aceita somente um mês completo dentro de jan–set/2026 quando há mês anterior completo na janela; janeiro não tem mês anterior homologado. Outubro parcial, períodos múltiplos e comparações fora da janela ficam vazios. A média exige no mínimo dois meses completos consecutivos homologados. Essas regras devem ser visíveis na interface; não preencher BLANK com zero.

### Visuais, filtros e interação

Visual principal: linha ou coluna por `AnoMes` de registros por data de ocorrência; rótulos de valores em escala legível e meses ordenados cronologicamente. Complemento: pequeno múltiplo por tipo ou barras empilhadas mensais, sem eixo duplo. Indicadores complementares: acumulado selecionado, média mensal apenas quando a condição da medida for satisfeita, e variação contra mês anterior com indicação de indisponibilidade. Uma alternância explícita “Data de ocorrência / Data de emissão” pode ser considerada; alternativamente, dois painéis separados, com subtítulos e rótulos que deixem as duas datas inequívocas.

Filtros locais: intervalo de data e granularidade (mês/trimestre) se a navegação não simplificar. Candidatos à sincronização: período de ocorrência, tipo, CNAE, CBO, sexo e faixa etária. Se alternar para emissão, assegurar que o filtro do calendário se aplique à relação pretendida. Seleção de um mês cruza visuais, mantendo tipo e demais dimensões; o eixo não deve exibir mês sem dados como zero sem regra explicada. Drill ano → trimestre → mês pode usar hierarquia já existente; granularidade diária não é padrão para evitar densidade e falsa precisão.

### Limites e homologação proposta

O período aprovado é um recorte de 2026, não uma série histórica apta a tendência estrutural, sazonalidade, pré/pós ou comparação anual. Setembro é o fim da janela aprovada, e outubro no snapshot tem nove registros parciais. Não inferir aceleração, desaceleração, sazonalidade ou efeito de política. Data de emissão e data de ocorrência são eventos diferentes; diferença entre séries não deve ser apresentada como atraso médio ou tempo de notificação sem análise própria.

Critérios: total do eixo mensal jan–set reconcilia com 624.843; outubro aparece como parcial com 9 registros quando incluído e fora de comparações de mês completo; ordenação Jan→Set correta; acumulado selecionado respeita filtros; Janeiro e outubro não exibem comparação anterior indevida; variações e média coincidem com DAX em cenários aprovados e agregações independentes; alternância entre papéis de data é legível e testada.

## Página 8 — Metodologia e fontes

### Objetivo e perguntas

Permitir que a pessoa leitora compreenda unidade, período, composição, proveniência, regras, limitações e estado das fontes sem tratar um indicador como mais confiável do que a evidência permite. Responder: o que é contado? O que compõe B? Que datas e versões alimentam o relatório? Que campos foram enriquecidos, bloqueados ou mantidos como origem? Que comparações são permitidas?

### Conteúdo e dados reais

Página predominantemente editorial, alimentada por texto e metadados documentados, não por novas medidas no modelo. Blocos: (1) unidade “Registros de CAT”; (2) composição B e janela; (3) fluxo fonte oficial → tratamento Python → snapshot v3 → modelo Power BI; (4) definições de data de ocorrência/emissão; (5) avisos de não deduplicação e ausência; (6) ficha das fontes com instituição, edição/versão, URL, hash, consulta/coleta e limite; (7) campos integrados, pendentes e bloqueados; (8) método de supressão de células e contato/versão do relatório quando definidos. Hiperlinks devem abrir fonte oficial diretamente e não expor caminhos locais, nomes de arquivos brutos ou metadados de pessoas.

Fontes estruturadas já documentadas no projeto: publicações CAT do Ministério da Previdência/INSS, classificações CBO do MTE, CNAE 2.0 do IBGE/CONCLA e referências territoriais do IBGE. O conteúdo dessa página deve replicar a documentação de referência versionada, não buscar a versão “mais recente” em tempo de abertura e não incluir resultados de pesquisas que ainda não foram aprovados.

### Apresentação, filtros e interação

Layout em duas colunas: definições/metodologia à esquerda e catálogo compacto de fontes/versionamento à direita; linha inferior com limitações e estados de integração. Usar cartões informativos, tabelas curtas e diagrama de fluxo estático; evitar visuais de dados que induzam o usuário a imaginar relação quantitativa. Não requer filtros analíticos locais. O menu principal e links para páginas permanecem disponíveis. Se a barra global sincronizada continuar visível, as fichas de fonte e conteúdo metodológico permanecem invariantes aos filtros e um rótulo informa “esta página documenta o método, não representa recorte filtrado”. Não criar interação cruzada com as páginas de dados.

### Limites e homologação proposta

Uma ficha bibliográfica não resolve licença, vigência temporal ou compatibilidade semântica. A CBO observada é identificada como pacote CBO2002, sem vigência aplicável a cada CAT estabelecida; a página de downloads não esclareceu os termos de redistribuição. A descrição CNAE foi associada por prefixo de classe, associação estrutural que não valida subclasse ou atividade efetivamente executada; a correspondência com rótulo CAT não deve ser apresentada como equivalência administrativa comprovada. Geografia representa localização cadastral do empregador. UF de ocorrência, município e CID-10 permanecem bloqueados/não integrados segundo os diagnósticos documentados. A página deve refletir os estados “observado”, “hipótese”, “recomendação” e “decisão aprovada” separadamente.

Critérios: toda referência mostra órgão, designação/edição observada, URL, data de consulta e evidência (arquivo/hash quando legalmente disponível); todas as ressalvas estão visíveis e sem texto que sugira causa/risco; links oficiais abrem; nenhum caminho de máquina, microdado ou conteúdo de referência não autorizado é publicado; conteúdo permanece estável frente a filtros; responsividade/legibilidade e navegação por teclado são avaliadas manualmente.

## Referências oficiais consultadas

Consulta documental e web em **03/12/2026**. A tabela dá instituição, edição observada, URL e evidência usada na proposta. Os hashes abaixo correspondem aos payloads registrados no inventário local, não a novos downloads feitos nesta atividade.

| Instituição e recurso | Edição observada / disponibilidade e cobertura | Evidência consultada | Limitação relevante |
|---|---|---|---|
| Ministério do Trabalho e Emprego (MTE), [Downloads CBO](https://www.gov.br/trabalho-e-emprego/pt-br/assuntos/cbo/servicos/downloads/downloads) | Página atualizada em 06/06/2025; oferece “Estrutura CBO (CSV)” em ZIP e arquivos CBO2002 por nível. | Página oficial acessada em 03/12/2026; link e atualização visíveis na página. Cache examinado em 02/12/2026: ZIP 1.661.520 bytes, SHA-256 `a60304e56749240d7ade454c8c81fb784b78f5a8e734b650e39b9e3acb49695b`; inventário local `docs/pesquisas/fase-4-2-5-referencias.md` e pesquisa CBO. | O pacote CBO2002 não fixa por si só a vigência de cada título para cada CAT; contagem estrutural diverge da página de informações gerais; termos explícitos de redistribuição não foram localizados. Não publicar o ZIP ou grandes trechos sem decisão de direitos. |
| IBGE/CONCLA, [CNAE 2.0](https://cnae.ibge.gov.br/classificacoes/por-tema/atividades-economicas/classificacao-nacional-de-atividades-economicas.html) e [API de classes CNAE v2](https://servicodados.ibge.gov.br/api/v2/cnae/classes) | CNAE versão 2.0; estrutura oficial divulgada com 21 seções, 87 divisões, 285 grupos, 673 classes e 1.301 subclasses. A API de classes usada no enriquecimento tinha 673 classes. | Página oficial CNAE consultada na pesquisa oficial em 03/12/2026 e inventário anterior; payload da API consultado em 02/12/2026 com SHA-256 `79a99d49b0c5a578c50860485970e025762e5e9ea346e486b5e0105266b4c846`, referido em `docs/pesquisas/fase-4-2-5-referencias.md` / `fase-4-2-5-cnae.md`. Resultado de busca oficial descreve CNAE como classificação adotada pelo sistema estatístico e registros administrativos federais. | Chave CAT de quatro algarismos foi associada ao prefixo de classe IBGE de cinco dígitos; univocidade estrutural não comprova semântica, atividade do estabelecimento ou subclasse. Snapshot apresenta 25 códigos informados sem correspondência e 21.897 ausências; não inferir descrição ausente. |
| IBGE, [Divisão Territorial Brasileira (DTB)](https://www.ibge.gov.br/geociencias/organizacao-do-territorio/estrutura-territorial/23701-divisao-territorialbrasileira) | DTB 2025, tabelas de municípios e demais unidades territoriais; página oferece arquivos ODS/XLS e documentação técnica/legal. Referência integrada à dimensão UF usa recurso territorial com data-base 31/12/2025, conforme pesquisa geográfica. | Página oficial acessada em 03/12/2026; conjunto territorial DTB 2025. Pesquisa de integração registra hashes dos recursos brutos localmente, 27 membros UF e reconciliação geográfica na composição B. | A dimensão ativa contém apenas UF/região, não município nem geometria; data-base da referência não comprova localização cadastral histórica na data da CAT. Não transformar essa dimensão em mapa sem validar malha e semântica. |
| MTE / previdência e INSS, documentação de dados de CAT | Composição B homologada e janela de ocorrência jan–set/2026; detalhe da publicação e arquivos nos documentos da Fase 4.2.5. | Referências oficiais e hashes inventariados em `docs/pesquisas/fase-4-2-5-fontes.md` e `fase-4-2-5-referencias.md`; modelo snapshot v3 reconciliado: 624.852 registros integrais, 624.843 em jan–set. | Não usar a contagem como acidentes ou pessoas únicas. O material de referência deve manter competência, tipo de CAT e versão identificados e respeitar termos/limites de redistribuição da origem. |

### Trilha das afirmações

- **Observação:** dimensões e atributos listados nesta página foram encontrados nos arquivos TMDL locais; existem 47 medidas catalogadas e as agregações/limitações descritas nos relatórios técnicos.
- **Observação:** a página oficial MTE disponibiliza a estrutura CBO em CSV/ZIP, com atualização de 06/06/2025; os termos de redistribuição e a vigência CBO aplicável a cada CAT não foram estabelecidos.
- **Observação:** a classificação IBGE consultada é CNAE 2.0; a API retornou 673 classes na captura auditada, e os códigos presentes foram associados estruturalmente por prefixo documentado.
- **Hipótese de desenho:** filtros temporais/tipo/CNAE/CBO sincronizados e distribuição em rankings serão úteis nas quatro páginas; usabilidade e interações ainda precisam ser testadas no relatório completo.
- **Recomendação:** conservar ausência e falha de correspondência como categorias, exibir o rótulo cadastral da geografia, e manter toda medida nova como proposta até especificação, reconciliação e aprovação.
- **Decisão aprovada:** planejar oito páginas na arquitetura. **Não é decisão aprovada** remover/combinar páginas, publicar mapa, adicionar medidas, modificar o modelo ou iniciar implementação das etapas 4.3.4–4.3.7.

## Referências internas do projeto

- [Catálogo de medidas DAX — CAT 2026](catalogo-medidas-cat-2026.md)
- [Arquitetura do modelo dimensional](modelo-dimensional-cat-2026.md)
- [Relatório da Fase 4.2.5](../relatorios/fases/fase-4-2-5.md)
- [Inventário de referências oficiais — Fase 4.2.5](../pesquisas/fase-4-2-5-referencias.md)
- [Validação CNAE — IBGE/CONCLA](../pesquisas/fase-4-2-5-cnae.md)
- [Validação CBO — MTE](../pesquisas/fase-4-2-5-cbo.md)
- [Integração geográfica UF do empregador](../pesquisas/fase-4-2-5-geografia-integracao.md)
- [Design System vigente](../../DESIGN.md)

## Critério de aceite deste planejamento

Este documento cobre as quatro páginas atribuídas, diferencia campos/medidas existentes de propostas, e registra objetivos, questões, visuais, filtros, interações, drill, disposição, limites e critérios de homologação. A entrega não demonstra páginas, visualizações, cálculos novos, filtros sincronizados ou interações em execução. O planejamento será submetido à revisão e aprovação humana junto com a arquitetura completa de oito páginas antes de qualquer implementação.
