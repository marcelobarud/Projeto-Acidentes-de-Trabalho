# Auditoria e retenção local da CAT

## Escopo e comandos

O inventário cobre a raiz do projeto, as quatro áreas locais `data/{brutos,tratados,temporarios,qualidade}/cat/` e o manifesto incremental diretamente relacionado em `$TEMP/cat-fase-231-medicoes/`. A medição reporta bytes lógicos (`st_size`). A alocação de clusters físicos por arquivo no NTFS não foi medida.

Na raiz do repositório:

```powershell
python scripts/cat/armazenamento.py
python -m unittest tests.test_cat_armazenamento -v
```

O programa só emite JSON no terminal. Não possui opção de apagar nem de gravar relatório. `--projeto` pode apontar para outro checkout, mas nesse modo não consulta o manifesto temporário da máquina. Os diretórios e manifestos CAT devem existir para a auditoria prosseguir.

## Proteções implementadas

- Mantém o lock já existente `data/qualidade/cat/pipeline.lock`; se o lock estiver ocupado, ilegível, não for arquivo físico regular ou estiver ausente, aborta. Não cria lock.
- Compara dois snapshots de caminhos, tipos, tamanhos, horários e identidade de arquivo. Se houver mudança em `data/`, descarta o resultado e solicita nova execução.
- Recusa links simbólicos, junctions e reparse points na árvore do projeto ou nas áreas CAT; não segue links. Exige que a publicação ativa e referências estejam dentro de `data/tratados/cat/`.
- Confere que o manifesto ativo enumera exatamente os CSVs da publicação e valida seus hashes. Arquivos brutos, publicação ativa, manifestos e arquivos rastreados nunca são candidatos.
- Aceita cópias anteriores como candidatas apenas se todos os CSVs repetirem nomes e hashes da publicação ativa, houver relatório da pasta e uma publicação anterior estiver validada para recuperação. Diretórios com arquivos extras ou rastreados ficam protegidos.
- Para cache, considera pares CSV/JSON regulares diretamente em `data/temporarios/cat/`, com nome de SHA-256, mais de 24 horas, CSV idêntico a uma partição ativa e checksum interno conferido. Temporários elegíveis usam a convenção `tmp` seguida de oito caracteres e sufixo `.tmp`, devem ter idade mínima e ficar fora do Git. Nenhum arquivo é removido.
- Verifica a publicação anterior preservada por meio de `$TEMP/cat-fase-231-medicoes/incremental-manifesto.json`, quando o script é executado neste checkout. Usa a validação existente do pipeline, compara a identidade e o horário do manifesto externo antes/depois, e nunca lista dados fora do repositório. Essa pasta é específica da execução local e não é incluída em documentação exportável além do caminho genérico `$TEMP`.

## Evidências da execução local

Uma execução detectou mudança concorrente durante o snapshot e foi descartada pelo programa. A repetição estável concluiu a auditoria e reconciliou os totais da Fase 2.3.1. Os valores abaixo são bytes de arquivos, não estimativas arredondadas de blocos físicos.

| Área | Arquivos | Bytes lógicos | Observação |
|---|---:|---:|---|
| Brutos CAT | 28 | 175.974.427 | 9 competências; ZIPs, referências locais e controle da ingestão; 0 rastreados no Git |
| Publicação ativa | 9 | 573.018.443 | ID `61cef62d3f714610a0d6f1c2c5a2db96`; 830.893 registros reconciliados pelo manifesto atual |
| Publicações anteriores | 18 | 1.007.476.565 | 6 diretórios; inclui a publicação de rollback validada abaixo |
| Cache operacional | 22 | 744.490.959 | Nenhum par de cache elegível no snapshot |
| Qualidade, auditorias e manifestos | 12 | 857.960 | Inclui manifesto ativo de 21.918 bytes, sete relatórios com 106.463 bytes e os resultados locais de auditoria e simulação |
| Arquivos temporários órfãos | 0 | 0 | Nenhum `.tmp` ou `.part` antigo encontrado |
| Power BI | 25 | 62.364 | 25 rastreados no Git |
| Documentação | 38 | 2.006.499 | Inclui exportações documentais locais |
| Scripts e testes | 49 | 630.507 | Inclui artefatos locais de execução |
| Metadados Git locais | 269 | 600.086 | Soma lógica em `.git` |
| Outros arquivos | 10 | 10.918 | Fora de `data/`, PBIP, docs, scripts, testes e `.git` |
| `data/` fora das quatro áreas CAT | 2 | 40.378 | Os dois arquivos AEPS de exemplo estão rastreados |

Os arquivos somaram 2.505.169.106 bytes lógicos no snapshot, antes do commit e da geração do ZIP documental desta fase. Os 175,97 MB da área bruta incluem metadados locais além dos 175,95 MB em ZIPs. Os 1,58 GB de CSVs retidos já incluem os 573,02 MB da publicação ativa. Onze CSVs do cache repetem conteúdo encontrado no tratado e representam 670.308.500 bytes lógicos no próprio cache. O volume D: tinha 397.361.311.744 bytes livres de 512.107.737.088 bytes totais.

