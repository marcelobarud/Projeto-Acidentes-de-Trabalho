# Fase 4.3.2.1 — Base cartográfica das UFs

**Estado em 04/12/2026:** recurso integrado ao Shape Map da página UF; a correspondência estrutural e a apresentação visual foram verificadas/aprovadas, sem afirmar testes funcionais individualizados no Desktop. A condição anterior à integração permanece abaixo como histórico.
**Data de obtenção e geração:** 03/12/2026.
**Finalidade:** disponibilizar geometria oficial de 27 unidades federativas para a proposta de mapa por UF do empregador.

## Fonte, edição e proveniência

A fonte é a malha estadual da **Malha Municipal Digital e Áreas Territoriais — 2025**, do Instituto Brasileiro de Geografia e Estatística (IBGE), recurso `BR_UF_2025.zip`, no pacote de malhas da edição 2025. A camada estadual é publicada em SHP, em coordenadas geográficas SIRGAS 2000, com atributos em UTF-8.

- Página oficial da edição e documentação: [IBGE — Malhas territoriais](https://www.ibge.gov.br/geociencias/organizacao-do-territorio/malhas-territoriais/15774-malhas.html).
- Recurso original: [FTP IBGE — BR_UF_2025.zip](https://geoftp.ibge.gov.br/organizacao_do_territorio/malhas_territoriais/malhas_municipais/municipio_2025/Brasil/BR_UF_2025.zip).
- Informações técnicas e legais: [IBGE — Malha Municipal Digital e Áreas Territoriais 2025 (PDF)](https://biblioteca.ibge.gov.br/visualizacao/livros/liv102268.pdf), página PDF 11 (página impressa 9).
- SHA-256 do ZIP de origem: `CDBBF05F79153802CBFA74D0C29814CD76A9C0B925AEA910C9F04DFFC28E6167` (14.814.182 bytes).
- SHA-256 do PDF técnico consultado: `BC88C44624C8852B4796B72B525F9092CD770415403C1A3486A8D48BCEFC9E89` (707.028 bytes).

A documentação legal do IBGE informa que a MMD e seus produtos derivados são disponibilizados sob licença compatível com **Creative Commons BY 4.0**. A licença permite compartilhar e adaptar, inclusive comercialmente, desde que a atribuição seja dada. Atribuição sugerida para o recurso: “Fonte: IBGE, Malha Municipal Digital e Áreas Territoriais 2025 — limites estaduais; convertido para TopoJSON para uso analítico. Consulta em 03 dez. 2026.” O documento também ressalva que a malha não é uma definição legal dos limites territoriais; o mapa serve à visualização estatística e não deve ser tratado como delimitação jurídica.

## Conversão e chave

Arquivo gerado: [`docs/dados/geometria/BR_UF_IBGE_2025.topojson`](../dados/geometria/BR_UF_IBGE_2025.topojson).

A conversão foi feita localmente com Mapshaper 0.8.17, importando explicitamente o SHP como UTF-8, mantendo as geometrias originais sem simplificação de vértices, convertendo a topologia para TopoJSON e acrescentando `name` com o valor oficial de `NM_UF`. O `id` de cada geometria também usa `name`. Foram mantidos `CD_UF`, `NM_UF`, `SIGLA_UF`, `CD_REGIAO`, `NM_REGIAO` e `SIGLA_RG` como propriedades, além de `name`.

A identidade geográfica para vinculação com os dados é **nome oficial da UF** (`name` / `NM_UF` ↔ `NomeUFOficial`). Em verificação contra a dimensão `DimUFEmpregador`, os 27 nomes, os 27 códigos IBGE e as 27 siglas coincidem sem ausências ou extras. Código e sigla ficam disponíveis como propriedades para auditoria; a chave planejada do visual é o nome oficial, conforme a dimensão usada na página. A propriedade `name` e a chave efetivamente exibida em **View map type key** ainda precisam ser confirmadas manualmente no Power BI Desktop antes de homologar a junção.

O mapa representa **UF do empregador**, conforme a dimensão cadastral do relatório; não representa o local da ocorrência, residência do trabalhador ou local efetivo de trabalho.

## Integridade e fidelidade observada

| Verificação | Resultado |
|---|---:|
| Feições | 27, cobrindo as 27 UFs |
| IDs/nome/código/sigla únicos | 27 em cada campo |
| Anéis | 1.034, todos fechados após decodificação dos arcos |
| Coordenadas percorridas nas referências de anéis | 1.234.201 |
| Geometrias ausentes/vazias ou erros estruturais no TopoJSON | 0 |
| Propriedades obrigatórias vazias (`name`, `NM_UF`, `CD_UF`, `SIGLA_UF`) | 0 |
| Arquivo final | 7.548.472 bytes |
| SHA-256 do TopoJSON | `51BE26E9B1A3845C9E13198DFF60E474D5B4E22EEEE90B5770A58BF4CCD1FF62` |

O SHP de origem declara SIRGAS 2000 geográfico. TopoJSON não transporta de forma interoperável o `.prj` do Shapefile; as coordenadas permanecem em longitude/latitude e o recurso deve ser interpretado no sistema geográfico compatível usado pelo Shape Map. Mapshaper reporta WGS 84 ao reabrir o TopoJSON, por ausência de metadado CRS no formato; não houve reprojeção intencional. O TopoJSON emprega uma transformação de quantização automática com passo de aproximadamente `0,0000087°` em longitude e `0,0000084°` em latitude; portanto, a conversão da codificação introduz arredondamento submétrico da ordem de até cerca de 0,7 m, mesmo sem simplificação geométrica. Não foi executado cálculo completo de diferença de área/Hausdorff contra o SHP. A fidelidade foi preservada pela retenção de todos os vértices e pela resolução de quantização indicada; a medida independente de erro geométrico permanece pendente.

Testes exploratórios de simplificação pelo mesmo Mapshaper demonstraram risco objetivo: com 90% dos vértices simplificáveis retidos, surgiram 27 interseções não reparadas e 3 anéis colapsados; com 99,9%, 28 interseções não reparadas e 1 anel colapsado. O SHP original e a conversão com 100% (zero vértices removidos) não emitiram esses avisos e tiveram zero anéis colapsados. Por isso o artefato entregue mantém a geometria integral, em vez de uma simplificação que introduziria defeitos. A redução de tamanho vem da codificação/topologia do TopoJSON, não de simplificação espacial.

## Estado anterior à integração e validações iniciais

- A checagem confirma estrutura JSON/TopoJSON, contagem, fechamento de anéis, propriedades e chave; não substitui validação visual nem análise geodésica/planimétrica completa.
- A origem estadual deriva da edição municipal 2025; diferenças administrativas posteriores à edição não estão representadas.
- Não foi registrada nem alterada configuração PBIR, não se alterou modelo semântico ou snapshot e não se comprovou a compatibilidade do campo `name` no Shape Map desta instalação.
- No Power BI Desktop, importar o TopoJSON personalizado e confirmar **View map type key** com `name`/nome oficial e o vínculo a `NomeUFOficial`; verificar então renderização dos 27 estados, limites e ausência de feições sem correspondência. Essa homologação visual é pendente.
- A geometria foi colocada em `docs/dados/geometria/` como recurso versionável e estável do projeto. O SHP/ZIP original, cópias temporárias e ferramentas de conversão permanecem fora do repositório.

## Uso posterior no Shape Map — 04/12/2026

As pendências acima descrevem o estado anterior à integração. O recurso `ibge.br.uf.2025.topo.json` foi incorporado ao relatório na consolidação da página UF. O usuário aprovou visualmente o mapa e sua paleta. A verificação independente comparou `NomeUFOficial` da dimensão com `NM_UF` e `name` da geometria, após normalização NFC: 27 de 27 correspondências, 27 códigos IBGE únicos e nenhuma UF ausente ou extra. A malha contém 15 `MultiPolygon` e 12 `Polygon`; as formas multipartes são unidades geográficas legítimas, não duplicações de registros. Isso comprova a chave e a estrutura dos dados, não cada seleção ou tooltip em runtime.

No recorte de janeiro a setembro de 2026, a agregação independente encontrou 624.843 registros de CAT: 602.404 vinculados às 27 UFs e 22.439 sem informação geográfica; nenhuma linha apresentou chave sem correspondência. Os ausentes continuam no denominador geral e não devem ser representados como uma UF ou somados a uma geometria. São Paulo tem 210.843 (33,7434% do total geral). Os valores se referem à UF cadastral do empregador, não ao local do acidente. Consulte a [reconciliação por UF](fase-4-3-2-1-reconciliacao-uf.md) e o [relatório da fase](../relatorios/fases/fase-4-3-2-1.md).
