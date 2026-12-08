# Fase 6.1 — Fundação Web e primeiro recorte funcional

**Data** 07/12/2026 · **Estado** protótipo disponível para avaliação manual.

O briefing aprovou a arquitetura planejada no commit `d1f6ef98603321819f6c367cccb093a5fa540a83`. O recorte em execução reúne os quatro indicadores, as vistas anatômicas, o ranking anatômico e o ranking CNAE. O Power BI homologado, a configuração local preexistente, o pipeline e o snapshot foram preservados. [Execução no Windows](../../../web/README.md)

## Estrutura e dependências

| Camada | Implementação |
|---|---|
| Interface | `web/src/` com React e React DOM 19.3.1 (MIT), TypeScript 6.0.3 (Apache-2.0), Vite 8.4.1 (MIT), CSS nativo, SVG e ECharts 6.1.0 (Apache-2.0). O arquivo `package-lock.json` fixa as dependências. |
| Dados e API | `web/backend/` com DuckDB 2.0.1, FastAPI 0.165.2 e Uvicorn 0.56.0 (MIT para os três). Pydantic 2.14.4 valida os contratos. O arquivo `requirements.txt` fixa as versões diretas e transitivas instaladas. O Uvicorn usa loopback e serve o build e a API na mesma origem local. |
| Verificação | `web/tests/` com unittest para consultas e integridade, Playwright Core 1.65.2 (Apache-2.0) usando Edge instalado e script de medições Windows. `web/.local/`, dependências instaladas e build ficam ignorados no Git. |

O backend verifica a identidade e o SHA-256 do manifesto aprovado, além do tamanho e SHA-256 dos 12 CSVs nele descritos. Cria visões com esquema declarado sobre a fato e as quatro dimensões necessárias. Consulta os arquivos em UTF-8, com separador ponto e vírgula, datas ISO e códigos textuais preservados. As consultas SQL parametrizadas associam as dimensões às chaves da fato e vinculam a data do acidente ao calendário diário de janeiro a setembro de 2026. A API retorna catálogos de filtros, metadados e agregados. Os CSVs permanecem no caminho original.

O SVG contém os caminhos do Deneb ativo, visual `a5874b3daefa691a9a93` (blob Git `638dba1195bc3d6a580fae2f17209efb32af5928`). Foram verificados os comandos dos caminhos, as duas vistas, os 11 grupos desenháveis e as mesmas chaves no recurso versionado `powerbi/silhueta.json`, que remonta ao mockup do commit `cc22507`. O SVG representa segmentos equivalentes por uma única chave e usa as cores da versão consolidada. A origem dos contornos reaproveitados é o repositório do projeto.

## Regras e interações

- O total conta linhas da publicação B. Meses, tipo, CNAE e CBO usam união dentro de cada controle e interseção entre controles. Janeiro a setembro é a janela de ocorrência homologada. Outubro parcial fica fora deste recorte.
- Cartões de total, elegíveis e fora da silhueta respondem à seleção anatômica. A cobertura retira a seleção anatômica e mantém os demais filtros. A silhueta preserva as regiões do contexto sem realimentar o próprio filtro e colore pela contagem elegível em escala de raiz quadrada.
- A participação geral divide os registros do grupo pelo total sem seleção anatômica. A participação entre elegíveis usa a contagem elegível do grupo e a base elegível sem seleção anatômica. Grupos fora da figura entram na lista e no denominador geral. Valores sem base ou indisponíveis aparecem como travessão. Uma partição vazia em um recorte com registros aparece como zero.
- Os rankings usam posição densa e ordenação por chave no empate. O CNAE exibe as dez primeiras categorias e também mantém seleções ativas que tenham contagem abaixo do corte. Clicar numa barra filtra cartões e anatomia. O ranking preserva seu conjunto de origem e destaca a atividade selecionada. O filtro CNAE global continua válido.
- A interface mantém filtros ativos removíveis, limpeza por controle e limpeza geral. Cada resposta agrega o conjunto de componentes no mesmo contexto. Respostas de filtros antigos são canceladas no navegador ou descartadas se chegarem após a mudança. O backend serializa consultas e pode terminar uma consulta cujo cliente já mudou de filtro.

## Verificação funcional

| Cenário de referência | Resultado |
|---|---:|
| Geral, elegíveis e fora da silhueta | 624.843 / 525.062 / 99.781 |
| Mãos | 174.698 |
| Doença / Mãos + Doença | 17.605 / 589 |
| CNAE 8610 / Mãos + CNAE 8610 | 56.402 / 23.464 |
| CBO 322205 | 39.898 |
| Mãos + Pés | 253.736 |
| Janeiro + CNAE 0011 | Sem registros |

