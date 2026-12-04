# Fase 4.3.1.1 — reconciliação independente de indicadores

**Estado:** agregações locais e validação da configuração do snapshot aprovadas. Esta evidência não substitui testes no Power BI Desktop.

## Fonte e método

A leitura foi feita diretamente nos CSVs da publicação dimensional local `snapshot-v3-e1149bf47c195f5c515ab2fb`, usando `FatoCAT.csv` e as dimensões locais correspondentes. O manifesto declara 624.852 linhas, identidade de publicação `e1149bf47c195f5c515ab2fbe88dd4dfa7b2e9de4cf505e95b53b2d40f63dfb6`, zero chaves órfãs e zero chaves duplicadas. SHA-256 do manifesto local: `9b610de5b6d5e1e400e1abf32ff14e7541a4a90a93aa0caf0c97205efb6aac3e`. A configuração local (`caminho-powerbi.local.json`) aponta para esse mesmo nome de snapshot. Nenhum CSV, snapshot, pipeline, PBIP ou modelo foi alterado.

Cada linha de `FatoCAT` foi contada como um Registro de CAT, sem deduplicação. O recorte analítico usa `data_acidente >= 2026-01-01` e `< 2026-10-01`, isto é, janeiro a setembro de 2026. As chaves da fato foram associadas às dimensões por seus campos `Chave`. A silhueta foi agregada uma única vez pelo grupo anatômico e a exclusão pelas categorias de `CategoriaExclusao`; vistas e lados não criam linhas adicionais. A geografia refere-se à sede cadastral do empregador.

A implementação independente foi uma agregação pontual em Python sobre os CSVs; não utilizou o gerador de publicação ou medidas DAX para produzir os valores. A primeira tentativa de `python scripts/configurar_powerbi.py --verificar` encontrou um lock concorrente e terminou sem alterar o estado. Após o lock ser liberado, a nova execução foi aprovada e confirmou o snapshot v3 e 624.852 registros.

## Totais e partição anatômica

| Contexto | Registros CAT | Elegíveis | Fora da silhueta | Cobertura |
|---|---:|---:|---:|---:|
| Ocorrência jan–set/2026 | 624.843 | 525.062 | 99.781 | 84,0% |
| Tipo Doença · jan–set/2026 | 17.605 | 7.767 | 9.838 | 44,1% |
| CNAE chave 8610 · jan–set/2026 | 56.402 | 48.694 | 7.708 | 86,3% |

Em cada contexto, `Registros CAT = elegíveis + fora`. Os nove registros restantes no snapshot estão em outubro parcial, fora da janela homologada.

### Grupos anatômicos elegíveis

| Grupo | Jan–set | Doença · jan–set |
|---|---:|---:|
| Mãos | 174.698 | 589 |
| Pés | 79.038 | 225 |
| Braços | 64.844 | 1.331 |
| Cabeça | 64.639 | 2.192 |
| Pernas | 52.459 | 137 |
| Joelhos | 35.700 | 292 |
| Ombros | 19.314 | 1.198 |
| Dorso | 15.424 | 1.380 |
| Tronco | 9.272 | 234 |
| Quadris | 6.970 | 121 |
| Pescoço | 2.704 | 68 |
| **Total elegível** | **525.062** | **7.767** |

A seleção `Mãos + Doença` retorna 589 registros; vistas e segmentos equivalentes não são somados como observações. A contagem das exclusões em jan–set foi: região ampla 42.607; partes múltiplas 38.251; status desconhecido 10.816; lesão sem localização 5.938; sistemas e aparelhos 2.169. Soma: 99.781.

## Valores de referência cruzados

| Campo / seleção | Registros CAT jan–set/2026 |
|---|---:|
| Tipo de acidente = Doença | 17.605 |
| CBO = 322205 | 39.898 |
| CNAE chave = 8610 | 56.402 |
| UF cadastral do empregador = SP | 210.843 |
| Anatomia = Mãos | 174.698 |
| Anatomia = Mãos e tipo = Doença | 589 |

As contagens de CNAE e CBO associam código de dimensão à chave presente na fato; não inferem atividade ou ocupação efetivamente exercida no local do acidente. UF é endereço cadastral do empregador, não localização da ocorrência.

