# Compatibilidade histórica das amostras CAT

Em 29/11/2026 foram perfilados dez conteúdos distintos, com 740.478 linhas e 197.738.510 bytes brutos. A seleção cobre um semestre XLSX, um trimestre CSV, os dois lados da transição de catálogo, quatro lotes em torno das anomalias e dois lotes recentes. Maio/2023, dezembro/2025 e agosto/2026 reutilizam a [amostra da Fase 1](perfil-cat.md). O segundo objeto de 2012 foi baixado para comparar o hash, e dezembro/2025 foi baixado novamente para verificar a versão. As distribuições mensais de ocorrência e emissão, diárias de emissão, cabeçalhos posicionais, hashes e contagens agregadas estão em [amostras-cat.json](amostras-cat.json).

## Matriz de cobertura observada

As datas são lidas das colunas publicadas. O mês nominal vem do título ou nome do arquivo. `Consistente` indica uma janela aparente de emissão, sem aferição de completude populacional. A contagem de excedentes mede repetições de linhas exatamente iguais dentro do arquivo. Nenhuma linha foi eliminada.

| Lote nominal e motivo da seleção | Linhas / colunas / excedentes | Emissão observada | Ocorrência observada | Cobertura |
|---|---:|---|---|---|
| Jul–dez/2012, série semestral e duplicação de objetos | 238.318 / 40 / 7 | 01/07 a 28/12/2012; apenas 1.249 emissões em dezembro ante 42.974 em novembro | 01/01/2012 a 13/12/2019; um registro em 2019 | Aparentemente parcial em dez/2012; data futura isolada em relação à emissão do lote |
| Jan–mar/2019, série trimestral CSV | 110.798 / 25 / 5 | 01/01 a 31/03/2019, 90 dias | 01/01 a 31/03/2019 | Aparentemente consistente |
| Mai/2023, fim do catálogo histórico | 57.499 / 24 / 4 | 01/05 a 31/05/2023, 31 dias | Jan a mai/2023; 47.286 ocorrências em maio | Aparentemente consistente |
| Jun/2023, abertura do catálogo atual | 52.831 / 24 / 5 | Coluna explícita ausente | Jan a jun/2023; 8.444 em maio e 42.800 em junho | Indeterminada para emissão; perfil de ocorrência disponível |
| Out/2025, vizinho anterior | 81.904 / 27 / 20 | 01/10 a 01/11/2025; 81.699 no mês nominal e 205 no dia seguinte | Jan/2025 a 01/11/2025; 65.311 em outubro | Aparentemente consistente, com borda de emissão |
| Nov/2025, anomalia adjacente | 205 / 27 / 0 | Apenas 01/11/2025 | 19/03 a 01/11/2025; 10 no mês nominal | Aparentemente parcial |
| Dez/2025, confirmação da anomalia | 126 / 27 / 0 | Apenas 01/12/2025 | 02/01 a 01/12/2025; 12 no mês nominal | Aparentemente parcial |
| Jan/2026, vizinho posterior | 53.595 / 27 / 8 | 01/01 a 01/02/2026; 53.578 no mês nominal e 17 em fevereiro | Jan/2026 | Aparentemente consistente, com borda de emissão |
| Ago/2026, janela recente comparável | 67.583 / 27 / 22 | 01/08 a 01/09/2026; 67.383 no mês nominal e 200 em setembro | Jan/2026 a 01/09/2026; 51.872 em agosto | Aparentemente consistente, com borda de emissão |
| Set/2026, último lote publicado | 77.619 / 27 / 97 | 01/09 a 01/10/2026, 31 datas distintas; 77.420 no mês nominal e 199 em outubro | Jan/2026 a 01/10/2026; 15.137 em agosto e 58.520 em setembro | Aparentemente consistente, com borda de emissão |

Os nove CSVs, incluindo membros de ZIP, foram lidos em Windows-1252 com `;`. O XLSX tem uma folha e cabeçalho na segunda linha. Não houve linhas não vazias de largura diferente nem datas de emissão/ocorrência inválidas entre os campos interpretados. A data de 2019 na planilha de 2012 é válida no calendário e discrepante do período da emissão. A queda de dezembro/2012 é um indício restrito à planilha, sem explicação ou confronto mensal compatível nesta fase.

## Layouts observados

Os rótulos abaixo identificam as combinações observadas na amostra. A classificação de um recurso novo depende de seus cabeçalhos e posições.

