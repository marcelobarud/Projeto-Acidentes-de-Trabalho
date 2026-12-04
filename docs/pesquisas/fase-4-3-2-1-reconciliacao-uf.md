# Referência agregada — UF do empregador para Shape Map

Fonte: snapshot local `snapshot-v3-e1149bf47c195f5c515ab2fb`, `FatoCAT.csv` e `DimUFEmpregador.csv`. Janela `data_acidente >= 2026-01-01` e `< 2026-10-01`. Cada linha da fato conta como um Registro de CAT; sem deduplicação. Associação: `FatoCAT.uf_empregador_key` = `DimUFEmpregador.Chave`. Apenas status “Correspondência oficial” foi atribuído a UF/região; categorias sem localização permanecem em “Sem informação” / “Sem correspondência”.

## Reconciliação

- Total geral: **624.843**.
- UF identificada (27 UFs): **602.404** (96,4%).
- Sem informação geográfica: **22.439** (3,6%).
- Fechamento: **602.404 + 22.439 = 624.843**.
- São Paulo: **210.843**, equivalente a **33,7434% do total geral** (33,7%) ou **35,0003% das UFs identificadas** (35,0%). O denominador precisa estar explícito no cartão/tooltip.

## Unidades federativas

| UF | Registros | % total contexto |
|---|---:|---:|
| AC | 846 | 0,1% |
| AL | 3.525 | 0,6% |
| AM | 7.252 | 1,2% |
| AP | 784 | 0,1% |
| BA | 17.605 | 2,8% |
| CE | 14.017 | 2,2% |
| DF | 10.399 | 1,7% |
| ES | 13.328 | 2,1% |
| GO | 16.524 | 2,6% |
| MA | 4.403 | 0,7% |
| MG | 58.589 | 9,4% |
| MS | 9.440 | 1,5% |
| MT | 12.306 | 2,0% |
| PA | 8.882 | 1,4% |
| PB | 3.862 | 0,6% |
| PE | 12.889 | 2,1% |
| PI | 2.492 | 0,4% |
| PR | 50.921 | 8,1% |
| RJ | 43.011 | 6,9% |
| RN | 3.929 | 0,6% |
| RO | 3.572 | 0,6% |
| RR | 1.046 | 0,2% |
| RS | 46.650 | 7,5% |
| SC | 40.723 | 6,5% |
| SE | 2.628 | 0,4% |
| SP | 210.843 | 33,7% |
| TO | 1.938 | 0,3% |
| **UF identificada** | **602.404** | **96,4%** |
| Sem informação / correspondência | 22.439 | 3,6% |
| **Total** | **624.843** | **100,0%** |

## Regiões

| Região | Registros | % total contexto |
|---|---:|---:|
| Centro-Oeste | 48.669 | 7,8% |
| Nordeste | 65.350 | 10,5% |
| Norte | 24.320 | 3,9% |
| Sudeste | 325.771 | 52,1% |
| Sul | 138.294 | 22,1% |
| **UF identificada** | **602.404** | **96,4%** |

## Validação e limite

Validador local `validar_snapshot_v3(pasta, manifesto.json)` retornou sem erro. Agregação independente em Python em uma passagem sobre FatoCAT e lookup da dimensão. Todas as linhas do recorte encontraram chave na dimensão; os 27 códigos oficiais e cinco regiões fecham. A ausência geográfica não deve ser retirada silenciosamente do denominador geral: participação de UF = registros daquela UF / total de CAT do contexto, incluindo ausência geográfica. A geografia é o endereço cadastral do empregador, não o local do acidente.
