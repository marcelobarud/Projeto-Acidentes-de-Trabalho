# Fase 6.3 — Homologação da versão Web

**Data** 08/12/2026

**Estado** versão Web definitiva homologada e Fase 6.3 encerrada. Em 08/12/2026, o usuário reportou o aceite manual da versão definitiva. O aceite reportado e os resultados dos testes automatizados constituem evidências distintas.

**Base da consolidação** commit local `20b9c88`. O checkpoint das interfaces experimentais permanece em `codex/checkpoint-web-6-2-2` (`0e6ee09`).

## Inventário definitivo

| Página | Conteúdo |
|---|---|
| Visão geral | Indicadores de volume e cobertura. Anatomia, geografia cadastral, CNAE/CBO, composição por tipo, evolução mensal ou acumulada e perfil demográfico. |
| Observatório | Atlas cadastral de 27 UFs, ranking e evolução temporal. |
| Análises | Silhueta e ranking anatômico, Top 5 e treemap CNAE/CBO, tipos de acidente, sexo e faixa etária. |
| Metodologia | Regras e denominadores, reconciliação da Composição B, nove etapas de engenharia, qualidade e fontes. O conteúdo é fixo. |

React, TypeScript, Vite e ECharts compõem a interface. FastAPI e DuckDB servem na mesma origem local. As páginas analíticas compartilham filtros de período, tipo, CNAE e CBO, além das seleções cruzadas dos módulos. O FastAPI mantém `/api/metadata`, `/api/analysis`, `/api/premium/metadata` e `/api/premium`. A rota principal é `/`, as seções usam `?pagina=` e `/premium/` redireciona para a raiz. [Execução e testes](../../../web/README.md) · [Design System](../../../DESIGN.md)

## Equivalência analítica

Os testes comparam a API Web com a [matriz de equivalência](../../../web/equivalencia-analitica.md) e as reconciliações ligadas à versão consolidada do Power BI. O baseline Power BI é `a2c9f9c`. A comparação usa o mesmo snapshot v3 `e1149bf47c195f5c515ab2fb`, em Registros de CAT, por data de ocorrência de janeiro a setembro de 2026. O Power BI Desktop permaneceu fora da automação e o PBIP ficou fora do escopo de alterações.

| Domínio | Resultado reconciliado |
|---|---|
| Indicadores gerais | 624.843 no recorte, 525.062 elegíveis e 99.781 fora da silhueta. Cobertura de 84,0% na interface. A publicação integral de 624.852 inclui nove ocorrências no outubro parcial. |
| Anatomia | As contagens das 11 regiões elegíveis fecham em 525.062. Mãos tem 174.698 registros, 28,0% de 624.843 e 33,3% de 525.062. Doença + Mãos tem 589, 3,3% de 17.605 e 7,6% de 7.767. Selecionar uma região preserva as duas bases no mesmo contexto externo. |
| UF cadastral | As 27 UFs fecham em 602.404 e a ausência em 22.439. São Paulo tem 210.843 e 33,7% sobre 624.843, incluindo a ausência. O filtro de UF recalcula os demais módulos. |
| CNAE e CBO | As dez primeiras contagens de cada classificação coincidem com as referências. CNAE 8610 tem 56.402 e CBO 322205 tem 39.898. CNAE ausente tem 21.896 e o marcador CBO `000000` tem 6 registros. Rótulos de ausência e falta de correspondência são distintos. Os rankings usam a base do contexto com a seleção no próprio ranking removida. |
| Tipo | Típico 444.422, Trajeto 162.816 e Doença 17.605. Participações de 71,1%, 26,1% e 2,8% no total de 624.843, respectivamente. A rosca preserva o denominador ao selecionar um de seus próprios tipos. |
| Tempo | Os nove meses coincidem individualmente. Janeiro tem 69.676, fevereiro 69.599 e setembro 58.531. A seleção múltipla de janeiro e fevereiro resulta em 139.275. O acumulado usa apenas os meses do recorte. |
| Demografia | Sexo masculino 360.672, feminino 225.226, não informado 37.856 e indeterminado 1.089. As sete faixas etárias, incluindo 37.856 sem informação, fecham em 624.843. Os dois gráficos usam o total do recorte vigente. |
| Seleção e limpeza | Validados seleção individual, união dentro da dimensão (SP + MG = 269.432), combinação entre dimensões (Doença + Mãos), interseção vazia (janeiro + CNAE 0011) e retorno a 624.843 após limpar. |

