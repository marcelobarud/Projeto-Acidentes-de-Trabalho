# Iconografia experimental da identidade consolidada

O arquivo [icones.svg](icones.svg) reúne seis desenhos vetoriais originais criados para este projeto: visão geral, anatomia, evolução, detalhes, menu e filtros. A geometria própria evita dependência de biblioteca de terceiros; não foi copiada das referências externas. Seu uso no projeto é autorizado como parte deste repositório, sujeito à licença nele adotada.

Cada símbolo ocupa uma célula de 24 × 24 unidades em uma prancheta de 144 × 24. O traço tem 1,7 unidade, pontas e junções arredondadas, sem preenchimento e cor experimental `#202B31`. Para elementos em fundo escuro, alterar o traço para `#FFFFFF`; usar o laranja da identidade apenas como acento. Acessibilidade exige rótulo textual ou nome acessível, contraste e áreas de toque adequadas. Cor e desenho, isoladamente, não demonstram estado ativo ou função.

O arquivo é uma referência editável, não um menu funcional. Os desenhos SVG foram preparados para uso como imagens, sem interação própria. O Power BI Desktop renderizou os visuais da página consolidada após a atualização, mas desregistrou o recurso SVG colorido durante o salvamento; o arquivo-fonte permanece preservado no projeto e não deve ser considerado associado à página até que seu registro e renderização sejam novamente verificados. Os ícones não executam ações por si: estados recolhido/expandido, foco, tooltips, navegação, preservação de filtros e semântica dependem de controles e testes próprios.

No encerramento experimental, os dois ícones que poderiam sugerir expansão ou painel de filtros foram ocultados na página, mas permanecem na prancha. Os demais ícones e rótulos são ilustrações estáticas; os rótulos estão agrupados no topo e seu alinhamento com os símbolos ainda precisa de revisão na Fase 4.2.

### Destinos reais na Fase 4.3

Quando as páginas analíticas estiverem definidas e construídas com conteúdo válido, atualize o componente de navegação para apontar somente a esses destinos existentes. Não crie páginas vazias para manter itens clicáveis. Para cada item, documente o rótulo acessível, a ação, o estado ativo e se os filtros devem ser sincronizados ou permanecer locais. Teste ida, retorno e contexto de filtros no Desktop, inclusive após salvar e reabrir. Antes de reutilizar SVGs, confirme registro, carregamento e renderização; uma imagem SVG não substitui o controle de navegação nem fornece foco, tooltip ou semântica acessível.
