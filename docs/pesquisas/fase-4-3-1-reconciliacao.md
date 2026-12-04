# Fase 4.3.1 — referência independente de Anatomia

**Estado:** referência técnica agregada para implementação e roteiro manual; não representa homologação visual nem execução do Power BI Desktop.

## Método e limites

Foi feita uma agregação independente em Python, linha a linha, a partir do `FatoCAT.csv` do snapshot local v3 configurado. A validação de configuração executada antes da leitura retornou estado válido para `snapshot-v3-e1149bf47c195f5c515ab2fb`, cuja publicação contém 624.852 registros. O script temporário de agregação não alterou dados, snapshot, pipeline, PBIP ou modelo.

O recorte usa `data_acidente` no intervalo fechado de 01/01/2026 a 30/09/2026 (limite exclusivo 01/10/2026). Cada linha da fato conta como um **Registro de CAT**. A ligação à dimensão foi feita por `chave_anatomica`. Regiões elegíveis são agregadas uma única vez por `grupo_anatomico`; representações anterior/posterior e lados não são observações adicionais. Linhas não elegíveis são agregadas por `CategoriaExclusao`. Nenhuma linha foi deduplicada ou atribuída a lateralidade.

O total do snapshot inclui 9 linhas de outubro parcial: `624.852 = 624.843` no recorte homologado de janeiro a setembro `+ 9` fora dele. As validações abaixo usam a janela homologada, e não o total bruto do snapshot.

## Reconciliação dos indicadores

| Contexto | Registros de CAT | Elegíveis à silhueta | Fora da silhueta | Cobertura |
|---|---:|---:|---:|---:|
| Jan–set/2026 | 624.843 | 525.062 | 99.781 | 84,0% |
| Tipo de acidente: Doença · jan–set/2026 | 17.605 | 7.767 | 9.838 | 44,1% |
| CNAE chave 8610 · jan–set/2026 | 56.402 | 48.694 | 7.708 | 86,3% |

Para cada contexto, `Registros de CAT = elegíveis + fora da silhueta`. A cobertura é `elegíveis / registros no contexto sem filtro anatômico`; ela não muda com a seleção de uma região anatômica. Os percentuais abaixo arredondam para uma casa decimal usando half-up.

## Grupos elegíveis e valores de referência

Percentual do total usa os registros de CAT no contexto. Percentual entre elegíveis usa somente o total elegível daquele contexto.

### Jan–set/2026

| Grupo anatômico | Registros | % do total | % entre elegíveis |
|---|---:|---:|---:|
| Mãos | 174.698 | 28,0% | 33,3% |
| Pés | 79.038 | 12,6% | 15,1% |
| Braços | 64.844 | 10,4% | 12,3% |
| Cabeça | 64.639 | 10,3% | 12,3% |
| Pernas | 52.459 | 8,4% | 10,0% |
| Joelhos | 35.700 | 5,7% | 6,8% |
| Ombros | 19.314 | 3,1% | 3,7% |
| Dorso | 15.424 | 2,5% | 2,9% |
| Tronco | 9.272 | 1,5% | 1,8% |
| Quadris | 6.970 | 1,1% | 1,3% |
| Pescoço | 2.704 | 0,4% | 0,5% |
| **Soma** | **525.062** | **84,0%** | **100,0%** |

### Tipo de acidente: Doença · jan–set/2026

| Grupo anatômico | Registros | % do total | % entre elegíveis |
|---|---:|---:|---:|
| Cabeça | 2.192 | 12,5% | 28,2% |
| Dorso | 1.380 | 7,8% | 17,8% |
| Braços | 1.331 | 7,6% | 17,1% |
| Ombros | 1.198 | 6,8% | 15,4% |
| Mãos | 589 | 3,3% | 7,6% |
| Joelhos | 292 | 1,7% | 3,8% |
| Tronco | 234 | 1,3% | 3,0% |
| Pés | 225 | 1,3% | 2,9% |
| Pernas | 137 | 0,8% | 1,8% |
| Quadris | 121 | 0,7% | 1,6% |
| Pescoço | 68 | 0,4% | 0,9% |
| **Soma** | **7.767** | **44,1%** | **100,0%** |

