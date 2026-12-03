# Fase 4.2.5 — validação e preparação candidata da CBO

**Consulta:** 02/12/2026. **Estado:** referência oficial inspecionada e rotina candidata testada; enriquecimento não promovido ao snapshot, às dimensões de produção ou ao PBIP.

## Fonte, versão e reutilização

O MTE disponibiliza o arquivo [Estrutura CBO (CSV), ZIP](https://www.gov.br/trabalho-e-emprego/pt-br/assuntos/cbo/servicos/downloads/downloads), consultado em 02/12/2026. A página informa que foi atualizada em 06/06/2025 e lista separadamente Grande Grupo, Subgrupo Principal, Subgrupo, Família, Ocupação, Sinônimo e Perfil Ocupacional. O pacote obtido em 02/12/2026 tinha 1.661.520 bytes e SHA-256 `A60304E56749240D7ADE454C8C81FB784B78F5A8E734B650E39B9E3ACB49695B`.

Os arquivos hierárquicos do pacote têm colunas `CODIGO` e `TITULO`, separador `;` e codificação Windows-1252. A validação encontrou 10 grandes grupos, 49 subgrupos principais, 195 subgrupos, 626 famílias e 2.694 ocupações. Todos os códigos observados passaram pelos comprimentos esperados e cada nível filho apontou para exatamente um prefixo de pai presente na tabela hierárquica. Os zeros à esquerda são mantidos como texto.

A página de [informações gerais da CBO — MTE](https://www.gov.br/trabalho-e-emprego/pt-br/assuntos/cbo/informacoes-gerais) ainda apresenta 2.422 ocupações, 596 famílias, 192 subgrupos e 47 subgrupos principais. Isso diverge dos arquivos do pacote de downloads consultado. Embora a página de downloads tenha uma data de atualização e os nomes dos arquivos usem CBO2002, não foi localizado identificador de edição/revisão que estabeleça a vigência de cada linha para as competências CAT de 2026. Portanto, edição aplicável e correspondência administrativa à CAT continuam por validar; o maior conjunto de códigos não é automaticamente tratado como universo mais vigente.

A página de downloads não apresentou uma licença explícita associada ao pacote. A classificação é publicada para consulta e uso classificatório, mas isso, por si só, não determina autorização de redistribuição do pacote ou de cópias extensas da estrutura. O material bruto não foi incluído no Git. Antes de redistribuir o conteúdo oficial em dimensão pública versionada, recomenda-se obter a condição de uso aplicável junto ao MTE ou identificar termo de licença inequívoco.

## Comparação literal com a dimensão local

Foi lida a tabela `DimCBO.csv` do snapshot dimensional local selecionado pelo manifesto, sem tocar em arquivos do snapshot. O arquivo contém 2.214 linhas de dimensão, incluindo o marcador `000000`. A rotina produziu uma cópia candidata temporária, fora do repositório e do snapshot, e encontrou 2.194 códigos com correspondência exata no arquivo de Ocupação, 19 códigos de seis dígitos sem correspondência e o marcador de ausência `000000`. Não houve código vazio nem malformado nesta dimensão. A cobertura de **linhas de dimensão** por código foi 99,0967%; essa porcentagem não é ponderada por Registros de CAT e não deve ser confundida com a cobertura da fato.

O título de origem foi preservado integralmente. Títulos/hierarquia oficiais foram acrescentados apenas às linhas com código exato. Ausência, marcador `000000`, código inválido e código válido sem correspondência são estados distintos na rotina. Não há correspondência aproximada por texto. A análise não substitui rótulos e não decide que discrepâncias sejam erros da fonte.

O relatório exploratório anterior [ocupações e atividades](fase-4-2-5-ocupacoes.md) registra cobertura ponderada e supressão de células pequenas para o snapshot analisado. A presente rotina contabiliza correspondência da dimensão e não recalcula a reconciliação ponderada da fato; essa validação permanece separada. Nenhum título hierárquico foi adicionado ao modelo semântico.

## Script reproduzível

[`scripts/cat/cbo_enriquecimento.py`](../../scripts/cat/cbo_enriquecimento.py) valida o ZIP oficial, códigos, duplicidade e relações por prefixo. Em modo somente leitura, pode resumir a referência sem receber dados locais:

```powershell
python scripts/cat/cbo_enriquecimento.py --estrutura-cbo <caminho-local-do-ZIP>
```

Após aprovação específica para gerar uma proposta, os parâmetros opcionais leem uma dimensão existente e escrevem uma cópia separada no destino indicado, sem substituir a origem:

```powershell
python scripts/cat/cbo_enriquecimento.py `
  --estrutura-cbo <caminho-local-do-ZIP> `
  --dim-cbo <snapshot-selecionado>/DimCBO.csv `
  --saida-candidato <diretorio-candidato-local>/DimCBO.csv
```

A tabela candidata preserva as colunas e valores existentes e adiciona estado de correspondência, título oficial de ocupação e títulos/códigos hierárquicos. O arquivo deve ficar em área local de candidatos até decisão de versionamento e de licença. O script não lê `FatoCAT`, não altera snapshot, configuração local, modelo ou PBIP e não aplica lógica de enriquecimento à publicação ativa.

## Testes executados

`python -m unittest scripts.cat.cbo_testes -v`: seis testes passaram. Foram cobertos leitura de ZIP sintético, zeros à esquerda, integridade da hierarquia, rejeição de pai inexistente, distinção dos estados, preservação dos rótulos originais sem correspondência aproximada e proteção contra sobrescrita de destino existente. A execução com o ZIP obtido do MTE passou a verificação estrutural e de todos os prefixos hierárquicos. A geração de cópia candidata foi testada em `%TEMP%`; a saída continha as mesmas 2.214 linhas da dimensão de entrada. Nenhuma escrita foi feita no snapshot ativo ou no PBIP.

## Decisões já aplicáveis e pendências

- Aplicável: armazenar códigos CBO como texto; preservar códigos e rótulos de origem; manter `000000` como marcador próprio; usar igualdade exata de códigos; registrar arquivo, hash, data da coleta e esquema; nunca deduplicar registros de CAT para fazer o join.
- Pendente: resolver a divergência de quantidades da página geral e do pacote; obter a versão CBO aplicável aos dados CAT por competência; esclarecer licença/reutilização do pacote; reconciliar a cobertura ponderada com `FatoCAT` e seu recorte exato antes de propor integração no snapshot candidato.
- Não autorizado por este artefato: substituir rótulos, modificar dimensão ativa/contrato dimensional/PBIP, promover a tabela candidata ou usar ocupação como causalidade/exposição/risco.

## Referências oficiais

- [Downloads CBO — MTE](https://www.gov.br/trabalho-e-emprego/pt-br/assuntos/cbo/servicos/downloads/downloads), consultado em 02/12/2026.
- [Informações gerais e estrutura hierárquica — MTE](https://www.gov.br/trabalho-e-emprego/pt-br/assuntos/cbo/informacoes-gerais), consultado em 02/12/2026.
- [Portaria MTP nº 671/2021, compilada — MTE](https://www.gov.br/trabalho-e-emprego/pt-br/assuntos/legislacao/portarias-1/portarias-vigentes-3/PDFPortarian671de8denovembrode2021compilada19.03.2024.pdf), com aprovação da CBO para uso nacional e disponibilização de atualizações.
