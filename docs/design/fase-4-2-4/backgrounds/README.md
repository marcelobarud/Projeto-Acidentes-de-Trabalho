# Backgrounds reutilizáveis — Fase 4.2.4

**Estado:** arquivos de referência, não aplicados ao PBIP. A página aprovada continua com a propriedade de fundo nativa e os componentes interativos próprios. A homologação visual antes de aplicar um fundo continua necessária.

## Nível 1 — base comum

[SVG editável](base.svg) · [PNG 1920 × 1200](base.png). A superfície uniforme `#F4F1EB` cobre o canvas 1920 × 1200. A área de navegação fica reservada, mas sem pintura adicional: o menu real é um componente de objetos, não um elemento estático incorporado à imagem. A faixa recolhida do PBIP ocupa `x=0..116` e a expandida `x=0..280`, ambas em `y=0..1200`. Pintar a faixa escura no fundo duplicaria a superfície do menu existente e poderia gerar artefatos ao mudar de estado.

O SVG contém apenas um retângulo visível e metadados sobre a área reservada. O PNG é o raster correspondente, sem textos, indicadores, botões, filtros ou seleções. A imagem não contém a linha `y=150` do conceito experimental anterior, que não corresponde a um divisor confirmado no PBIP atual.

## Nível 2 — composição específica de página

Na Visão geral **não foi criado um segundo fundo definitivo**: as superfícies já pertencem aos cartões e visuais aprovados. Repintá-las no fundo duplicaria bordas e dificultaria mover os componentes; capturar conteúdo dinâmico impediria a interação. Se uma futura página exigir separadores estáticos próprios, crie uma camada SVG adicional distinta, baseada em coordenadas confirmadas da página e sem dados, títulos, botões ou objetos duplicados; gere um PNG do resultado nas dimensões do canvas e homologue o alinhamento.

Referência real da página, obtida dos `position` de seus `visual.json` (coordenadas e dimensões em unidades do canvas, arredondadas a duas casas quando necessário):

| Elemento | x | y | largura | altura |
|---|---:|---:|---:|---:|
| Menu recolhido | 0 | 0 | 116 | 1200 |
| Menu expandido | 0 | 0 | 280 | 1200 |
| Filtros 1–4 | 178,60 / 620,86 / 1063,12 / 1505,38 | 163,72 | 366 cada | 104 |
| Mapa anatômico | 178,99 | 304 | 570 | 470 |
| Série temporal | 778,99 | 304 | 1096 | 250 |
| Distribuição por tipo | 778,99 | 568 | 500 | 200 |
| Ranking anatômico | 1292,99 | 568 | 582 | 200 |
| Ranking CNAE | 178,99 | 802 | 1696 | 176 |
| Cartões HTML 1–4 | 178,06 / 607,57 / 1037,07 / 1466,57 | 999,34 | 406,11 / 406,11 / 403,99 / 403,99 | 167,97 |

A faixa expandida sobrepõe transitoriamente a área analítica: preserve a ordem de sobreposição e os bookmarks do menu. Essas coordenadas são uma fotografia da página aprovada, não um grid obrigatório para outras páginas.

## Reutilização controlada

1. Copie o SVG base; preserve `viewBox`, tamanho 1920 × 1200 e proporção do canvas, ou ajuste-os explicitamente ao tamanho da página futura.
2. Mantenha o menu e superfícies existentes como objetos do relatório; não replique no raster suas bordas, textos ou estados.
3. Se alterar o SVG, exporte novamente um PNG de 1920 × 1200 sem escala. A versão atual foi gerada diretamente como RGB uniforme equivalente ao retângulo SVG.
4. Em uma cópia de teste, configure o fundo para preencher o canvas sem transparência, sem duplo fundo ou distorção. Antes de qualquer aplicação ao PBIP principal, confirme manualmente menu recolhido/expandido, bordas e alinhamentos no Desktop.

Não há alteração do PBIP nem aplicação automática deste recurso nesta fase.
