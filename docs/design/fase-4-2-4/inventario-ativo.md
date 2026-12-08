# Inventário do Design System ativo — Fase 4.2.4

**Natureza:** inventário estrutural do PBIP local; não é uma homologação visual no Power BI Desktop nem uma aprovação estética.
**Fonte inicial:** inspeção histórica de 2 de dezembro de 2026 da página `lab_menu_funcional`. As seções anteriores documentam as páginas Visão geral e UF em atualizações datadas; a seção final, de 05/12/2026, registra a arquitetura atual e a página Metodologia.
**Estado observado nesta atualização:** 05/12/2026. A inspeção dos valores PBIR é estrutural; a aprovação geral comunicada pelo usuário não confirma individualmente cada interação. O tema apresentado em arquivo separado não foi aplicado. A seção mais recente prevalece quando atualiza descrições anteriores.

## Estado e limites

Na atualização de 03/12/2026, o relatório ativo tinha uma página, exibida como **Visão geral**, com canvas de **1920 × 1200 px** e ajuste `FitToWidth`. A seção final deste inventário atualiza a arquitetura para o estado salvo em 05/12/2026. As informações históricas acima continuam descrevendo aquela versão e não devem ser lidas como contagem atual de páginas.

Os tamanhos, cores e posições abaixo são referências observadas na definição PBIR ou nas medidas de apresentação. São valores experimentais para subsidiar o Design System, não tokens aprovados para aplicação global. A validação visual e comportamental de cada componente permanece dependente do Desktop e da avaliação humana.

## Canvas, fundo e hierarquia

| Elemento | Evidência estrutural | Referência de trabalho |
|---|---|---|
| Canvas | `page.json`: largura 1920, altura 1200 | Preservar como base inicial; qualquer mudança requer justificativa e nova avaliação de encaixe. |
| Ajuste | `displayOption: FitToWidth` | A escala aparente varia conforme a janela e a resolução do Desktop. |
| Fundo | Preenchimento de página `#F4F1EB`, transparência `0D` | Fundo claro quente. O valor de transparência está no PBIR; não inferir o aspecto final só pelo arquivo. |
| Rail recolhido | Caixa de navegação em x=0, largura 116, altura 1200; fundo `#25292B` com transparência `0D` | Estado inicial observado na estrutura. |
| Rail expandido | Caixa em x=0, largura 280, altura 1200, marcada oculta; botões textuais também ocultos | Estado alternativo controlado por bookmarks. Não há autorização para converter essas dimensões em regra global. |
| Cabeçalho | Breadcrumb x=122, y=34, 1100 × 33; título x=118, y=66, 1450 × 64; subtítulo x=122, y=126, 1500 × 38 | A estrutura tem respiros de aproximadamente 32 px entre breadcrumb/título e 0–22 px entre título/subtítulo. Validar a escala real no Desktop. |
| Escala de espaçamento | O conceito de fundo registra 8 px como unidade, com intervalos preferenciais de 16, 24 e 32 px | Referência experimental; a página ativa tem coordenadas não uniformes e não adota um grid rígido. |

## Paleta observada

| Uso observado | HEX | Evidência / ressalva |
|---|---|---|
| Canvas | `#F4F1EB` | Fundo da página ativa e do conceito de fundo. |
| Superfície de cartão | `#FFFFFF` | Medidas HTML. |
| Texto principal do cabeçalho/rail | `#25292B` | Título e rail. No Deneb, o contorno de foco usa `#202B31`. |
| Texto secundário | `#566168` | Subtítulo, rótulos e textos complementares. |
| Acento | `#E95D28` | Breadcrumb, valor principal dos cartões e estado ativo do menu. |
| Acento escuro da escala anatômica | `#A84200` | Extremo da escala dinâmica de preenchimento do Deneb; não substituir pelo acento da interface. |
| Borda / extremo claro da escala anatômica | `#DED8CF` | Borda de cartões e extremo inferior da escala dinâmica do Deneb. |
| Branco de contraste | `#FFFFFF` | Texto/ícones sobre rail, contorno dos segmentos e superfície dos cartões; o papel depende do componente. |

