# Fase 8 — Preparação local do portfólio

**Data** 10/12/2026

**Estado** vitrine e capturas candidatas para revisão local.

## Decisão editorial

A comparação final destaca escolhas de **design, navegação, filtros e interação** nas duas versões homologadas do CAT 2026. O recorte comum é de **624.843 registros de CAT por data de ocorrência, de janeiro a setembro de 2026**. A comparação descreve as implementações do projeto, com indicação das diferenças de granularidade e de contexto.

A coleta formal de desempenho da Fase 7.2 ficou fora desta etapa. Os registros de piloto e a instrumentação permanecem preservados no acervo de trabalho. Os vídeos, logs e demais evidências operacionais daquele piloto ficam fora da vitrine. As observações do piloto sustentam a confirmação funcional dos valores, sem comparações quantitativas de velocidade.

## Baselines e seleção visual

| Versão | Referência homologada | Material da vitrine |
| --- | --- | --- |
| Power BI Desktop | `a2c9f9c3ae12e1b82ee1e5437060a88a7e3f66e7` | [Visão geral](../../portfolio/capturas/power-bi-visao-geral.png). Recorte de uma captura existente do canvas homologado com filtros na base, delimitado para excluir a janela de autoria e os controles externos ao relatório. |
| Aplicação Web | `3e2c34c1349e1ca6631ff11bf1e1b10ea0cdf881` | [Visão geral](../../portfolio/capturas/web-visao-geral.png). Captura de página inteira em largura de 1440 px, reaproveitada da homologação, com o painel em seu recorte inicial. |

As duas imagens foram revisadas como material de divulgação. Elas mostram apenas as interfaces do projeto e agregados do recorte base. Os PNGs foram regravados a partir dos pixels das capturas, sem metadados de origem. A captura Web preserva a atribuição do mapa à Malha IBGE 2025. [Proveniência cartográfica](../../pesquisas/fase-4-3-2-1-cartografia.md)

## Leitura das duas experiências

- O Power BI dá destaque à silhueta e à evolução mensal e concentra a geografia em uma página dedicada. A Web reúne mais módulos na Visão geral, amplia a exploração geográfica no Observatório e apresenta navegação por cabeçalho e seção.
- Os dois produtos têm filtros por período, tipo, CNAE e CBO. Os controles e a indicação dos filtros ativos seguem o desenho de cada interface. Na Web, os filtros analíticos persistem ao mudar de página durante a sessão.
- Em Doença + Mãos, o cartão total chega a 589 nos dois produtos. No Power BI, alguns destinos preservam valores de contexto e realçam o subgrupo selecionado. A seleção e os denominadores devem ser lidos por visual. Nos rankings CNAE, a versão Power BI agrega por grupo e a Web por classe.
- A execução das duas versões é local. O README registra os caminhos de configuração e a ausência de publicação online da Web.

[Vitrine do projeto](../../../README.md) · [Inventário Power BI](fase-5-3.md) · [Homologação Web](fase-6-3.md) · [Matriz de referência](../../../web/equivalencia-analitica.md)