## Distribuições adicionais para conferência

As seguintes agregações servem como referências para os componentes exploratórios e incluem apenas categorias com pelo menos 20 registros. Categorias ausentes ou desconhecidas permanecem no universo e não foram eliminadas.

- **Tipo:** Típico 444.422; Trajeto 162.816; Doença 17.605. Total 624.843.
- **Sexo:** Masculino 360.672; Feminino 225.226; Não Informado 37.856; Indeterminado 1.089.
- **Faixa etária na ocorrência:** 18–29: 198.548; 30–39: 154.327; 40–49: 132.686; 50–59: 75.897; Sem informação: 37.856; 60+: 22.212; 0–17: 3.317. Total 624.843.
- **Região cadastral do empregador:** Sudeste 325.771; Sul 138.294; Nordeste 65.350; Centro-Oeste 48.669; Norte 24.320; ausente 22.439. Total 624.843.
- **UFs com maiores contagens:** SP 210.843; MG 58.589; PR 50.921; RS 46.650; RJ 43.011; SC 40.723; Bahia 17.605; Goiás 16.524; Ceará 14.017; Espírito Santo 13.328. As categorias ausentes somam 22.439 e permanecem separadas.
- **CBO, principais códigos:** 322205 (39.898), 784205 (38.955), 514320 (28.359), 782510 (14.828), 717020 (13.642), 513505 (10.385), 411010 (9.919), 521110 (9.141), 223505 (9.117), 411005 (8.520). O código não atesta a tarefa realizada no evento.
- **CNAE, principais códigos:** 8610 (56.402), 4711 (25.419), ausente (21.896), 4930 (17.814), 8411 (17.639), 1012 (13.037), 5611 (12.935), 8660 (10.041), 4120 (9.335), 8211 (8.636). A dimensão usa a correspondência aprovada e não representa CNAE de estabelecimento/evento ou risco.
- **Natureza da lesão, categorias mais frequentes:** lesão imediata 103.527; corte/laceração 99.062; fratura 96.717; contusão/esmagamento 73.090; escoriação/abrasão 58.438; distensão/torção 48.935; outras lesões 40.293; luxação 28.423; lesão imediata NIC 16.477; queimadura/escaldadura 14.722.
- **Agente causador, categorias mais frequentes:** motocicleta/motoneta 53.563; rua/estrada 38.953; veículo rodoviário motorizado 34.484; chão/superfície 33.534; agente do acidente não especificado 31.622; metal/ligas 29.319; veículo NIC 28.877; escada permanente 20.439; faca/facão/ferramenta 18.052; máquina NIC 16.452.

Descrições de agente e natureza são rótulos originais categóricos, apresentados de forma resumida nesta tabela; não são evidência de causalidade. O agrupamento deve preservar categorias ausentes, desconhecidas e códigos sem correspondência.

## Série mensal observada

| Mês | Registros de CAT |
|---|---:|
| Jan | 69.676 |
| Fev | 69.599 |
| Mar | 74.163 |
| Abr | 73.624 |
| Mai | 75.130 |
| Jun | 73.193 |
| Jul | 63.916 |
| Ago | 67.011 |
| Set | 58.531 |
| **Total** | **624.843** |

A série reconcilia com o total, mas os arquivos de competência têm sobreposição documentada na Composição B. Não interpretar variação mensal como incidência ou tendência real sem considerar cobertura e sobreposição.

## Resultado e limites

As contagens de referência fornecidas para o projeto foram reproduzidas sem divergências. As 11 regiões elegíveis e cinco categorias de exclusão fecham com seus denominadores; códigos CBO, CNAE, UF e grupos complementares também conciliam com o total de jan–set. Não foram alterados regras de negócio, dados, pipeline ou modelo.

A configuração do snapshot v3 foi confirmada por `python scripts/configurar_powerbi.py --verificar`. A validação estática e as agregações não confirmam configuração do Power BI Desktop, renderização, filtragem cruzada, sincronização de filtros, bookmarks, performance ou experiência de uso; esses pontos dependem dos respectivos testes técnicos e da homologação manual.