### Categorias, séries e rankings

| Visual | Cor registrada | Categoria/série |
|---|---|---|
| Linha mensal (visual 12) | `#E95D28` | Série única; preenchimento explícito. |
| Rosca por tipo (visual 14) | Herdado do tema padrão do Power BI; não definido no `dataPoint` do visual. | `DimTipoAcidente[Rotulo]`; o bloco `legend` define rótulos, mas não uma paleta por categoria. `themeCollection` do relatório está vazio. |
| Barras de regiões (visual 15) | `#E95D28` | Cor única explícita. |
| Ranking CNAE (visual 16) | `#E95D28` | Cor única explícita. |
| Deneb anatômico | Escala quantitativa dinâmica `#DED8CF` → `#A84200` | Campo de elegibilidade e domínio observados na especificação Vega; detalhados abaixo. |

Não há paleta categórica configurada para a rosca no PBIP. O tema experimental apresentado em arquivo separado contém `dataColors`, que pode alterar essa herança se importado; sua aplicação exige validação posterior no Desktop.

O Deneb mantém sua própria escala quantitativa: função `sqrt`, domínio zero, sem arredondamento `nice`, campo `Registros elegíveis à silhueta`, com extremos `#DED8CF` e `#A84200`. A escala está vinculada aos dados e não é substituída pelo tema experimental. Ela tem rótulos numéricos de 14 px e não declara título no bloco de legenda. O arquivo do tema é deliberadamente básico e não redefine cores específicas da anatomia.

## Tipografia e componentes

| Componente | Valor atualmente registrado | Unidade / notas |
|---|---:|---|
| Família base | Segoe UI | Cabeçalhos, menu e cartões HTML. |
| Breadcrumb | 14 | pt; negrito; `#E95D28`. |
| Título principal | 32 | pt; negrito; `#25292B`. |
| Subtítulo | 16 | pt; regular; `#566168`. |
| Segmentações: cabeçalho | 18 | PBIR `D`; unidade mantida como serializada. |
| Segmentações: itens | 16 | PBIR `D`; unidade mantida como serializada. |
| Segmentações: título do visual | 20 | PBIR `D`; unidade mantida como serializada. |
| Título de gráficos e mapa | 20 | PBIR `D`; declarado nos contêineres dos visuais. |
| Eixos de linha e barras | 16 | PBIR `D`; categoria e valor. |
| Rótulos da linha | 14 | PBIR `D`. |
| Legenda e rótulos da rosca | 14 | PBIR `D`. |
| Rótulos de barras | 16 | PBIR `D`. |
| Cartões nativos históricos ocultos | 40 (valor), 20 (categoria), 16 (título) | PBIR `D`; três visuais `card` estão `isHidden: true`, logo não são os quatro cartões expostos. |
| Menu expandido: marca | 15 | pt; negrito; branco. |
| Menu expandido: seção | 9 | pt; negrito; `#E95D28`. |
| Menu expandido: item | 11 | pt; negrito; branco. |
| Menu: texto de botão | 11 | PBIR `D`; declarado em cada botão. |
| Cartões HTML: título | 20 | px. |
| Cartões HTML: valor principal | 46 | px; negrito; linha 1.05. |
| Cartões HTML: complemento | 18 | px. |
| Cartões HTML: estado sem dados | 20 | px; peso 600. |
| Cartões HTML: padding | 8 × 18 | px, vertical × horizontal. |
| Deneb: nomes das vistas | 16 | px; peso 600; `#566168`. |
| Deneb: rótulos da escala | 14 | px; `#566168`. |

Os quatro cartões HTML usam a medida analítica `Registros de CAT` ou suas medidas derivadas através de medidas de apresentação. Os visuais medem aproximadamente 404–406 × 168 px e começam em y≈999 px. A ordem no relatório é registros de CAT, cobertura da silhueta, elegíveis e fora da silhueta. Há três visuais nativos de cartão em posições anteriores, mas todos estão marcados `isHidden: true` na página ativa; os HTML são os cartões expostos na definição atual.