[Anatomia](../../pesquisas/fase-4-3-1-reconciliacao.md) · [Distribuições e combinações](../../pesquisas/fase-4-3-1-1-reconciliacao.md) · [Geografia](../../pesquisas/fase-4-3-2-1-reconciliacao-uf.md) · [Qualidade](../../pesquisas/fase-4-3-3-qualidade.md) · [Encerramento Power BI](fase-5-3.md)

A homologação cobre as análises expostas. O catálogo DAX também contém regras fora desta versão Web, entre elas emissão, comparação com período anterior e medidas auxiliares do PBIP. A equivalência foi conferida contra evidências documentadas, sem uma nova execução do relatório no Desktop.

## Funcionalidade, responsividade e acessibilidade

- A suíte Python passou com 13 testes. No Edge, as duas suítes verificaram as quatro páginas, navegação com contexto preservado, busca de CNAE e CBO por código e descrição, seleção e limpeza anatômica e geográfica, filtragem cruzada, alternâncias, texto completo de ranking e inspetor geográfico, estado vazio, carregamento, erro e recuperação. Uma resposta obsoleta atrasada foi descartada. A URL `/premium/?pagina=metodologia` devolveu 307 para `/?pagina=metodologia`. A Metodologia abriu diretamente e com filtros ativos sem consulta analítica.
- Foram capturadas as quatro páginas a 390 × 844, 1366 × 768, 1440 × 900, 1920 × 1080 e 2560 × 1440 no Edge. As 20 verificações passaram sem rolagem horizontal da página nem extravasamento dos cartões. A revisão das capturas conferiu a composição e a legibilidade. A coluna única em celular exige rolagem vertical. Em QHD, o painel mantém largura máxima e margens laterais.
- O atalho “Pular para o conteúdo” agora transfere o foco ao conteúdo principal. O teclado também operou a busca, Escape com devolução de foco, as alternâncias, os controles de seleção e a lista textual do treemap. A preferência por movimento reduzido desativa animações CSS e é respeitada na configuração do ECharts.
- O gradiente do cartão “Registros de CAT” apresentava contraste de até 2,80:1 no pior ponto amostrado sob as áreas de texto. Um escurecimento localizado atrás do texto preservou a cor laranja e a composição e elevou o menor valor amostrado a 4,96:1 nas cinco resoluções. Para as cores sólidas de texto grafite, secundário e laranja escuro sobre branco, os contrastes calculados foram 16,87:1, 6,21:1 e 7,24:1. A amostragem do cartão mediu a luminância do fundo renderizado, sem os glifos, nas áreas ocupadas pelo texto. A verificação foi pontual. [Critério de contraste mínimo do W3C](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html)

Uma verificação futura com leitores de tela pode aprofundar a experiência dos gráficos SVG. Em celular, o texto truncado pode ser recuperado pelo nome completo nos controles e pela lista do treemap. Os tooltips nativos de título dependem do navegador em interfaces por toque.

## Segurança, dependências e limpeza

