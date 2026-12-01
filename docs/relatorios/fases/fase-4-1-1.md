# Fase 4.1.1 — refinamento das propostas visuais

**Estado: proposta consolidada para avaliação humana.** A aprovação estética e a tecnologia anatômica definitiva permanecem pendentes.

## Mudança de direcionamento

Em 1º de dezembro de 2026, o usuário escolheu combinar as cores e o estilo da proposta B refinada com a distribuição de visuais da C. As versões anteriores permanecem como histórico; suas interações não testadas não foram homologadas. A página consolidada e o fundo comum permanecem sujeitos à avaliação humana. O conceito de [fundo editável](../../design/consolidacao/background.md) e a [iconografia própria](../../design/consolidacao/iconografia.md) são separados de dados e controles.

## Motivação e referências

O usuário avaliou as páginas anteriores como excessivamente convencionais: quatro segmentadores tradicionais, cartões pouco integrados, navegação simplificada e quatro tabelas. A organização modular e as dimensões ampliadas foram aproveitadas. O [comparativo](../../design/propostas-identidade-visual.md) registra os princípios das três referências de interfaces e o exame das alternativas técnicas. As imagens de terceiros permanecem locais e não são redistribuídas.

## Evidências parciais

O snapshot local `snapshot-cc577a9d48b9fb090f0d2e7b` foi verificado com 624.852 registros. A suíte automatizada executou 93 testes, dos quais um foi ignorado. As páginas anteriores foram preservadas e as novas utilizam o mesmo modelo semântico.

Uma primeira versão da proposta A foi aberta no Desktop e o visual Deneb carregou; a figura posterior ficou cortada. A revisão independente apontou ainda sobreposições, repetição de gráficos, composições insuficientemente distintas e ausência de legenda para a intensidade de cores. Esses problemas motivaram uma segunda rodada de ajustes. A homologação visual e a medição de desempenho da versão ajustada permanecem pendentes.

Em 1º de dezembro, o usuário reportou que o Desktop recusou seis visuais por `sortDefinition` na posição incorreta. A ordenação foi movida para `visual.query`, com a referência de medida no formato dos visuais previamente válidos. A revisão também identificou e confirmou a correção de campos do modelo antigo nas três especificações Deneb. O PBIP principal abriu novamente no Desktop, e as três páginas foram exibidas com os cartões e gráficos ordenados. Essa observação não substitui a homologação visual, os testes de interação, a atualização do modelo e as capturas finais da fase.

## Situação da consolidação

A página `LAB · Identidade consolidada` abriu no Desktop com a composição inspirada em C e tons da B. O contexto inicial exibiu 624.843 registros, 84,0% de cobertura e 99.781 fora da silhueta. Foram observadas seleções e limpeza nos quatro filtros: período, tipo, atividade econômica e ocupação; após limpar, o total retornou a 624.843. Esses testes demonstram os contextos exercitados, não a homologação de todas as combinações possíveis.

A iconografia própria foi separada em seis SVGs e registrada como recursos da página; sua renderização foi observada no Desktop. O usuário transferiu expansão, recolhimento, navegação, tooltips, estados de seleção, bookmarks e preservação de contexto dos filtros à Fase 4.2. Os ícones de expansão e filtro foram ocultados no relatório para não sugerir ações indisponíveis. Os nomes estão agrupados no topo do rail e distantes dos símbolos, limitação visual para revisão futura. O conceito do fundo é experimental e não foi replicado.

## Evidências e revisão

- [Página completa](../../design/capturas/consolidada.png), com painéis recolhidos a 40%; [menu ampliado](../../design/capturas/consolidada-menu.png), a 60%; [filtros e cartões](../../design/capturas/consolidada-filtros.png), a 50%.
- [Fundo isolado](../../design/consolidacao/fundo-comum.png) e [prancha editável de seis ícones](../../design/consolidacao/icones.svg).
- A revisão independente não identificou dados pessoais, credenciais ou imagens externas nas evidências; apontou rótulos pequenos na vista integral e desalinhamento dos nomes no menu. A imagem dos controles não demonstra seleção: os testes funcionais foram observados separadamente. A aba extra `Page 1` na captura ampliada foi criada acidentalmente durante o enquadramento e descartada sem salvar; não faz parte do projeto.
- A suíte de regressão do exportador e o Gitleaks são executados no fechamento. A identidade consolidada e o fundo aguardam avaliação estética; a Fase 4.2 não foi iniciada.