Os valores nativos foram lidos dos objetos de formato PBIR de cada visual, sem conversão de unidades: segmentações 05–08 declaram texto do cabeçalho 18D, itens 16D e título 20D; linha 12 declara eixo de categoria 16D, eixo de valor 16D, rótulos 14D e título 20D; rosca 14 declara legenda e rótulos 14D e título 20D; barras 15 e 16 declaram eixos de categoria/valor e rótulos 16D, título 20D. O Deneb declara título 20D no contêiner e 16/14 px internamente na especificação Vega. Os visuais de cartão nativo 09–11 têm 40D/20D/16D, mas estão ocultos. Não inferir que esses tamanhos PBIR são equivalentes a CSS px ou pontos.

## Geometria e posições dos módulos

Coordenadas em pixels do canvas PBIR. Casas decimais foram mantidas para demonstrar o posicionamento registrado; valores aproximados servem apenas à leitura.

| Módulo | x | y | largura | altura | Função / campos observados |
|---|---:|---:|---:|---:|---|
| Segmentador de período | 179 | 164 | 366 | 104 | `DimCalendario[AnoMes]`; título Período. |
| Segmentador de tipo | 621 | 164 | 366 | 104 | `DimTipoAcidente[Rotulo]`. |
| Segmentador de CNAE | 1063 | 164 | 366 | 104 | `DimCNAE[Rotulo]`. |
| Segmentador de CBO | 1505 | 164 | 366 | 104 | `DimCBO[Rotulo]`. |
| Mapa anatômico Deneb | 179 | 304 | 570 | 470 | Duas vistas, anterior e posterior; compartilham identidade analítica por grupo. Geometria original preservada. |
| Série mensal | 779 | 304 | 1096 | 250 | `DimCalendario[AnoMes]` × `Registros de CAT`. |
| Rosca de tipo | 779 | 568 | 500 | 200 | `DimTipoAcidente[Rotulo]` × `Registros de CAT`. |
| Barras de regiões | 1293 | 568 | 582 | 200 | `DimAnatomia[grupo_anatomico]` × `Registros elegíveis à silhueta`. |
| Ranking por CNAE | 179 | 802 | 1696 | 176 | `DimCNAE[Rotulo]` × `Registros de CAT`. |
| Cartões HTML (quatro) | 178–1871 | 999 | 404–406 | 168 | Quatro medidas de apresentação HTML; ver tipografia. |

As quatro segmentações ocupam uma linha com intervalo livre aproximado de 76 px entre caixas adjacentes. O arranjo é o estado ativo inspecionado e não estabelece a grade de páginas futuras.

### Dimensões e bordas observadas

- Segmentadores: 366 × 104 px cada.
- Mapa Deneb: 570 × 470 px; o conteúdo Vega declara 548 × 420 px.
- Série mensal: 1096 × 250 px; rosca: 500 × 200 px; barras de regiões: 582 × 200 px; ranking: 1696 × 176 px.
- Cartões HTML: 404–406 × aproximadamente 168 px; raio 18 px, borda 1 px `#DED8CF`, padding 8 × 18 px.
- Contêiner do rail/textbox: borda 1D, raio 16D e `#DED8CF`; botão: arredondamento 8L. Unidades `D` e `L` são mantidas conforme o formato PBIR, sem conversão presumida.
- Segmentos Deneb: contorno branco de 2,5 px; hover com contorno `#202B31` de 2,8 px.

## Navegação lateral e ícones

O rail referencia seis recursos SVG registrados no `report.json`: `cat-visao-geral-neutro-20261201.svg`, `cat-anatomia-20261201.svg`, `cat-tendencia-20261201.svg`, `cat-detalhes-20261201.svg`, `cat-filtros-20261201.svg` e `cat-menu-20261201.svg`. Os SVGs usam `viewBox="0 0 24 24"`; os ícones são brancos sobre o rail escuro e a variação neutra de visão geral é usada pelo visual 20. Há sete arquivos `cat-*.svg` no diretório de recursos: `cat-visao-geral-20261201.svg` também está presente como arquivo, mas não aparece na lista `resourcePackages` nem é referenciado pelos visuais da página no PBIP inspecionado; seu registro/renderização não foi confirmado. A referência histórica editável [prancha `icones.svg`](../consolidacao/icones.svg) é documentação-fonte separada e não está registrada como recurso do relatório.