- O FastAPI escutou em `127.0.0.1`; o Vite também configura loopback. Host indevido retornou 400, e a origem externa de teste ficou sem permissão CORS. Mês inválido, chave fora de catálogo, UF ou anatomia desconhecida e campo extra retornaram 422. Os endpoints servem agregados e catálogos. As sondagens por fato CSV, manifesto e diretório de dados retornaram 404.
- Os filtros chegam ao DuckDB por parâmetros vinculados. O caminho do snapshot vem da configuração local, é resolvido no servidor e validado pelo hash do manifesto e pelo tamanho e SHA-256 dos CSVs. Os nomes de tabelas vêm da lista fixa, e o caminho SQL de leitura escapa aspas. O snapshot fica fora da raiz de arquivos públicos. A aplicação é local e a API não exige autenticação de processos da máquina. Interseções locais podem gerar contagens pequenas.
- Os pacotes diretos em produção são DuckDB, FastAPI, Pydantic e Uvicorn no backend e React, React DOM e ECharts no navegador. Os demais pins Python são transitivos ativos. Vite, TypeScript, tipos React e Playwright Core servem ao build e aos testes. `pip check` aprovou a instalação. O `npm audit` retornou zero advisories e a API JSON do PyPI retornou zero advisories para as 15 versões Python fixadas na data da verificação.
- As licenças dos pacotes foram conferidas nos metadados instalados, no lockfile e no PyPI. React e Vite usam MIT, ECharts e Playwright Core Apache-2.0, ZRender BSD-3-Clause e a fonte Inter OFL 1.1 com o texto distribuído no build. As dependências transitivas incluem licenças MIT, BSD-3-Clause, Apache-2.0, 0BSD, ISC, MPL-2.0 e PSF-2.0. A revisão registra as declarações dos pacotes e mantém as versões fixadas.
- A Fase 6.2.3 retirou as interfaces experimentais 6.1 e A/B/C, suas entradas e o botão Propostas. `/lab/` retorna 404. Os testes ainda referenciam essa URL para conferir a remoção. Nenhum recurso adicional precisou ser removido na Fase 6.3. As capturas, auditorias, caches e builds ficam fora do Git, conforme as regras de exclusão. [Arquivos removidos e recuperação](fase-6-2-3.md)

## Desempenho local

Windows 11 Pro, Intel Core i3-10105F, 16 GB de RAM, Node 24.15.0, Python 3.13.15 e Edge 158.0.4370.61 em modo headless, 1366 × 850, com movimento reduzido. `npm.cmd run benchmark` abre três processos novos do backend em portas efêmeras e uma página nova por processo. A inicialização vai da criação do processo até a porta disponível. A primeira visão utilizável vai da navegação até a Visão geral sinalizar que concluiu a consulta. A latência SQL vem de `query_ms` da API. O tempo de filtro vai da tecla Enter na região Mãos até dois quadros após a atualização dos módulos, alternando aplicar e limpar dez vezes no primeiro processo.

| Métrica | Antes | Com treemap sob demanda |
|---|---:|---:|
| Inicialização do backend, mediana (mín.–máx., n=3) | 1.516 ms (1.313–2.425) | 1.064 ms (1.045–1.231) |
| Primeira visão utilizável, mediana (mín.–máx., n=3) | 1.759 ms (1.483–1.834) | 1.025 ms (1.023–1.475) |
| Primeira consulta em cada processo, mediana (mín.–máx., n=3) | 1.108 ms (1.042–1.320) | 708 ms (637–1.027) |
| Consultas aquecidas, mediana / p90 (n=10) | 667,5 / 696 ms | 593 / 603 ms |
| Filtro até atualização, mediana / p90 (n=10) | 708 / 737 ms | 626 / 643 ms |
| Backend após primeira visão, mediana do working set / pico (n=3) | 86,4 / 192,2 MiB | 86,4 / 191,5 MiB |
| Edge após primeira visão, mediana da soma dos working sets (n=3) | 458,9 MiB | 458,4 MiB |
| Após 10 filtros, backend atual / pico e Edge atual (n=1) | 88,7 / 193,3 MiB e 473,3 MiB | 88,9 / 193,2 MiB e 488,9 MiB |

O p90 usa o nono valor da série ordenada de dez amostras. A primeira consulta usa processo e conexão novos, com o cache de arquivos do Windows sujeito ao uso anterior. As rodadas são sequenciais. A abertura do Edge, medida uma vez por rodada e fora do tempo de navegação, variou de 1.080 para 250 ms. As diferenças de latência e memória são observações locais e não isolam o efeito do JavaScript. As somas do Edge podem incluir páginas de memória compartilhada.

O código já usava os imports modulares do ECharts. O agrupamento anterior reunia a biblioteca, suas dependências e o treemap na carga inicial, gerando o aviso de 535,36 kB. A configuração passou a deixar o núcleo necessário aos gráficos iniciais no pacote da aplicação, a separar ZRender e a carregar o módulo do treemap só quando acionado. O navegador verificou que o pacote do treemap não é solicitado antes da primeira abertura. O build final passou sem o aviso.

