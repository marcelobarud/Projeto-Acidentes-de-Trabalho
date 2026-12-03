# Fase 4.2.5 — procedência e cache local das referências oficiais

**Estado:** mecanismo local reproduzível implementado e exercitado em 03/12/2026. As referências abaixo foram examinadas para as análises exploratórias da fase; o armazenamento não integra o snapshot, o pipeline ativo, o modelo semântico ou o PBIP.

## Política de armazenamento e procedência

O projeto conserva somente URLs, metadados de validação e hashes no conteúdo versionado. O ZIP CBO e o JSON CNAE são mantidos em `data/referencias-oficiais/`, caminho coberto pela regra `/data/referencias-oficiais/` do `.gitignore`; esse cache é persistente entre execuções e não é removido pelo script. Permanece fora do Git e da exportação documental. O script também aceita um diretório explicitamente externo ao repositório. Os originais são guardados sob nomes derivados do SHA-256 e o manifesto local não registra o caminho de origem fornecido pelo usuário. O manifesto inclui hash bruto, tamanho, hora de registro, validação, hash derivado canônico e inventário de hashes dos CSV internos do ZIP CBO.

`coletado_em_utc` fica nulo: a data em que um arquivo foi originalmente baixado não pode ser recuperada com segurança apenas pelo nome ou pela data de modificação local. `registrado_em_utc` indica somente quando esta cópia foi registrada no cache. CBO não tem revisão/vigência aplicável à CAT identificada no pacote. A página do MTE não explicita os termos de redistribuição do ZIP; a rotina, por isso, trata o conteúdo integral como local até que a autorização seja esclarecida. A mesma política conservadora de cache local é aplicada ao payload da API CNAE.

## Identificação das referências examinadas

| Referência | Origem e versão observada | Bruto (bytes; SHA-256) | Validação e hash derivado canônico SHA-256 |
|---|---|---|---|
| Estrutura CBO | [Downloads CBO — MTE](https://www.gov.br/trabalho-e-emprego/pt-br/assuntos/cbo/servicos/downloads/downloads); pacote identificado como CBO2002, obtido na consulta registrada em 02/12/2026. Revisão e vigência não estabelecidas. | 1.661.520; `a60304e56749240d7ade454c8c81fb784b78f5a8e734b650e39b9e3acb49695b` | 10 grandes grupos, 49 subgrupos principais, 195 subgrupos, 626 famílias e 2.694 ocupações; `8108c279001d7237816b66fc47432ddcf887f0ba3940e92c85fb06fec4eff3ce` |
| Classes CNAE | [API CNAE v2 — IBGE](https://servicodados.ibge.gov.br/api/v2/cnae/classes); nível de classe, CNAE 2.0. | 758.607; `79a99d49b0c5a578c50860485970e025762e5e9ea346e486b5e0105266b4c846` | 673 classes; prefixos locais de quatro dígitos unívocos no payload; `3a1da9c20ec473ef6487c07a46efa475c74fe3384c0af0c287d11ebe73858d53` |

O hash derivado CNAE é calculado sobre a representação JSON canônica dos registros de classe e hierarquia interpretados pelo validador existente. O hash derivado CBO cobre as tabelas hierárquicas de código/título validadas; os sete CSV do ZIP, inclusive sinônimos e perfis, também têm tamanho e hash de membro no manifesto local. Esses hashes permitem identificar a entrada e reproduzir as validações, sem incorporar cópias derivadas ou conteúdo bruto ao Git.

As análises, limitações semânticas e reconciliações correspondentes estão nos relatórios [CBO](fase-4-2-5-cbo.md) e [CNAE](fase-4-2-5-cnae.md). A correspondência da CNAE é estrutural pelo prefixo da classe, não afirma vigência cadastral nem que a atividade ocorreu no local do acidente. Códigos e títulos CBO não foram promovidos ao modelo.

## Reproduzir o registro e verificar o cache

Obtenha os arquivos diretamente das fontes oficiais e informe a pasta de cache persistente, ignorada pelo Git:

```powershell
$cache = Join-Path (Get-Location) 'data/referencias-oficiais'
python scripts/cat/referencias_oficiais.py `
  --armazenamento-local $cache `
  --cbo-zip <caminho-local-do-zip-CBO> `
  --cnae-json <caminho-local-do-json-CNAE>

python scripts/cat/referencias_oficiais.py `
  --armazenamento-local $cache `
  --verificar
```

O primeiro comando valida os arquivos antes de registrá-los em diretórios separados e escreve um manifesto datado por operação. O segundo percorre os manifestos existentes, verifica os hashes dos brutos e recalcula as validações e hashes derivados. Uma alteração ou corrupção interrompe o comando com erro. A rotina não baixa dados automaticamente, não requer snapshot, não escreve CSV candidato e não imprime registros de CAT. Seu uso não participa de atualização do Power BI. O cache permanece no disco até remoção local explícita; ele não altera nem aponta para o snapshot ativo.

### Evidência de execução

Com os arquivos já consultados, o registro local criou um manifesto para duas fontes; a verificação posterior aprovou **2 de 2 referências**. Os brutos ficam no cache ignorado `data/referencias-oficiais/`, sem alteração do snapshot ativo. A aprovação de integridade não resolve as lacunas de licença, vigência da CBO ou compatibilidade semântica do campo CNAE; estes pontos continuam pendentes e não autorizam redistribuição ou promoção a produção.