Na página ativa, os cinco alvos de ícone têm caixas de 40 × 40 px em x=30, com y=174, 232, 290, 348 e 406 px. Quatro botões de 44 × 44 px aparecem em x=28, y=172/230/288/346; o botão de ação do menu fica em x=28, y=404. Na navegação expandida, botões textuais de 184 × 44 px ficam em x=82, y=172/230/288/346/404. A caixa textual expandida de 280 × 1200 px também está oculta no estado inicial. A estrutura identifica bookmark para expansão; o registro de funcionamento histórico pertence aos relatórios das fases anteriores e não foi reexecutado nesta inspeção.

Os destinos adicionais representam espaços de evolução; não inferir que a simples presença de um ícone indique conteúdo implementado ou homologado. Estado e rótulo devem continuar coerentes com rotas existentes.

## Estados de interação e estados semânticos

| Estado | Evidência atual | Ausências / cautela |
|---|---|---|
| Navegação ativa | Botão de `Visão geral` e variação de ícone em `#E95D28`; os demais alvos aparecem em branco. | Estado ativo de páginas ainda não implementadas não se define por cor; somente rotas reais devem ser anunciadas. |
| Ação do menu | Botão de 44 × 44 px; fundo de destaque `#E95D28`; ícone de 22D registrado, embora `show=false` no objeto de ícone do botão. | O estado de foco por teclado não está descrito por um token visual global. |
| Seleção anatômica | A forma usa opacidade 1 para elemento selecionado e 0,35 para `__selected__ == 'off'`; mantém escala dinâmica. | Validação visual dessa expressão não foi reexecutada neste inventário. |
| Hover anatômico | Contorno `#202B31`, 2,8 px. | Estado de foco distinto de hover não está definido nesta página. |
| Indisponível | Não definido como token visual; visuais de navegação futura/oculta estão marcados `isHidden`. | Não inventar uma cor ou aparência para indisponibilidade sem direção e validação. |
| Seleção de segmentação | Configuração pertence ao visual nativo; não há estado global documentado neste inventário. | Não há token global de seleção para filtros. |
| Alerta / positivo / negativo | Não definido como paleta semântica no relatório inspecionado. | Manter “herdado/não definido” até decisão; os tons atuais de anatomia não são estados de alerta. |
| Borda/superfície | `#DED8CF` e `#FFFFFF` em cartões; rail escuro e canvas claro. | Espessuras e arredondamentos são locais aos componentes, não universais. |

## Deneb anatômico e identidade analítica

O visual Deneb recebe `DimAnatomia[grupo_anatomico]`, `Registros elegíveis à silhueta`, `Registros de CAT` e `% da região no contexto geral`. A especificação Vega contém os contornos e os nomes das vistas anterior/posterior. Os campos quantitativos vêm do modelo; cor e tooltip dependem desses campos e do grupo anatômico, sem somar a representação duplicada das duas vistas. A geometria é mantida como está no PBIP ativo.

A tooltip registrada contém nome da região, quantidade de registros de CAT e participação percentual no total de registros do contexto analítico, em formatação `pt-BR`. A medida de participação elegível permanece no modelo, mas não é listada nessa apresentação. A inspeção é estrutural: não executou DAX, não calculou os valores nem testou hover/seleção no Desktop.

## Arquivos de suporte desta fase

- [Paleta e referências de tokens](paleta-sistema.json) — inventário experimental em JSON, não aplicado.
- [Tema Power BI separado](tema-power-bi-experimental.json) — ponto de partida conservador; não importado nem aplicado.
- [Fundo comum existente](../consolidacao/background.md) e seus SVG/PNG — proposta histórica, não fundo global aprovado.
- [Componentes HTML](../componentes-html.md) — evidências e limitações anteriores dos cartões.
- Capturas não são incorporadas neste inventário: a captura antes associada à Fase 4.2.3 foi excluída desta referência por não estar validada como imagem completa e rastreável. A revisão aqui é baseada nos arquivos estruturais listados acima.

## Critérios para consolidação futura