| JavaScript | Antes, kB minificados / gzip | Depois, kB minificados / gzip |
|---|---:|---:|
| Aplicação | 74,34 / 25,89 | 392,63 / 134,59, incluindo núcleo ECharts |
| ECharts agrupado | 535,36 / 181,97 | — |
| ZRender | Incluído em ECharts | 181,95 / 61,51 |
| React | 218,22 / 68,14 | 218,22 / 68,14 |
| Runtime do build | 0,29 / 0,23 | 0,29 / 0,23 |
| Treemap sob demanda | Incluído em ECharts | 39,75 / 14,16 |
| **Total inicial** | **828,21 / 276,23** | **793,09 / 264,47** |

O JavaScript inicial caiu 35,12 kB minificados. Com o pacote tardio, o total de JavaScript é 832,84 kB. O build final ocupa cerca de 1.213,6 kB, incluindo a fonte de 352,24 kB e o CSS de 23,41 kB. Gzip representa o tamanho calculado no build. Os procedimentos estão em `web/tests/benchmark.mjs`. As amostras brutas permanecem em `web/.local/fase-6-3-benchmark-base.txt` e `web/.local/fase-6-3-benchmark-final.json`. A comparação definitiva com o Power BI requer o protocolo e autorização próprios.

### Amostras em ordem de coleta

| Série (ms) | Antes | Build final |
|---|---|---|
| Inicialização | 2425, 1516, 1313 | 1231, 1045, 1064 |
| Primeira visão utilizável | 1759, 1834, 1483 | 1475, 1025, 1023 |
| Primeira consulta | 1108, 1320, 1042 | 1027, 637, 708 |
| Consulta aquecida | 670, 700, 665, 688, 626, 696, 674, 660, 625, 634 | 602, 593, 573, 603, 562, 596, 561, 593, 561, 631 |
| Filtro até atualização | 721, 738, 710, 722, 656, 737, 706, 692, 656, 667 | 643, 627, 609, 636, 594, 629, 592, 625, 594, 667 |

As séries de filtro alternam seleção e limpeza de Mãos, começando pela seleção. As três primeiras linhas seguem a ordem de criação dos processos. Para reproduzir a linha de base, use o commit `20b9c88` e a mesma publicação v3, em uma cópia de trabalho separada. Para comparar com outro produto, registre o contexto e o critério de disponibilidade de cada visual, o estado do cache, a ordem das ações e o tamanho da amostra. Registre memória do conjunto de processos de cada aplicativo nas mesmas etapas.

## Roteiro de conferência manual

Execute pelo [guia local](../../../web/README.md) e abra o [CAT 2026](http://127.0.0.1:8768/). A porta padrão em nova execução é 8766.

1. Na Visão geral, confira 624.843 CATs. Selecione Mãos e Doença e confira 589. Limpe o recorte e confirme o total inicial.
2. No Observatório, selecione São Paulo no mapa ou no ranking e confira 210.843 e a participação de 33,7% no contexto-base.
3. Em Análises, pesquise por `8610` ou “atendimento hospitalar”, alterne para CBO e abra o treemap. Confira descrições completas e a alternativa textual.
4. Acesse Metodologia com um filtro ativo e volte. Confira que a Composição B permanece fixa e que o filtro reaparece na análise. Em tela estreita, confira navegação, filtros e legibilidade do cartão principal.

O roteiro permanece disponível para reproduzir a conferência. O usuário comunicou o aceite geral da versão.

## Encerramento

O build de produção passou sem o aviso do ECharts. Os 13 testes Python e as duas suítes do Edge passaram novamente no encerramento, com 20 capturas de página inteira. As evidências locais ficam em `web/.local/fase-6-3/`. A validação do snapshot confirmou a identidade da publicação, o hash do manifesto e os tamanhos e hashes SHA-256 dos 12 CSVs.

O encerramento reuniu a documentação e os ajustes já homologados. O Power BI, os scripts do pipeline e o snapshot v3 ficaram fora do commit. A edição local preexistente do modelo semântico manteve o mesmo hash e ficou fora do índice. O Gitleaks verificou o conteúdo preparado. O manifesto e o ZIP da exportação identificam o commit de encerramento e os documentos correspondentes.
