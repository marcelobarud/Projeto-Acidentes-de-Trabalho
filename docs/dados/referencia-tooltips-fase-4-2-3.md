# Referência independente das tooltips anatômicas

Identidade do snapshot validado: `snapshot-v3-e1149bf47c195f5c515ab2fb`. Método: contagem linha a linha da tabela `FatoCAT`, vinculada pela chave à `DimAnatomia`, com `data_acidente` no intervalo `[2026-01-01, 2026-10-01)`. Cada `grupo_anatomico` é contado uma vez por CAT; vistas anterior/posterior e lados são representações do mesmo grupo e não alteram as contagens.

Em cada tabela, `Registros CAT` é a contagem elegível do grupo; `% do total` usa todos os registros no contexto; `% entre elegíveis` usa a soma dos grupos visualizáveis no mesmo contexto. Percentuais exibidos com uma casa decimal, como na tooltip, usando arredondamento decimal half-up.

## Jan–set/2026

Denominadores: 624.843 registros; 525.062 elegíveis; 99.781 fora da silhueta.

| Grupo anatômico | Registros CAT | % do total | % entre elegíveis |
|---|---:|---:|---:|
| Cabeça | 64.639 | 10,3% | 12,3% |
| Pescoço | 2.704 | 0,4% | 0,5% |
| Ombros | 19.314 | 3,1% | 3,7% |
| Braços | 64.844 | 10,4% | 12,3% |
| Mãos | 174.698 | 28,0% | 33,3% |
| Tronco | 9.272 | 1,5% | 1,8% |
| Dorso | 15.424 | 2,5% | 2,9% |
| Quadris | 6.970 | 1,1% | 1,3% |
| Pernas | 52.459 | 8,4% | 10,0% |
| Joelhos | 35.700 | 5,7% | 6,8% |
| Pés | 79.038 | 12,6% | 15,1% |

## Doença · jan–set/2026

Denominadores: 17.605 registros; 7.767 elegíveis; 9.838 fora da silhueta.

| Grupo anatômico | Registros CAT | % do total | % entre elegíveis |
|---|---:|---:|---:|
| Cabeça | 2.192 | 12,5% | 28,2% |
| Pescoço | 68 | 0,4% | 0,9% |
| Ombros | 1.198 | 6,8% | 15,4% |
| Braços | 1.331 | 7,6% | 17,1% |
| Mãos | 589 | 3,3% | 7,6% |
| Tronco | 234 | 1,3% | 3,0% |
| Dorso | 1.380 | 7,8% | 17,8% |
| Quadris | 121 | 0,7% | 1,6% |
| Pernas | 137 | 0,8% | 1,8% |
| Joelhos | 292 | 1,7% | 3,8% |
| Pés | 225 | 1,3% | 2,9% |

## CNAE 8610 · jan–set/2026

Denominadores: 56.402 registros; 48.694 elegíveis; 7.708 fora da silhueta.

| Grupo anatômico | Registros CAT | % do total | % entre elegíveis |
|---|---:|---:|---:|
| Cabeça | 6.371 | 11,3% | 13,1% |
| Pescoço | 258 | 0,5% | 0,5% |
| Ombros | 1.070 | 1,9% | 2,2% |
| Braços | 4.337 | 7,7% | 8,9% |
| Mãos | 23.464 | 41,6% | 48,2% |
| Tronco | 531 | 0,9% | 1,1% |
| Dorso | 1.050 | 1,9% | 2,2% |
| Quadris | 645 | 1,1% | 1,3% |
| Pernas | 3.073 | 5,4% | 6,3% |
| Joelhos | 3.211 | 5,7% | 6,6% |
| Pés | 4.684 | 8,3% | 9,6% |

## Reconciliação das identidades visuais

`Maos` + `Doença` no período jan–set/2026 = **589 registros**. A chave analítica é `grupo_anatomico`; a mesma região na vista anterior, posterior ou nos dois lados mantém esse mesmo valor e não deve ser somada novamente.

A dimensão CNAE contém apenas código e rótulo, sem descrição oficial; por isso o contexto adicional foi identificado pelo código 8610, sem atribuir descrição inferida.