1. Revisar estes valores junto com o usuário antes de declará-los padrões definitivos.
2. Confirmar legibilidade em escala de visualização real, contraste, cortes, foco e consistência no Desktop.
3. Tratar separadamente tokens de interface e escalas quantitativas de gráficos/Deneb.
4. Testar qualquer tema importado numa cópia ou contexto controlado antes de incorporá-lo ao PBIP, pois temas podem afetar visuais nativos existentes.
5. Manter medidas de apresentação separadas das regras de negócio e preservar dimensões, contexto e identidade analítica homologados.

## Atualização do estado ativo — 03/12/2026

Esta seção substitui os dados de menu da inspeção histórica acima quando descreve a referência atual. A página ativa é `Visão geral` (ID interno `01d52bf87b0a68da0abb`), única página do relatório, canvas de 1920 × 1200 px. Foi promovida a partir da cópia reconstruída manualmente pelo usuário, preservando os 34 visuais originais da página manual durante a consolidação. O usuário considerou aceitável a versão atual, incluindo o menu, os filtros e os ícones ampliados; isso não equivale a homologar cada interação individualmente.

| Elemento vigente | Estado estrutural observado | Limite da evidência |
|---|---|---|
| Menu recolhido | Rail 116 × 1200 px. | Dimensões PBIR; não mede escala aparente em diferentes janelas. |
| Menu expandido | Fundo 442 × 1200 px, sobreposto ao canvas. | A estrutura mantém os visuais analíticos em suas posições; comportamento de sobreposição em runtime não é inferido do JSON. |
| Ícones | SVGs de navegação, filtros, tendência, detalhe e menu em caixas de 65 × 65 px. SVGs preservam `viewBox="0 0 24 24"`, paths e proporção; filtro branco. A seta do botão de expansão é nativa e dimensionada separadamente. | Caixa e escala interna são verificáveis no PBIR/SVG; corte e aparência final exigem Desktop. |
| Segmentadores no painel | Período — `DimCalendario[AnoMes]`; tipo — `DimTipoAcidente[Rotulo]`; atividade — `DimCNAE[AtividadeExibicao]`; ocupação — `DimCBO[OcupacaoExibicao]`. Estão ocultos no estado inicial e aparecem no estado expandido. | Campos e estados foram inspecionados estruturalmente; seleção individual e combinada não é declarada como testada por esta atualização. |
| Bookmarks | Expansão e recolhimento referenciam controles da página ativa e estão configurados com `suppressData=true` e alvos específicos de visibilidade. | A configuração visa preservar contexto; a retenção real das seleções deve ser confirmada manualmente. |
| Organização | Os quatro segmentadores estão no painel expandido; a inspeção atual os observa em uma coluna vertical. | A legibilidade, a ausência de cortes e a escolha manual de valores dependem do Desktop. |

As caixas dos ícones foram ampliadas de 40 × 40 para 65 × 65 px, com centralização no rail; as referências dos bookmarks a um antigo controle de expansão foram atualizadas. A revisão estrutural comparou a configuração com o backup anterior e confirmou que segmentadores e visuais analíticos fora do menu não foram alterados nesta etapa. O usuário considerou a versão atual aceitável.

As experiências da página Anatomia e da Visão geral QHD não foram aprovadas e não fazem parte do relatório ativo. Foram removidas da ordem de páginas durante a consolidação manual; o histórico documental e cópias locais preservam os experimentos. O parâmetro exploratório `Explorar por` permanece no modelo, mas não é usado pela página ativa.

## Página UF consolidada — 04/12/2026

O usuário aprovou visualmente a página consolidada com Shape Map e ranking alternáveis. A aprovação refere-se à apresentação visual comunicada, sem afirmar que todas as interações, tooltips ou combinações de filtro foram testadas individualmente. A Visão geral foi preservada. A versão nova da página UF substitui a página anterior depois de backup local verificável e inspeção das dependências. A definição e o arquivo `brazil.states.topo` foram removidos após confirmar que nenhum visual ativo os referenciava; os recursos que mantêm referências ativas foram preservados.