| Campo | XLSX 40 col. (2012) | CSV 25 col. (2019) | CSV 24 col. (mai/2023) | CSV 24 col. (jun/2023) | CSV 27 col. (2025–26) |
|---|---|---|---|---|---|
| Data do acidente | p3, dia | p2, mês; p23, dia | p2 e p19, mês; p21, dia | p2, p22 e p24, dia e mesma distribuição mensal | p2 e p23, dia e mesma distribuição mensal |
| Data de emissão | p38, dia; competência em coluna própria | p25, dia | p23, dia | Ausente pelo nome; as colunas repetidas têm distribuição de ocorrência | p25, dia; emissão no primeiro dia do mês seguinte observada |
| Tipo de acidente | Típico, trajeto e doença; também há `Tipo da CAT`, campo distinto | Domínio de tipo disponível; sem `Tipo da CAT` | Domínio de tipo disponível | Domínio de tipo disponível | Domínio de tipo disponível |
| Parte do corpo | 44 rótulos, largura máxima observada de 45 caracteres | 41 rótulos, largura máxima 20 | 45 rótulos, largura máxima 45 | 42 rótulos, largura máxima 20 | 42 nos lotes maiores, 27–29 nos parciais; largura máxima 20 |
| Natureza da lesão e agente | Presentes; natureza com 100 marcadores | Presentes; natureza com 44 marcadores | Presentes; agente com 2.705 marcadores | Presentes | Presentes; validar rótulo por lote |
| CNAE 2.0 | Dois cabeçalhos iguais para código e descrição | Mesmo padrão nominal | Mesmo padrão nominal | Mesmo padrão nominal | Mesmo padrão nominal; p7 e p8 têm preenchimentos distintos |
| CBO | Duas colunas homônimas | Duas colunas homônimas | Uma coluna combinada; 6.209 marcadores | Duas colunas homônimas; 6.000 marcadores na segunda | Duas colunas homônimas; na segunda, 9.119 marcadores em ago/26 e 10.516 em set/26 |
| CID-10 | Duas colunas homônimas | Duas colunas homônimas | Uma coluna combinada; 2.774 marcadores | Duas colunas homônimas | Duas colunas homônimas; 100% com marcadores em ago e set/2026, embora preenchidas nos outros lotes amostrados |
| Geografia | Duas UFs, município do empregador, município e UF do segurado, e campos de local do acidente | Município do empregador e duas UFs | Mesmo conjunto básico | Mesmo conjunto básico | Mesmo conjunto básico |
| Demografia | Sexo e data de nascimento; também estado civil | Sexo e data de nascimento | Sexo e data de nascimento | Sexo e data de nascimento | Sexo e data de nascimento |
| Óbito | `Indica Óbito Acidente`, `Indica óbito` e data de óbito | `Indica acidente`; sem equivalência comprovada para óbito | `Indica Óbito Acidente` presente | `Indica Óbito Acidente` presente | `Indica Óbito Acidente` presente |
| Lateralidade | Sem coluna própria | Sem coluna própria | Sem coluna própria | Sem coluna própria | Sem coluna própria |

`Data Despacho Benefício` aparece em 2012, 2019, mai/2023 e nos lotes de 27 colunas, mas não em jun/2023. O tipo do empregador é explícito no layout de 27. Os campos de parte do corpo estavam preenchidos sem os marcadores testados em todas as amostras. Os limites recorrentes de largura e os rótulos abreviados já observados na Fase 1 sustentam validação por layout e por competência. Mudança de largura ou de quantidade de rótulos, isoladamente, não identifica uma versão oficial da classificação. A correspondência anatômica e a lateralidade permanecem pendentes de validação.

## Geografia por finalidade

Foram normalizados apenas espaços, acentos e capitalização para comparar valores publicados. Para `Munic Empr`, testou-se o prefixo numérico de UF do código municipal e comparou-se separadamente com cada coluna de UF em domínio válido. Essas verificações são de coerência interna. [Glossário CAT do INSS](https://dadosabertos.inss.gov.br/api/3/action/resource_show?id=d5c33f7a-73a3-43f6-bcf5-cce07eef8c8c) · [Códigos dos municípios do IBGE](https://www.ibge.gov.br/explica/codigos-dos-municipios.php)

| Lote | Prefixo do município igual à UF do empregador / elegíveis | UFs da ocorrência e do empregador iguais / ambas válidas |
|---|---:|---:|
| 2012-S2 | 238.318 / 238.318 | 6 / 171.279 |
| 2019-Q1 | 110.798 / 110.798 | 9 / 76.792 |
| Mai/2023 | 54.911 / 54.911 | 0 / 37.070 |
| Jun/2023 | 50.346 / 50.346 | 0 / 34.221 |
| Out/2025 | 78.921 / 78.921 | 4 / 53.761 |
| Nov/2025 | 196 / 196 | 0 / 144 |
| Dez/2025 | 124 / 124 | 0 / 102 |
| Jan/2026 | 51.654 / 51.654 | 1 / 35.228 |
| Ago/2026 | 65.023 / 65.023 | 3 / 44.161 |
| Set/2026 | 74.787 / 74.787 | 4 / 50.843 |

- **Ocorrência.** O glossário identifica `UF Munic. Acidente` como UF do local do acidente. O pareamento sistemático São Paulo → Maranhão e Minas Gerais → Rondônia atravessa XLSX e CSV. No XLSX de 2012 são 90.056 e 24.250 linhas, respectivamente. Em set/2026 são 25.394 e 7.284. O padrão é compatível com erro sistemático de codificação ou rotulagem, sem prova do mecanismo ou do valor correto. Manter a UF de ocorrência bloqueada. `Local Acidente` e `Tipo Local Acidente` do XLSX não estabelecem um código municipal de ocorrência.
- **Empregador.** UF e município representam a referência cadastral do empregador. A coerência interna sustenta uso exploratório com esse rótulo, após checar preenchimento e chaves municipais completas. A comparação de prefixo não valida cada município do cadastro do IBGE, nem a identificação do estabelecimento em que ocorreu o acidente.
- **Segurado e residência.** `Munic Seg` e `UF Munic. Segurado` aparecem no XLSX. A UF tem 5.886 marcadores nessa amostra. Sem documentação versionada que caracterize residência e sem esses campos nos CSVs analisados, a dimensão residencial fica indisponível para o piloto.
- **Comparação externa.** A tabela mensal do AEPS serve como referência nacional por situação do registro. A investigação não encontrou um confronto externo com o mesmo eixo geográfico, universo e recorte temporal capaz de validar a UF de ocorrência do microdado. Mantenha os eixos de ocorrência, empregador e segurado independentes.

## Reprodução

Com Python 3.11 ou superior, rode `python -X utf8 scripts/exploracao/perfilar_historico_cat.py <arquivos locais>`. Os microdados ficam fora do repositório. O script gera somente agregados, sem exportar identificadores ou linhas individuais. Os metadados de coleta e a lista dos arquivos de entrada, com SHA-256, constam no JSON de amostras.
