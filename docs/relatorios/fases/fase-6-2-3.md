# Fase 6.2.3 — Complementação metodológica e consolidação Web

**Data** 08/12/2026 · **Estado** direção visual premium aprovada. Consolidação disponível para homologação manual.

O CAT 2026 abre na [rota principal](http://127.0.0.1:8768/), com Visão geral, Observatório, Análises e [Metodologia](http://127.0.0.1:8768/?pagina=metodologia). O servidor FastAPI redireciona o endereço anterior `/premium/` para a raiz, preservando a consulta de página. O layout analítico e os tokens da interface aprovada foram mantidos.

## Metodologia

A página conserva as regras de leitura e as fontes. As novas seções apresentam a reconciliação da Composição B, as nove etapas de engenharia e os dois caminhos de consumo do mesmo snapshot v3. As informações metodológicas são fixas e independentes do contexto dos filtros.

| Etapa da reconciliação | Registros de CAT | Evidência |
|---|---:|---|
| Nove lotes da publicação integral | 830.893 | Os recursos de janeiro a setembro foram reconciliados com a fonte. [Fase 2.3.1](fase-2-3-1.md) |
| Retirada dos lotes de junho e julho | −206.041 | Maio contém as 140.513 linhas de junho e as 65.528 de julho, considerando os 27 campos originais e as multiplicidades. A origem operacional da sobreposição no INSS permanece indeterminada. [Fase 2.3.2](fase-2-3-2.md) |
| Sete lotes da Composição B | 624.852 | A publicação preserva pelo menos a maior multiplicidade por fingerprint num único lote e mantém repetições residuais. As linhas retiradas correspondem à seleção de arquivos inteiros. [Composição analítica](../../governanca/composicao-analitica-cat.md) |
| Ocorrências fora do recorte principal | −9 | São datas de ocorrência em outubro parcial, ainda presentes no snapshot. [Fase 3.1](fase-3-1.md) |
| Ocorrências de janeiro a setembro de 2026 | 624.843 | Base dos indicadores fixos da página. [Reconciliação de qualidade](../../pesquisas/fase-4-3-3-qualidade.md) |

A competência nominal identifica o lote, a data de ocorrência delimita o recorte e a emissão indica quando a CAT foi emitida. A fonte pública carece de identificador validado para deduplicar definitivamente acidentes ou trabalhadores. A página também apresenta os indicadores de cobertura anatômica, UF cadastral, CBO exato e CNAE por prefixo unívoco, com seus denominadores e categorias não correspondentes.

## Consolidação e recuperação

| Removido da aplicação ativa | Preservado |
|---|---|
| Interface experimental em `web/src/main.tsx`, `Anatomy.tsx`, `CnaeRanking.tsx`, `FilterControl.tsx` e `style.css`. | A silhueta `web/src/contornos.json`, os tipos compartilhados e as duas rotas de consulta analítica. |
| Entrada `web/lab/index.html`, composições A/B/C, CSS, visuais e agregados fixos do laboratório. | A geometria cartográfica, movida de `web/lab/limites-uf.json` para `web/src/limites-uf.json` com o mesmo conteúdo. |
| Entrada HTML isolada de `/premium/`, botão Propostas e links de seleção de versões. | Os componentes premium, o Design System, os gráficos, a fonte Inter, os filtros, as interações e a documentação histórica. |

**Checkpoint local** `codex/checkpoint-web-6-2-2` · `0e6ee09e9b64d8dd783cb79e9c8590b77f6d3818`. O checkpoint contém o código aprovado antes da limpeza, os lockfiles, as geometrias e a documentação das fases anteriores. A branch principal e seu índice permaneceram no estado anterior ao checkpoint. Os originais de dados, o pipeline e o Power BI foram preservados.

## Verificação e limites

O build terminou com um aviso de tamanho para o pacote do ECharts (535 kB minificados). Os 11 testes analíticos passaram. No Edge, o teste verificou a navegação e os filtros cruzados, a ausência de consultas pela Metodologia, o redirecionamento de `/premium/` com preservação dos parâmetros e a resposta 404 de `/lab/`. A conferência visual cobriu a página inteira da Metodologia em janelas de 1440 × 900 e 390 × 844.

As medições históricas permanecem associadas às versões em que foram coletadas. Em 08/12/2026, o usuário reportou a aprovação manual da versão definitiva, dos refinamentos e da Metodologia ampliada. A consolidação foi autorizada para encerramento local. O aceite da Fase 6.3 é uma decisão posterior.