A paleta aprovada do mapa tem início claro `#F5E4D7`, referências intermediárias `#EFC2A3`, `#E99565` e `#E95D28`, extremo alto `#983800` e sem dados `#DED8CF`; fundo e limites estaduais são brancos, títulos `#25292B`. As cores intermediárias são pontos de referência cromática e podem ser interpoladas pelo Shape Map. A escala se vincula à contagem de Registros de CAT.

A geometria IBGE 2025 tem 27 UFs e utiliza denominações oficiais correspondentes à dimensão; formas multipartes são admitidas. A comparação independente verificou 27/27 correspondências entre `NomeUFOficial` e `NM_UF`/`name` após normalização Unicode NFC, 27 siglas, 27 códigos IBGE únicos e nenhuma UF sem correspondência. A geometria reúne 15 MultiPolygon e 12 Polygon. As categorias sem UF identificada permanecem fora do mapa estadual e no denominador geral. Para jan–set/2026, a reconciliação independente fecha 624.843 registros: 602.404 com UF identificada, 22.439 sem informação geográfica e zero sem correspondência. SP tem 210.843 registros (33,7434%, aproximadamente 33,7% do total). O campo de UF representa o cadastro do empregador, não o local do acidente.

O ranking é a apresentação padrão estrutural: seu visual não está oculto e o Shape Map inicia oculto. A revisão percorreu seis bookmarks, campos `activeSection` e `targetVisualNames`, quatro referências `PageNavigation` e 11 ligações a bookmarks, sem referências inválidas. A alternância usa bookmarks próprios, separados dos estados do menu. A validação estrutural de alvos e estados não comprova o comportamento em runtime. No binding do Shape Map, `NomeUFOficial` é a categoria, `[Registros de CAT]` é o valor e `% da UF no contexto não geográfico` está no papel `Tooltips`; `DimUFEmpregador[Regiao]` não está vinculado. Ainda requer hover manual para conferir conteúdo e legibilidade. Cenários manuais ainda sem confirmação individual: alternar vistas após seleção cruzada e verificar/remover filtro residual; confirmar que as seleções dos segmentadores sobrevivem à troca e ao recolhimento do menu; verificar a rota de navegação, limpar filtros e revisar tooltip (UF, região, quantidade e percentual); confirmar tratamento visual de ausências; e testar legibilidade/legenda em escala usual. A aprovação visual do usuário não deve ser ampliada a esses cenários.

Em 04/12/2026 foi definida a arquitetura inicial de três páginas — `Visão geral`, `UF` e `Metodologia e fontes`. A atualização final abaixo registra a implementação aprovada da terceira página em 05/12/2026. A arquitetura histórica de oito páginas fica preservada apenas como histórico.

## Arquitetura e página Metodologia aprovadas — 05/12/2026

O PBIP salvo contém três páginas, nesta ordem, todas com canvas de **1920 × 1200** e `FitToWidth`:

| Página | ID PBIR | Visuais no estado salvo |
|---|---|---:|
| Visão geral | `01d52bf87b0a68da0abb` | 35 |
| UF | `50ee852369d12089ff95` | 33 |
| Metodologia e fontes | `d3c28e5ef6a742a5b7f1` | 42 |

O usuário aprovou a página Metodologia no estado salvo após os ajustes implementados e ajustes manuais diretamente no relatório. A aprovação geral não afirma que cada controle ou cenário foi testado separadamente no Desktop. As posições abaixo foram lidas dos arquivos PBIR atuais e arredondadas para duas casas; são inventário do estado observado, não uma especificação de componentes reutilizáveis para outras páginas.

