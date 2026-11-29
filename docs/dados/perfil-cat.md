# Perfil exploratório dos microdados da CAT

**Consulta e coleta em 29/11/2026.** Foram selecionados três pacotes nominais para atravessar o catálogo histórico e o atual, observar competências com volumes distintos e testar uma eventual aproximação com os anuários. A leitura usou apenas o CSV de cada ZIP. Os originais e o perfil JSON de execução ficaram em `%TEMP%/codex-acidentes-fase1-cat/`, fora do repositório. Os links apontam para o INSS e para o armazenamento indicado pelo próprio INSS. [Catálogo histórico em JSON](https://dadosabertos.inss.gov.br/api/3/action/package_show?id=60982ce4-0258-49be-bebc-c1ff5309ba4b) · [Catálogo atual em JSON](https://dadosabertos.inss.gov.br/api/3/action/package_show?id=e6219d53-5478-4143-bcb9-a922ee622eca)

## Arquivos efetivamente lidos

| Competência nominal | Registros de CAT | Colunas | ZIP em bytes | CSV em bytes | `Last-Modified` HTTP em UTC | Evidência |
|---|---:|---:|---:|---:|---|---|
| 2023-05 | 57.499 | 24 | 14.742.997 | 33.637.327 | 2023-06-23 16:54:37 | [Metadados](https://dadosabertos.inss.gov.br/api/3/action/resource_show?id=85ec613f-5acd-4637-b20f-1f72528537d2) · [ZIP](https://armazenamento-dadosabertos.s3.sa-east-1.amazonaws.com/Plano+2016_2018_Grupos+de+dados/INSS+-+Comunica%C3%A7%C3%A3o+de+Acidente+de+Trabalho+-+CAT/D.SDA.PDA.005.CAT.202305.ZIP) |
| 2025-12 | 126 | 27 | 36.902 | 58.154 | 2026-01-28 17:42:37 | [Metadados](https://dadosabertos.inss.gov.br/api/3/action/resource_show?id=d57dfbe5-207f-4d0f-8d9c-977f42957cd0) · [ZIP](https://armazenamento-dadosabertos.s3.sa-east-1.amazonaws.com/PDA_2025_2027/Grupos_de_dados/Comunica%C3%A7%C3%B5es+de+Acidente+de+Trabalho+%E2%80%93+CAT/D.SDA.PDA.005.CAT.202512.ZIP) |
| 2026-08 | 67.583 | 27 | 16.123.022 | 30.953.460 | 2026-10-01 12:47:25 | [Metadados](https://dadosabertos.inss.gov.br/api/3/action/resource_show?id=a180debf-6457-4f2d-83ef-4f26d55a4691) · [ZIP](https://armazenamento-dadosabertos.s3.sa-east-1.amazonaws.com/PDA_2025_2027/Grupos_de_dados/Comunica%C3%A7%C3%B5es+de+Acidente+de+Trabalho+%E2%80%93+CAT/D.SDA.PDA.005.CAT.202608.ZIP) |

SHA-256 dos ZIPs, na mesma ordem:

- `0cc93f1e0be780c4dc3157fdd7aa87c97d1128604c89b620626d39c4d9201ad6`
- `00bc4b649e3a4fe859d325ef21a2457b092a1dab3dba9c8b70e69ce24a7cf12d`
- `f514263e65f319c49cb49687308d2387d55aa7c8862b6d7b85b56a36b3d3d5f0`

Os três downloads retornaram HTTP 200 e continham membros CSV, JSON e XML com base `D.SDA.PDA.005.CAT.AAAAMM`. O recurso de dezembro de 2025 está rotulado CSV no catálogo, embora entregue ZIP. Os CSVs foram lidos com `;`, cabeçalho, codificação compatível com Windows-1252 e ausência de BOM UTF-8. Não houve linha com quantidade divergente de campos. O catálogo deixou `last_modified` do recurso vazio nas três amostras. Uma única coleta não permite confirmar republicações. Recomenda-se comparar hashes em novas coletas e preservar versões quando o conteúdo mudar, independentemente da URL ou competência nominal.

Os dois arquivos grandes equivaleriam a cerca de **371–404 MB/ano em CSV** e **177–193 MB/ano nos ZIPs com os três formatos**, se doze meses repetissem os tamanhos observados. Trata-se de uma ordem de grandeza calculada com dois arquivos, excluído o dezembro atípico.

## Leiautes observados

As posições abaixo são de base 1. `—` indica ausência no leiaute. A tabela preserva os cabeçalhos e distingue apenas por posição as ocorrências repetidas. `Munic Empr` é descrito no glossário como município da sede da empresa. O glossário também separa UF da sede e UF da ocorrência. Nenhuma coluna se chama município de ocorrência, município de residência ou lateralidade. [Glossário do INSS](https://dadosabertos.inss.gov.br/api/3/action/resource_show?id=d5c33f7a-73a3-43f6-bcf5-cce07eef8c8c)

| Cabeçalho publicado | 2023-05 | 2025-12 e 2026-08 | Tipo observado ou interpretação |
|---|---:|---:|---|
| `Agente  Causador  Acidente` | 1 | 1 | Descrição textual |
| `Data Acidente` | 2, 19, 21 | 2, 23 | Em 2023 as duas primeiras são `AAAA/MM` e a terceira `DD/MM/AAAA`. Nos arquivos recentes, ambas `DD/MM/AAAA` |
| `CBO` | 3 | 3, 4 | 2023 combina código e rótulo. Recentes separam código textual de seis dígitos e rótulo que também pode trazer o código |
| `CID-10` | 4 | 5, 6 | 2023 combina código e rótulo. Recentes separam código e rótulo |
| `CNAE2.0 Empregador` | 5, 6 | 7, 8 | Código textual de quatro dígitos e descrição em cada par |
| `Emitente CAT` | 7 | 9 | Categoria do emitente |
| `Espécie do benefício` | 8 | 10 | Categoria publicada, com validação de domínio em aberto |
| `Filiação Segurado` | 9 | 11 | Categoria de filiação |
| `Indica Óbito Acidente` | 10 | 12 | `Sim` / `Não` nos três arquivos |
| `Munic Empr` | 11 | 13 | Código e descrição do município da sede da empresa, segundo o glossário |
| `Natureza da Lesão` | 12 | 14 | Descrição textual |
| `Origem de Cadastramento CAT` | 13 | 15 | Categoria da origem |
| `Parte Corpo Atingida` | 14 | 16 | Descrição textual sem código em coluna própria |
| `Sexo` | 15 | 17 | Categoria declarada, com marcador e categoria indeterminada em alguns arquivos |
| `Tipo do Acidente` | 16 | 18 | `Típico`, `Trajeto` e `Doença` |
| `UF  Munic.  Acidente` | 17 | 19 | Nome de UF, com forte anomalia de consistência |
| `UF Munic. Empregador` | 18 | 20 | Nome da UF da sede, segundo o glossário |
| `Data  Afastamento` | — | 21 | `DD/MM/AAAA` ou marcador |
| `Data Despacho Benefício` | 20 | 22 | `AAAA/MM` em 2023 e `DD/MM/AAAA` nos arquivos recentes, com marcadores |
| `Data Nascimento` | 22 | 24 | `DD/MM/AAAA` ou marcador. Insumo restrito para derivar faixa etária |
| `Data Emissão CAT` | 23 | 25 | `DD/MM/AAAA` |
| `Tipo de Empregador` | — | 26 | Categoria de identificação do empregador. O domínio observado inclui `CPF` |
| `CNPJ/CEI Empregador` | 24 | 27 | Identificador textual de empregador, com possíveis identificadores de pessoa física |

**Implicação para a leitura.** `csv.DictReader` com os cabeçalhos originais sobrescreveria colunas homônimas. A amostra do membro JSON também mostrou chaves repetidas no mesmo objeto, com risco de perda em leitores que preservam apenas a última ocorrência. Para o protótipo de extração, usar CSV posicional, comparar o cabeçalho completo e reter o valor original antes de normalizar. O preenchimento integral de um campo na amostra evidencia apenas a sua disponibilidade nesses pacotes. As regras de obrigatoriedade do formulário S-2210 são referência operacional e não garantem a presença no extrato público. [Leiaute S-2210](https://www.gov.br/esocial/pt-br/documentacao-tecnica/leiautes-esocial-versao-s-1-3-nt-07-2026-rev-20-10-2026)

## Qualidade e disponibilidade

Os números são contagens por arquivo. A exploração distingue vazio após remoção de espaços, marcadores de ausência ou não classificação e valor preenchido fora do domínio ou formato testado. Marcadores observados incluem `{ñ class}`, `Zerado`, `Não Informado`, `Em Branco`, `0000/00`, `00/00/0000` e, especificamente no código de CNAE, `0000`. Os testes de forma de CBO, CNAE, CID e município não validam a existência do código no dicionário.

| Verificação | 2023-05 | 2025-12 | 2026-08 |
|---|---:|---:|---:|
| Excedentes de linhas idênticas em todos os campos, sem exclusão | 4 | 0 | 22 |
| Parte do corpo vazia ou marcador genérico testado | 0 | 0 | 0 |
| Partes do corpo distintas após remover espaços externos | 45 | 27 | 42 |
| Marcador em agente causador | 2.705 | 13 | 586 |
| Vazio ou marcador na natureza da lesão | 0 | 0 | 0 |
| Marcador no rótulo de CBO | 6.209 | 12 | 9.119 |
| Marcador no código de CNAE | 1.643 | 2 | 2.469 |
| Marcador no rótulo de CNAE | 1.712 | 2 | 2.507 |
| Código de CID-10 vazio | Código e descrição juntos | 0 | 67.583 |
| Marcador ou valor fora do domínio na UF de ocorrência | 20.429 | 23 | 21.963 |
| Marcador na UF do empregador | 2.580 | 2 | 2.537 |
| Marcador no município do empregador | 6 | 0 | 23 |
| Sexo não informado | 578 | 0 | 3.788 |
| Sexo indeterminado, mantido como categoria declarada | 2 | 0 | 187 |
| Data de nascimento marcada como ausente | 286 | 0 | 3.788 |
| Data de nascimento válida e idade entre 0 e 110 na ocorrência | 57.213 | 126 | 63.795 |
| Óbito marcado como `Sim` | 275 | 0 | 283 |
| Tipo de acidente típico | 42.493 | 40 | 47.477 |
| Tipo de acidente de trajeto | 13.789 | 27 | 17.706 |
| Tipo de acidente doença | 1.217 | 59 | 2.400 |
| Data de afastamento marcada como ausente | Sem campo próprio | 29 | 626 |
| Data de despacho de benefício marcada como ausente | 57.497 | 126 | 67.583 |

- **Descrições e códigos.** Em agosto de 2026 o CID está integralmente vazio, com o rótulo `Em Branco`, enquanto em dezembro de 2025 o código está presente nos 126 registros. Códigos CBO e CNAE precisam de mapeamento por versão, com armazenamento textual para preservar zeros. Nos arquivos recentes, os rótulos “sem classificação” em CBO não impedem a presença estrutural de um código de seis dígitos. Validação com a classificação oficial continua necessária. Descrições de região, agente e lesão exigirão revisão de truncamentos, espaços e categorias genéricas.
- **Geografia.** Entre linhas com as duas UFs dentro do domínio, houve **0/37.070**, **0/102** e **3/44.161** coincidências. `São Paulo` na UF da sede e `Maranhão` na UF de ocorrência apareceram juntos 19.674, 40 e 21.847 vezes, respectivamente. Em 2023 todos os 19.674 registros com UF da sede São Paulo apresentaram Maranhão como ocorrência. Outros pares desproporcionais se repetiram, como Minas Gerais–Rondônia e Paraná–Roraima. O padrão é compatível com problema de codificação ou rotulagem, sem evidência suficiente para identificar a causa. Suspender o recorte por UF de ocorrência até consultar a fonte e verificar outros recursos. Avaliar separadamente a consistência código–nome de `Munic Empr` e a interpretação como sede.
- **Idade e sexo.** Há viabilidade de faixa etária derivada nas linhas com datas válidas. A janela de 0 a 110 anos é uma checagem exploratória, e casos pediátricos ou centenários exigem validação contextual. A data de nascimento, o identificador de empregador e as combinações que possam identificar pessoas ficam fora de análises publicadas. As ausências devem permanecer visíveis nos indicadores de cobertura.
- **Afastamento e óbito.** Nos dois arquivos recentes, 49 e 53.136 datas de afastamento coincidem com a data de ocorrência. A amostra contém data, sem duração ou término do afastamento. `Indica Óbito Acidente` mede a sinalização de óbito no registro, sem comprovar óbito único ou identificar o tipo da comunicação. O cruzamento com o SIM deve considerar unidade e cobertura próprias.
- **Dezembro de 2025.** O ZIP oficial tem 126 registros, uma única data de emissão, 74 emitidos por segurado/dependente e apenas seis por empregador. Toda a coluna de origem está marcada como não classificada. Esse material integra a análise de qualidade, com cobertura mensal indeterminada. Verificar com o INSS ou por nova edição antes de usá-lo numa série.

## Datas, competência e unidade de contagem

| Verificação | 2023-05 | 2025-12 | 2026-08 |
|---|---:|---:|---:|
| Ocorrência no mês nominal | 47.286 | 12 | 51.872 |
| Emissão no mês nominal | 57.499 | 126 | 67.383 |
| Ambas no mês nominal | 47.286 | 12 | 51.746 |
| Emissão em dias distintos | 31 | 1 | 32 |
| Ocorrência ou emissão com data inválida, vazia ou marcador | 0 | 0 | 0 |
| Emissão anterior à ocorrência | 0 | 0 | 0 |
| Emissão mais de 30 dias após ocorrência | 2.978 | 45 | 4.607 |

Em maio de 2023, as duas colunas mensais reproduzem o mês da data diária de ocorrência em todas as 57.499 linhas. Nos dois arquivos recentes, as duas colunas de ocorrência coincidem integralmente. Em agosto de 2026, **200 registros foram emitidos em setembro**, incluindo 126 com ocorrência em agosto. A competência é atributo de publicação e os filtros temporais devem usar explicitamente ocorrência ou emissão. Uma comparação mensal com o AEAT ou AEPS exige considerar comunicações emitidas em arquivos de outras competências e entender os critérios de extração, revisão e seleção do INSS.

O eSocial identifica a CAT inicial, a reabertura e a comunicação de óbito subsequente por tipo de CAT. O recibo representa o número da comunicação no eSocial e permite referenciar uma CAT de origem. A retificação tem tratamento próprio no leiaute. Na amostra pública não há número da CAT, recibo, CAT de origem, CPF de trabalhador ou marcador de tipo/retificação da comunicação. `Tipo do Acidente` distingue típico, trajeto e doença e `Emitente CAT` indica quem emitiu. Um identificador de empregador ou uma combinação de datas e atributos não prova identidade do acidente ou trabalhador. Preservar **Registros de CAT** como unidade e as duplicidades exatas como indicador de qualidade sem exclusão arbitrária. [Manual S-2210](https://www.gov.br/esocial/pt-br/empresas/manual-web-geral) · [Leiautes e regras do eSocial](https://www.gov.br/esocial/pt-br/documentacao-tecnica/leiautes-esocial-versao-s-1-3-nt-07-2026-rev-20-10-2026)

## Reprodução

Com os ZIPs oficiais salvos externamente como `AAAA-MM.zip`, o [script exploratório](../../scripts/exploracao/perfilar_cat.py) valida os dois cabeçalhos conhecidos e imprime somente metadados e agregados. Os hashes usados internamente para contar repetições de linhas não são exportados. A listagem de rótulos e pares de UF suprime grupos abaixo de dez registros por arquivo. O número de categorias distintas preserva esses grupos e o JSON informa quantos registros tinham rótulos suprimidos. A saída é local e deve ser inspecionada antes de qualquer redistribuição. A reprodução usa apenas a biblioteca padrão do Python.

```powershell
$cat = Join-Path $env:TEMP 'codex-acidentes-fase1-cat'
python -X utf8 scripts/exploracao/perfilar_cat.py "$cat/2023-05.zip" "$cat/2025-12.zip" "$cat/2026-08.zip" |
    Set-Content -LiteralPath "$cat/perfil-agregado.json" -Encoding utf8
```
