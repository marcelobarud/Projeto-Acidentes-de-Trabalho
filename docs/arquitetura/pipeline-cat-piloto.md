# Execução local do pipeline piloto da CAT

Use Python 3.11 ou superior no Windows, na raiz do repositório. O pipeline usa a biblioteca padrão, o inventário oficial e o contrato posicional de 27 colunas. A janela padrão é agosto–setembro de 2026. Para selecionar outra janela, repita `--competencia` com todos os meses desejados. O inventário deve conter um único recurso mensal oficial para cada competência. A publicação aceita somente o layout homologado. [Inventário](../dados/inventario-cat.json) · [Contrato](../dados/contrato-cat-piloto.md)

```powershell
# Coletar ou conferir o cache dos dois ZIPs oficiais
python scripts/processar_cat.py ingerir

# Processar apenas ZIPs íntegros já em cache
python scripts/processar_cat.py processar

# Ingerir, transformar e validar em um comando
python scripts/processar_cat.py executar --competencia 2026-08 --competencia 2026-09

# Conferir hashes, cabeçalhos, composição e contagens da janela ativa
python scripts/processar_cat.py validar

# Reexecutar a transformação mesmo quando há um resultado verificado
python scripts/processar_cat.py processar --reprocessar

# Consultar novamente os mesmos recursos oficiais
python scripts/processar_cat.py executar --atualizar
```

Para aproveitar uma coleta anterior, use `ingerir --local '2026-08=C:\caminho\agosto.zip' --local '2026-09=C:\caminho\setembro.zip'`. O ZIP local é comparado com o SHA-256 do recurso registrado no inventário. A coleta oficial usa a URL retirada do catálogo do INSS, confere tamanho quando informado, integridade ZIP e SHA-256. Um hash novo na mesma URL fica como versão distinta do recurso. A referência anterior continua registrada e uma divergência exige revisão antes de homologar a nova versão.

## Áreas locais e publicação

| Caminho | Conteúdo |
|---|---|
| `data/brutos/cat/` | ZIPs originais, por competência, recurso e hash, e indicação da versão disponível no cache |
| `data/tratados/cat/<publicação>/` | Apenas os CSVs UTF-8, um por competência de conteúdo único, com `;` como delimitador |
| `data/qualidade/cat/manifesto.json` | Ponteiro completo da janela ativa e vínculo entre brutos, relatório e CSVs |
| `data/qualidade/cat/` | Relatórios agregados, resumo da ingestão e registro operacional de falha |
| `data/temporarios/cat/` | Preparação e cache operacional para reaproveitar partições compatíveis |

Essas áreas CAT estão ignoradas pelo Git. Aponte o futuro conector Pasta do Power BI para o diretório exato da publicação ativa indicado em `diretorio_csv`. A raiz de `data/tratados/cat/` também pode conter publicações anteriores, preservadas para rastreabilidade e recuperação. O manifesto é trocado por último, depois de verificar os arquivos e a reconciliação. Durante uma falha, a publicação previamente ativa permanece disponível. Em seguida, corrija a origem ou o layout e repita o comando. Use `--atualizar` quando o bruto precisar de nova coleta e `--reprocessar` para forçar a transformação local. Consulte `ultima-falha.json` para a etapa e o diagnóstico. Um término entre a criação dos artefatos e a atualização do manifesto pode deixar uma publicação sem referência.

## Manifesto, contagem e controles

O manifesto separa metadados CKAN em `metadados_fonte` dos resultados operacionais. Registra recurso, URL, competência, data da coleta local, bytes, SHA-256, arquivo bruto, contrato, versão de regras, status e CSV por competência. O relatório referenciado contém as ocorrências agregadas por arquivo e janela. O manifesto registra o hash do relatório e o de cada CSV.

A unidade é **Registros de CAT**. Um SHA-256 de ZIP repetido contribui com uma única partição e conserva a associação aos demais recursos. Repetições de linhas são medidas antes da normalização com o fingerprint da sequência dos 27 valores originais em ordem. A comparação entre lotes conta fingerprints distintos em comum e também soma a menor multiplicidade por fingerprint. Os fingerprints ficam apenas no cache operacional local, para reaproveitar a auditoria quando a janela muda. A chave de linha no CSV usa o hash bruto e a posição no CSV de origem. Essa chave identifica a linha publicada nesta versão do arquivo.

Layout inesperado, quebra da integridade e divergências de reconciliação bloqueiam a publicação. Campos tipados inválidos, marcadores de ausência, categorias sem correspondência e datas fora do mês nominal entram nos controles de qualidade. A competência nominal, a data do acidente e a data de emissão são dimensões temporais separadas. Os campos de data de nascimento e identificador do empregador permanecem restritos ao original. UF de ocorrência, CID-10 sem preenchimento útil e lateralidade sem coluna explícita ficam indisponíveis para recortes analíticos.

## Expansão futura

Para reproduzir a janela aprovada de janeiro a setembro de 2026 no PowerShell, selecione explicitamente os nove recursos e rode a auditoria da publicação ativa. O padrão do comando segue sendo o piloto de agosto e setembro. A auditoria cruza posições e chaves técnicas entre brutos e tratados e emite somente agregados.

```powershell
$competenciasCat = 1..9 | ForEach-Object { '--competencia'; '2026-{0:00}' -f $_ }
python scripts/processar_cat.py executar @competenciasCat
python scripts/processar_cat.py validar
python scripts/auditar_cat_2026.py --saida data/qualidade/cat/auditoria-2026.json
```

A auditoria lê o manifesto uma vez e usa as partições daquela publicação, mesmo que o ponteiro ativo seja trocado durante a leitura. Para reproduzir o JSON documental, acrescente `--resumo-publicavel docs/dados/qualidade-cat-2026.json`, que suprime cruzamentos raros e mantém as faixas de atraso. Operadores devem ler o manifesto ativo para descobrir a pasta de CSVs da janela. [Homologação da janela aprovada](../relatorios/fases/fase-2-3-1.md)

Antes de incluir outros períodos, compare o cabeçalho ordenado, os domínios, as somas por competência e o preenchimento. Novos layouts exigem regras próprias, validação de compatibilidade e nova versão do contrato quando afetarem a saída. A aceitação de um lote posterior com novo hash exige examinar o relatório de divergências. A futura integração ao Power BI deverá validar a cobertura dos atributos escolhidos e os resultados da silhueta com a unidade de contagem definida para a CAT.