| Grupo na página Metodologia e fontes | Construção e posição PBIR observada |
|---|---|
| Quatro cartões superiores | 4 visuais HTML independentes; y=155,22; altura=110,56; x≈180,73 / 610,23 / 1.039,73 / 1.469,24; larguras≈406,11 / 406,11 / 403,99 / 403,99. Grade e espaçamento tomam a página Visão geral como referência. Mantêm conteúdo e medidas informativas; os subtítulos finais de versão, como “Snapshot v3”, foram removidos. |
| Título “Do dado público à análise” | Caixa de texto nativa separada; x=165,85; y=265,78; 1.692,49 × 38,27. |
| Etapas do fluxo | 6 visuais HTML separados; y=304,05; altura=155,22; larguras≈274,29–276,41, distribuídos entre x≈165,85 e 1.581,93. Identificadores 16 px, títulos 20 px e descrições 22 px, conforme direcionamento específico do usuário. Os cartões não usam a borda branca externa que antes simulava um agrupamento. |
| Qualidade dos dados | 4 visuais HTML independentes; y=460; altura=255; largura=408; x=154 / 590 / 1.026 / 1.462. Preservam conteúdo e medidas aprovados; os subtítulos finais de versão foram removidos. |
| Blocos editoriais inferiores | 4 composições nativas — Período e Composição B, Limitações analíticas, Glossário, Fontes oficiais e referências — em duas colunas e duas linhas. Superfícies principais observadas em cerca de 834,25 × 232 px; primeira linha y≈718,67 e segunda y≈967,44–968,92. Caixas de texto e formas mantêm hierarquia e preenchimento internos. |
| Fontes oficiais | 4 botões nativos dentro do bloco de referências, preservando links para CAT/INSS, CBO/MTE, API CNAE/IBGE e malha estadual IBGE 2025. |

A página tem 42 visuais PBIR: 14 HTML, 12 caixas de texto, 12 botões de ação e 4 imagens. Os 14 HTML correspondem aos quatro cartões superiores, seis etapas e quatro cartões de qualidade. Não foram incluídos novos componentes HTML nos quatro blocos editoriais inferiores. A verificação estrutural não mede renderização, cortes, rolagem, foco ou comportamento em runtime. Para decisões metodológicas e fontes, consulte a [reconciliação de qualidade](../../pesquisas/fase-4-3-3-qualidade.md) e o [relatório da Fase 4.3.3](../../relatorios/fases/fase-4-3-3.md).

## Encerramento funcional da Fase 4.3.4 — 07/12/2026

Esta atualização registra o estado ativo posterior à homologação manual reportada pelo usuário para os segmentadores de período e a barra de filtros nas páginas `Visão geral` e `UF`. Os valores anteriores das seções datadas permanecem como registros históricos; este estado PBIR mais recente os atualiza onde indicado.

| Elemento | Estado PBIR em 07/12/2026 |
|---|---|
| Visão geral | 36 visuais; página ativa salva; segmentador de período `94ff8b958a454fef8205`, em x=23,39; y=559,24; largura=393,36; altura=140,33. |
| UF | 34 visuais; segmentador de período `fb612cc2435fef68f4f4`, em x=23,39; y=559,24; largura=393,36; altura=140,33. Refinamentos de posição e visibilidade salvos pelo usuário foram preservados. |
| Metodologia e fontes | 42 visuais; alterações manuais de espaçamento e refinamento de cor salvas pelo usuário foram preservadas. |
| Campo dos segmentadores | `DimCalendario[Mes]` nos dois visuais de período. O modo Dropdown e a configuração existente de seleção múltipla foram preservados. `Mes` deriva dos nomes de mês `pt-BR` e tem `sortByColumn: MesNumero`. |
| Restrição temporal | Os filtros de página das duas páginas analíticas continuam vinculados a `DimCalendario[AnoMes]` e contêm exatamente `2026-01` a `2026-09`. Os gráficos mensais continuam usando `AnoMes`. |
| Barra de filtros — Visão geral | Visual HTML `7cc151df12b8988a7113`; x=978; y=30; largura=880; altura=90. |
| Barra de filtros — UF | Visual HTML `49b22900d8bb453e953b`; x=920,66; y=29,77; largura=937,67; altura=90. |

A medida compartilhada `FatoCAT[HTML | Filtros aplicados]` passa a ler `DimCalendario[Mes]`: para uma seleção apresenta o nome completo do mês; para várias seleções apresenta a quantidade. A comparação com o conjunto-base e a referência `AnoMes` continuam distinguindo o período analítico das seleções adicionais e preservando a apresentação em interações cujo filtro temporal continue em `AnoMes`. Não foram alterados medidas de negócio, relações de datas, segmentadores de outras dimensões ou a janela analítica.