### CNAE chave 8610 · jan–set/2026

| Grupo anatômico | Registros | % do total | % entre elegíveis |
|---|---:|---:|---:|
| Mãos | 23.464 | 41,6% | 48,2% |
| Cabeça | 6.371 | 11,3% | 13,1% |
| Pés | 4.684 | 8,3% | 9,6% |
| Braços | 4.337 | 7,7% | 8,9% |
| Joelhos | 3.211 | 5,7% | 6,6% |
| Pernas | 3.073 | 5,4% | 6,3% |
| Ombros | 1.070 | 1,9% | 2,2% |
| Dorso | 1.050 | 1,9% | 2,2% |
| Quadris | 645 | 1,1% | 1,3% |
| Tronco | 531 | 0,9% | 1,1% |
| Pescoço | 258 | 0,5% | 0,5% |
| **Soma** | **48.694** | **86,3%** | **100,0%** |

O identificador CNAE é apresentado como chave/código do filtro, sem atribuir uma descrição à agregação. A referência não infere uma atividade ou risco a partir do código.

## Exclusões anatômicas

Contagem por `CategoriaExclusao`, sem desdobrar para categorias originais menores. As cinco categorias listadas são agregadas; não são grupos anatômicos elegíveis.

| Categoria de exclusão | Jan–set/2026 | Doença · jan–set/2026 | CNAE chave 8610 · jan–set/2026 |
|---|---:|---:|---:|
| Região ampla | 42.607 | 1.530 | 3.395 |
| Partes múltiplas | 38.251 | 329 | 2.879 |
| Status desconhecido | 10.816 | 6.441 | 758 |
| Lesão sem localização | 5.938 | 810 | 413 |
| Sistemas e aparelhos | 2.169 | 728 | 263 |
| **Soma fora da silhueta** | **99.781** | **9.838** | **7.708** |

## Valores propostos para conferência manual

Estes valores servem como referência para o teste no Desktop; nenhum teste interativo é declarado como executado pelo Codex.

1. Limpar filtros e manter janeiro–setembro de 2026: total **624.843**, elegíveis **525.062**, fora da silhueta **99.781**, cobertura **84,0%**; primeiro grupo do ranking **Mãos: 174.698**.
2. Aplicar `Doença`: total **17.605**, elegíveis **7.767**, fora **9.838**, cobertura **44,1%**; grupo **Mãos: 589**, grupo de maior contagem **Cabeça: 2.192**.
3. Limpar o tipo e aplicar CNAE chave **8610**: total **56.402**, elegíveis **48.694**, fora **7.708**, cobertura **86,3%**; grupo **Mãos: 23.464**.
4. Conferir a tabela de exclusões: suas linhas devem somar o indicador fora da silhueta no mesmo contexto, conforme a tabela acima.
5. Conferir frente/costas e lados: segmentos com a mesma identidade de `grupo_anatomico` devem mostrar a mesma contagem. Não somar esses valores entre as representações.
6. Selecionar um grupo e depois limpar a seleção: a contagem do grupo e os visuais sujeitos à interação devem responder; denominadores sem filtro anatômico permanecem relativos ao contexto externo vigente. Repetir com um filtro externo mantido para verificar que a seleção anatômica não o limpa.

## Validação executada e limites

- `python scripts/configurar_powerbi.py --verificar`: **aprovado**; snapshot v3 local válido e manifesto coerente, 624.852 registros na publicação.
- Agregação independente em Python sobre fato e dimensão: **aprovada**; os denominadores e as somas de grupos e exclusões fecham nos três contextos acima; `Mãos + Doença = 589`.
- Chave de região: `grupo_anatomico`; vistas e lados não são somados. A validação não atribui lateralidade e não altera definição de indicadores.
- Não foram executados pelo Codex testes de interação, renderização, tooltips, navegação, persistência após reabertura nem atualização no Power BI Desktop. Eles dependem de avaliação manual do usuário e de confirmação do modelo e página ativos.
- A fonte é o snapshot local v3 já configurado. Os agregados não validam por si só a semântica do filtro CNAE no visual, as interações configuradas, nem a apresentação dos grupos de exclusão; esses pontos devem ser conferidos no relatório.