### Repetição byte a byte e rollback

Os 27 CSVs em sete publicações somam 1.580.495.008 bytes. A comparação SHA-256 encontrou 11 conteúdos distintos, totalizando 670.308.500 bytes, e 910.186.508 bytes de cópias lógicas repetidas. A economia elegível depende de qual publicação cada cópia compõe, dos manifestos e da retenção para recuperação.

O manifesto incremental externo local tem 21.924 bytes e aponta para a publicação `2a454a9a54db435a91959bbad95ba0d8`, com 573.018.443 bytes. `scripts.cat.pipeline.validar` conferiu seus hashes de bruto, relatório e nove CSVs: **830.893 lidos, 830.893 processados, zero não processados e 283 repetições internas excedentes**. Essa publicação é igual à publicação ativa por SHA em cada uma das nove partições e deve ser preservada como a cópia anterior de rollback.

Os cinco pilotos antigos têm relatórios agregados e não possuem manifestos próprios com hashes dos CSVs. Dois foram comprovados como cópias das partições ativas. Os três restantes ficam protegidos. A ausência de um manifesto histórico impede certificar a publicação original a partir do relatório agregado.

## Candidatos e recomendação de retenção

| Pasta candidata | Arquivos | Economia lógica |
|---|---|---:|
| `data/tratados/cat/7ccc8452367c4d54856a949c079c1ac1/` | `CAT-2026-08.csv` e `CAT-2026-09.csv` | 97.290.057 bytes |
| `data/tratados/cat/965f50f4da6d4489841a2040b3d4409e/` | `CAT-2026-08.csv` e `CAT-2026-09.csv` | 97.290.057 bytes |
| **Total condicionado à aprovação** | **Quatro CSVs** | **194.580.114 bytes** |

Os quatro CSVs têm nomes e SHA-256 iguais às respectivas partições da publicação ativa. Manter os relatórios agregados correspondentes. Antes de autorizar remoção, confirmar a publicação de recuperação e preservar seu manifesto temporário em área protegida. A lista deve ser recalculada antes de qualquer execução futura. O snapshot não mostrou temporários ou pares de cache elegíveis pelo critério padrão.

Preservar os nove brutos oficiais, seus manifestos e metadados, a publicação ativa, a anterior validada, os contratos e a documentação. Manter as demais publicações até reconstruir seus manifestos e demonstrar a relação com a ativa. O cache acelera reexecuções. A Fase 2.3.1 mediu 14,20 s em reaproveitamento e 196,55 s em reprocessamento integral. A eventual remoção de pares só deve ser avaliada após confirmar a capacidade de reprodução e o custo da próxima execução. Temporários exigem lock livre e snapshot estável.

Qualquer limpeza efetiva requer uma decisão posterior que aprove caminhos específicos, motivo e economia. O código desta fase não contém rotina de exclusão.

## Atualização da Fase 3.1.1

A publicação necessária ao Power BI é o snapshot dimensional fixado em seu parâmetro. Os brutos oficiais, manifesto tratado integral e versão de recuperação continuam indispensáveis. A publicação plana pode ser regenerada para materializar outra versão. O cache do Power BI pode ser regenerado a partir do snapshot dimensional e o cache Python de tratamento pode ser regenerado a partir dos brutos, com custos de recomputação diferentes.

A nova verificação SHA-256 confirmou os quatro CSVs da proposta anterior, somando **194.580.114 bytes**. A cópia plana preliminar **800573c5cab44ffc97cc586a55f8310d** ocupa **130.402.585 bytes** e fica fora da seleção ativa. O candidato dimensional com chave anatômica textual ocupa **124.940.026 bytes** com manifesto. O snapshot dimensional ativo usa **80.955.177 bytes** com manifesto. A proposta para uma futura decisão é reter o snapshot ativo, manter uma versão compatível validada para recuperação quando disponível e avaliar os intermediários regeneráveis por caminho e hash. A auditoria preservou todos esses arquivos. [Medições da Fase 3.1.1](../relatorios/fases/fase-3-1-1.md)

## Testes e limitações

Seis testes específicos cobrem proteção de brutos, publicação ativa e rastreados, validação de SHA, cache antigo em par e falhas de manifesto ou lock. Cinco passaram. A fixture de symlink exigia um privilégio indisponível no Windows. A revisão independente reproduziu uma junction NTFS e confirmou sua recusa.

A auditoria não calcula alocação física NTFS nem varre o restante de `%TEMP%`; somente consulta o manifesto incremental diretamente relacionado e valida os caminhos dentro do projeto. O espaço livre é do volume, não atribuível exclusivamente ao projeto. O simulador não substitui validação funcional no Power BI e não define retenção automática.