O usuário reportou homologação manual dos segmentadores e da barra nas duas páginas em 07/12/2026. A aprovação não enumera cenários individuais. O Codex não automatizou o Desktop nesta execução. Foram validados estruturalmente os 127 arquivos JSON PBIR, os campos dos dois segmentadores, o modo Dropdown, a ordenação cronológica do calendário, a restrição jan–set/2026 e a referência da barra aos campos de período; a suíte Python executou 104 testes sem falhas, com 1 ignorado por limitação de symlink do ambiente. O [relatório da Fase 4.3.4](../../relatorios/fases/fase-4-3-4.md) detalha evidências e limites.

## Auditoria estrutural do relatório — Fase 5.1, 07/12/2026

O estado atual mantém as três páginas acima com 36 visuais em `Visão geral`, 34 em `UF` e 42 em `Metodologia e fontes`. A leitura estrutural dos 127 JSON PBIR não encontrou erro sintático. A verificação de recursos encontrou referências a todos os 10 SVGs e à malha Shape Map. Os detalhes de modelo, navegação, dependências, armazenamento, limitações do validador offline e candidatos de retenção constam no [relatório da Fase 5.1](../../relatorios/fases/fase-5-1.md). Esses dados não constituem validação de runtime ou aprovação visual independente.

## Atualização estrutural do relatório — Fase 5.2, 07/12/2026

A arquitetura mantém três páginas na ordem aprovada. Os cartões ocultos sem referências foram removidos; as contagens são 33 em `Visão geral`, 34 em `UF` e 42 em `Metodologia e fontes` (109 no total). Bookmarks e visuais ocultos ainda vinculados foram preservados.

| Área | Estado PBIP observado após a Fase 5.2 |
|---|---|
| Visão geral | 33 visuais. Três cartões ocultos removidos após confirmar ausência de referências externas aos próprios arquivos. Menu, bookmarks, filtros e demais elementos preservados. |
| UF | 34 visuais. Shape Map mantém categoria, contagem, gradiente e denominador; tooltip contém `FatoCAT[Região brasileira]`. A geometria ativa serializada tem 33.365.511 bytes e é estruturalmente idêntica à candidata simplificada compacta de 6.464.905 bytes; ambas correspondem às 27 UFs. |
| Metodologia e fontes | 42 visuais, composição preservada. |
| Modelo semântico | 14 tabelas, 98 colunas, 69 medidas e 13 relacionamentos. As 68 medidas anteriores permanecem; `Região brasileira` é a única adicionada, de apresentação. O catálogo DAX contém as 69 medidas atuais. |
| Parâmetro `Explorar por` | Tabela sem bindings nas páginas, medida ou relação de negócio dependente removida junto com referências auxiliares. |
| PBIP anterior | Conjunto legado de 23 arquivos e 59.586 bytes arquivado em `powerbi/arquivo-historico/`. |
| Geometria original | Preservada com SHA-256 `e7b6f89d511e763809dc3ed5e0692b149ddc546f74105f2b1e69ee6f0241f4e1` em `powerbi/recuperacao-fase-5-2/`, fora da definição ativa. |
| Armazenamento local | Nove pares autorizados removidos (636.168.987 bytes lógicos); dois outros pares foram mantidos. Snapshots v2/v3, dados brutos, contratos e publicação ativa preservados. |
| JSON PBIR | 124 definições; referência do Shape Map permanece no caminho do recurso ativo. |

A soma lógica de `data/` caiu de 3.601.240.579 para 2.965.071.592 bytes. A leitura do espaço livre no volume D: imediatamente antes/depois indicou +636.207.104 bytes. Em 07/12/2026, o usuário reportou homologação manual do PBIP e confirmou o funcionamento geral; os cenários individuais não foram enumerados. Cinco definições de visuais UF também registram o estado `isHidden` salvo no PBIP aprovado. Desktop não foi automatizado pelo Codex. O roteiro de regressão está no [relatório da Fase 5.2](../../relatorios/fases/fase-5-2.md). Gitleaks, commits e exportações são registrados nos encerramentos das Fases 5.2 e 5.3.