Os sete testes Python passaram. Conferiram identidade inválida, publicação ausente, partição e denominadores, seleção de ambas as vistas pela mesma chave, filtros individuais e combinados, zeros iniciais dos códigos, estados vazios e limpeza. A compilação TypeScript/Vite e a verificação de consistência do ambiente Python também passaram. [Referências de equivalência](../../../web/equivalencia-analitica.md)

O teste de navegador passou no Edge. Verificou clique na barra CNAE, seleção anatômica por teclado, filtros combinados, remoção por resumo, carregamento, vazio, recuperação de erro, descarte de resposta obsoleta e largura de 390 px sem rolagem horizontal da página. A inspeção das capturas de 1.366 px e 390 px confirmou a leitura dos quatro indicadores e das duas vistas. A página consultou somente a origem local na sessão observada. A API rejeitou outubro com HTTP 422 e o endereço direto do CSV retornou HTTP 404.

## Medições iniciais

Windows 11 Pro 10.0.26200, Intel Core i3-10105F (8 processadores lógicos), 16 GB instalados (17.044.897.792 bytes reportados), Python 3.13.15 e Edge 158.0.4370.61 em modo headless. Foi usado o build de produção local, viewport de 1.366 × 850, duas threads DuckDB e limite interno de 1 GB. Os três arranques usaram novos processos Python. O navegador já estava aberto para medir a navegação e usou um contexto novo em cada rodada. O cache do sistema operacional não foi limpo. As dez interações alternaram a seleção Mãos e sua limpeza durante a primeira sessão.

| Métrica | Resultado observado |
|---|---|
| Inicialização do backend até escutar, 3 rodadas | Mediana 1.175 ms, intervalo 1.047–1.194 ms. |
| Navegação até o painel ter resultados, 3 rodadas | Mediana 513 ms, intervalo 497–544 ms. Soma por rodada com a inicialização do backend: mediana 1.691 ms, intervalo 1.560–1.719 ms. |
| Inicialização do Edge antes da primeira navegação | 242 ms em uma amostra separada. |
| Primeira consulta de cada processo, 3 rodadas | Mediana 299 ms, intervalo 274–318 ms. |
| Consultas após abertura, 10 ações | Mediana 279 ms, intervalo 269–301 ms. |
| Resposta a filtros até a apresentação, 10 ações | Mediana 299 ms, intervalo 291–321 ms. Medida no navegador entre evento de teclado e dois frames após os resultados atualizados. |
| Backend · working set e pico do processo | 81,8–82,2 MiB após a primeira consulta e 83,6 MiB após os filtros. Maior pico observado de 157,1 MiB. |
| Edge · working set dos processos identificados pelo CDP | 432,8–448,6 MiB após abrir e 457,4 MiB após os filtros. Soma aproximada, sujeita a páginas de memória compartilhadas e à duração dos processos auxiliares. |

Dados da rodada em milissegundos, na ordem de coleta. Backend: 1.175, 1.047, 1.194. Navegação: 544, 513, 497. Primeira consulta: 318, 274, 299. Consultas seguintes: 285, 284, 274, 287, 301, 299, 272, 269, 269, 271. Resposta a filtros: 305, 304, 292, 309, 313, 321, 293, 291, 293, 292. É uma linha de base exploratória para um fluxo com poucos visuais.

Para a avaliação deste recorte no mesmo equipamento, propõe-se até 3 s para inicialização do backend e primeira visão com navegador já aberto, 500 ms por consulta, 700 ms do filtro à apresentação, 256 MiB de pico no backend e 700 MiB no working set amostrado do navegador. São limites preliminares de acompanhamento e dependem do volume de visuais nas próximas fases. A leitura direta cumpriu esses limites na rodada. A materialização em memória fica como alternativa caso uma carga posterior indique gargalo. O Vite sinaliza um bundle JavaScript de aproximadamente 734 kB minificado, com oportunidade de revisão quando houver novas áreas e carregamento sob demanda.

## Avaliação manual e limites do recorte

Para avaliar, combine Mãos com Doença e confira o destaque nas duas vistas, os indicadores e os denominadores. Selecione uma atividade pelo ranking, remova um filtro diretamente no resumo e experimente a consulta em janela estreita. O protótipo prioriza o fluxo de análise. A direção visual definitiva, as demais áreas temáticas, a cartografia e os limites operacionais seguem para avaliação.

O aceite manual antecede o Gitleaks final, o commit local e a exportação documental. A Fase 6.2 depende de autorização específica.
