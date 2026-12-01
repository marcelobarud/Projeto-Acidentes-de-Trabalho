# Fase 4.1 — propostas de identidade visual

**Estado em 1º de dezembro de 2026:** três propostas experimentais estão disponíveis para avaliação humana. A identidade definitiva, o menu funcional e a anatomia interativa não foram aprovados ou implementados. A homologação visual e de interação é parcial pelas limitações abaixo.

## Entregas e decisões

O projeto principal `powerbi/CAT 2026.pbip` mantém Início e acrescenta três páginas de 1920 × 1200 px, com ajuste à largura e um único modelo semântico. A composição B, a granularidade, a publicação dimensional, os relacionamentos e as medidas foram preservados. A página original e o mockup foram mantidos. As três propostas são comparáveis, com indicadores reais e os mesmos filtros de página.

| Página | Direção | Cores principais | Composição |
|---|---|---|---|
| Proposta A · Editorial contemporânea | Clara e discreta | `#F2F4F4`, `#20282E`, `#087E80`, `#FFFFFF` | Navegação compacta, segmentações antes dos cartões e tabelas em grade. |
| Proposta B · Segurança industrial | Modular, contraste e laranja | `#F3F1EC`, `#202B31`, `#F26A21`, `#FFFFFF` | Painel lateral expandido conceitual e cartões no topo. |
| Proposta C · Observatório analítico | Escura, azul e maior ênfase analítica | `#071A2B`, `#102B42`, `#44B4D2`, `#EAF2F7` | Série temporal em destaque, cartões abaixo e tabelas claras. |

Os componentes são nativos do Power BI; não há dependências pagas. O estudo de tecnologias, tokens experimentais, composição, vantagens, limitações e [capturas das três propostas](../../design/propostas-identidade-visual.md) integra o comparativo. A referência externa do manequim foi preservada localmente, sem incorporação ou redistribuição; o elemento anatômico atual é apenas um desenho conceitual em glifos. Os dois estados do menu são ilustrações estáticas distribuídas nas propostas. Não há navegação, expansão, tooltips ou seleção anatômica funcionais.

## Evidências técnicas

- O configurador verificou o snapshot `snapshot-cc577a9d48b9fb090f0d2e7b`, com 624.852 registros. O caminho absoluto é local e não integra o commit.
- As páginas carregaram no Desktop. Para ocorrências jan–set/2026, os cartões exibiram 624.843 registros, 84,0% de cobertura e 99.781 registros não elegíveis. A diferença para o total do snapshot decorre do recorte de ocorrência; a atualização após reabertura também reconciliou 525.070 elegíveis e 99.782 não elegíveis no total do modelo.
- O projeto foi salvo, fechado e reaberto; uma atualização completa do modelo via TMSL foi bem-sucedida em aproximadamente 35 segundos. Posteriormente houve ajustes apenas textuais nos visuais, que foram carregados no Desktop; a atualização pela interface após esses últimos ajustes não foi repetida.
- No teste interativo do tipo de acidente, a seleção Doença exibiu 17.605 registros e a limpeza retornou 624.843. Mês, CNAE e CBO tiveram vínculos examinados estruturalmente, sem teste interativo completo.
- A configuração de sumarização de Ano e MesNumero foi verificada como `none`. O Desktop gerou tabelas automáticas de data locais; a desativação foi avaliada e não executada nesta fase para evitar mudança não homologada. Os arquivos reserializados e o parâmetro pessoal permanecem locais, fora do commit.

## Revisão independente e limitações

O reviewer verificou a estrutura das páginas, a exportação e os contrastes de pares explicitamente definidos; não encontrou sobreposição geométrica nem pares abaixo de 4,5:1 no escopo dessa checagem. Textos e ícones internos dos visuais nativos, foco, leitores de tela, seleção, tooltips e acessibilidade integral não foram certificados. A revisão apontou e a documentação corrigiu a discrepância entre ajuste à largura e à página e o tamanho mínimo dos textos.

As capturas são de 1366 × 720 px, com o relatório a 39%: filtros e tabelas ficam pequenos. Outras escalas, rolagem e elementos eventualmente cortados precisam de avaliação adicional. O menu B menciona 232 px enquanto a caixa visível mede 220 px; isso deve ser reconciliado no protótipo funcional. O resultado não demonstra conforto visual em monitores convencionais nem uma homologação integral de interação. A revisão estética e a escolha ou combinação de elementos pertencem ao usuário.

## Testes e próximos passos

A suíte automatizada executou 93 testes, com um ignorado; o teste do configurador foi bem-sucedido. A conclusão exige também revisão do índice, Gitleaks e exportação documental do commit, conforme a política do projeto. Para a futura fase autorizada, recomenda-se testar os demais filtros, a leitura em diferentes escalas, acessibilidade, menu com estados funcionais e representação anatômica bidimensional com volume aparente. Nenhuma fase seguinte é iniciada automaticamente.
