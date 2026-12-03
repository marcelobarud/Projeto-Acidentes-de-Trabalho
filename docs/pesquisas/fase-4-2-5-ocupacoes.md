# Fase 4.2.5 — pesquisa de CBO e CNAE no snapshot local

**Consulta realizada em:** 2026-12-02
**Escopo:** comparação exploratória das dimensões de ocupação (CBO) e atividade econômica (CNAE) do snapshot dimensional local com classificações oficiais. Não houve alteração de dados, pipeline, modelo semântico ou PBIP. Os arquivos-fonte obtidos foram temporários e ficaram fora do repositório.

## Fontes oficiais e evidências

| Instituição e recurso | Edição / granularidade | Disponibilidade e evidência observada | URL e consulta |
|---|---|---|---|
| Ministério do Trabalho e Emprego (MTE), **CBO2002 — Ocupação (CSV)** | CBO 2002, código e título da ocupação. O portal lista separadamente Família, Grande Grupo, Perfil Ocupacional, Sinônimo, Subgrupo Principal e Subgrupo. | O portal lista o CSV de 106 KB e informa atualização da página em 06/06/2025. O download foi obtido em 02/12/2026: 108.256 bytes, delimitador `;`, duas colunas (`CODIGO`, `TITULO`), 2.694 códigos distintos. SHA-256: `AD6D51D5D139125B15EA746464B2A39FA832AE295CDB6AA63DC7EDDF2D2BED00`. | [Downloads CBO do MTE](https://www.gov.br/trabalho-e-emprego/pt-br/assuntos/cbo/servicos/downloads/downloads) — consultado em 02/12/2026. |
| Instituto Brasileiro de Geografia e Estatística (IBGE), **API CNAE v2 — classes** | CNAE 2.0, nível de classe. O recurso retornou identificador e descrição, além da hierarquia. | Resposta JSON obtida em 02/12/2026: 758.607 bytes e 673 classes; cada identificador tem quatro dígitos de classe e dígito verificador. SHA-256 da resposta: `79A99D49B0C5A578C50860485970E025762E5E9EA346E486B5E0105266B4C846`. | [Endpoint oficial de classes CNAE](https://servicodados.ibge.gov.br/api/v2/cnae/classes) e [documentação da API](https://servicodados.ibge.gov.br/api/docs/CNAE?versao=2) — consultados em 02/12/2026. A [página da CONCLA sobre a CNAE 2.0](https://cnae.ibge.gov.br/classificacoes/por-tema/atividades-economicas/classificacao-nacional-de-atividades-economicas.html) identifica o IBGE como gestor e descreve sua adoção estatística e administrativa. |

O MTE descreve a CBO como classificação para nomear e codificar ocupações e esclarece que ela não regulamenta profissões. A estrutura é atualizável; portanto, o arquivo e seu hash devem ser registrados em qualquer futura atualização de referência. A página consultada lista a estrutura CBO2002 e arquivos auxiliares, mas o CSV de ocupações usado aqui contém apenas código e título, não os perfis descritivos completos. [Informações gerais da CBO — MTE](https://www.gov.br/trabalho-e-emprego/pt-br/assuntos/cbo/informacoes-gerais)

A CNAE 2.0 é uma classificação hierárquica; a CNAE-Subclasses é um desdobramento distinto. A comparação abaixo ficou no nível de classe, compatível com os códigos de quatro dígitos observados na dimensão local. Não foi usada correspondência textual aproximada.

## Observações da comparação local

O script exploratório leu somente as dimensões e agregou `FatoCAT` por chave de classificação; nenhuma linha individual foi exibida nem exportada. O snapshot validado por `python scripts/configurar_powerbi.py --verificar` foi o snapshot dimensional local ativo, com 624.852 registros. Os resultados são de correspondência entre códigos e não implicam revisão ou correção dos códigos de origem.

### CBO

- A dimensão contém 2.213 códigos CBO informados, todos com seis dígitos. A correspondência literal supera 99% dos códigos observados.
- A cobertura literal fica acima de 99,8% em registros no snapshot e em cada competência inspecionada. As categorias sem correspondência, inclusive marcador técnico, são agrupadas. As contagens exatas de cobertura CBO não são reproduzidas neste relatório para impedir que o complemento ao total, junto a divulgações anteriores de subgrupos, revele célula inferior ao limiar 20.
- A cobertura é alta para uso exploratório de código e título. A lacuna residual precisa ser classificada antes de qualquer substituição de rótulos ou publicação: pode envolver código não presente na edição obtida, ausência/inconsistência no registro ou convenção particular da fonte. A causa ainda não foi determinada.
- **Divergência de cobertura da referência:** a página geral do MTE descreve 2.422 ocupações, enquanto o CSV disponibilizado na página de downloads contém 2.694 códigos distintos. A diferença entre o texto descritivo e o arquivo precisa ser resolvida com o MTE ou com a documentação técnica do arquivo antes de caracterizar a lista como universo completo ou atual de ocupações. O teste usa os códigos literalmente presentes no CSV, sem classificar sua vigência.
- **Duplicidade:** o CSV oficial não contém códigos repetidos nem títulos divergentes por código; a dimensão local tampouco repete códigos. Foram testadas as chaves, não semelhanças de títulos.

Exemplos de correspondências CBO literal, com contagens agregadas acima do limiar de divulgação (20 registros):

| Código | Título oficial CBO | Registros de CAT |
|---|---|---:|
| 322205 | Técnico de enfermagem | 39.898 |
| 784205 | Alimentador de linha de produção | 38.955 |
| 514320 | Faxineiro | 28.359 |

### CNAE

- A dimensão contém 685 códigos informados de quatro dígitos e uma categoria de ausência. Nenhum código local coincide literalmente com o identificador de cinco dígitos da API, porque o local não carrega o dígito verificador.
- Aplicando apenas a transformação estrutural compatível com o formato oficial — comparar os quatro dígitos locais ao prefixo de classe da CNAE —, 660 códigos informados encontraram exatamente uma classe oficial. Os 673 identificadores da API têm prefixos de quatro dígitos únicos; não houve colisões nessa chave reduzida.
- As 660 correspondências cobrem 602.633 registros (96,44% de todo o snapshot). Os 25 códigos informados sem correspondência cobrem 322 registros (0,05%). A categoria `Ausente` cobre 21.897 registros (3,50%).
- O mapeamento é uma equivalência de formato para o nível de classe, não valida a semântica de cada informação fornecida na CAT. Os 25 códigos residuais e a categoria ausente continuam sem descrição oficial associada nesta análise.

Exemplos de correspondência CNAE por prefixo único, também acima do limiar de divulgação:

| Código local | Classe IBGE | Descrição oficial | Registros de CAT |
|---|---|---|---:|
| 8610 | 86101 | Atividades de atendimento hospitalar | 56.402 |
| 4711 | 47113 | Comércio varejista de mercadorias em geral, com predominância de produtos alimentícios — hipermercados e supermercados | 25.419 |
| 4930 | 49302 | Transporte rodoviário de carga | 17.814 |

### Cobertura por competência nominal

As contagens são agregadas por arquivo/competência de origem. O limiar mínimo de divulgação é 20; nenhuma das células abaixo fica abaixo dele. Não houve disponibilização de percentuais que permitissem deduzir grupos suprimidos.

| Competência | Cobertura CBO | CNAE mapeado | CNAE sem correspondência | CNAE ausente |
|---|---:|---:|---:|---:|
| 2026-01 | >99,8% | 51.706 | 26 | 1.863 |
| 2026-02 | >99,8% | 63.170 | 39 | 2.413 |
| 2026-03 | >99,8% | 69.495 | 39 | 2.487 |
| 2026-04 | >99,8% | 71.823 | 28 | 2.512 |
| 2026-05 | >99,8% | 206.513 | 104 | 7.432 |
| 2026-08 | >99,8% | 65.076 | 38 | 2.469 |
| 2026-09 | >99,8% | 74.850 | 48 | 2.721 |

## Hipóteses, recomendações e limites

**Hipótese a verificar:** os códigos locais CNAE de quatro dígitos são o corpo da chave de classe CNAE 2.0, com o dígito verificador removido pela preparação atual. O encaixe estrutural foi unívoco para 660 códigos, mas a regra de preparação que originou os valores não foi alterada nem auditada nesta pesquisa.

**Recomendação:** em uma etapa autorizada de enriquecimento, testar uma tabela de referência versionada e documentar, por dimensão, a chave local, o código oficial, título/descrição, edição, data da coleta, hash, regra de normalização e motivo das não correspondências. Preservar o código e rótulo originais, incluir categoria explícita para códigos sem match e validar novamente a cobertura ponderada por registros antes de conectar a referência ao modelo. Não combinar nem inferir uma relação CBO↔CNAE: as classificações descrevem eixos analíticos diferentes, e nenhum cruzamento entre elas foi pesquisado ou encontrado nesta atividade.

**Estimativa exploratória de armazenamento:** acrescentar os títulos oficiais aos registros da dimensão CBO elevaria o CSV UTF-8 reserializado de 88.623 bytes para aproximadamente 161.445 bytes (+72.822 bytes, ou +82,17%). É uma estimativa de armazenamento bruto da dimensão exportada, não do tamanho comprimido VertiPaq, do PBIP/PBIX ou do consumo de memória. Para a CNAE, não foi estimado incremento equivalente, pois a dimensão atual armazena códigos de classe em quatro dígitos e a integração exigiria decidir primeiro se o dígito verificador oficial será guardado como coluna nova ou apenas usado na tabela de correspondência.

**Limitações:** o resultado representa um único snapshot local e a edição da referência coletada na data indicada. A pesquisa não valida as regras administrativas usadas no preenchimento de CBO/CNAE na fonte CAT, não determina por que códigos residuais divergem, não verifica notas explicativas ou sinônimos ocupacionais, não estima exposição/risco e não autoriza alterar dimensões, descrições ou indicadores de produção. Os hashes identificam os arquivos coletados, mas os artefatos brutos não foram incorporados ao Git.

## Verificações realizadas

- Snapshot local: validação concluída com `scripts/configurar_powerbi.py --verificar`; 624.852 registros.
- CBO: leitura do CSV oficial e teste de igualdade exata de códigos de seis dígitos; contagem de correspondências e peso por registros a partir de chaves agregadas.
- CNAE: leitura da resposta oficial da API e verificação de que cada prefixo de quatro dígitos identifica exatamente uma das 673 classes; contagem de correspondências e peso por registros.
- Reprodutibilidade: `python scripts/exploratorios/analisar_cobertura_classificacoes.py --snapshot <pasta-do-snapshot> --cbo-csv <CBO2002-Ocupacao.csv> --cnae-json <resposta-IBGE-classes.json> --limiar 20`. O script lê os arquivos em modo somente leitura. Para CBO, retorna somente uma faixa de cobertura global e por competência; não imprime totais ou complementos que possam reconstruir contagens suprimidas. Para CNAE, aplica supressão primária e complementar abaixo do limiar. Exemplos também exigem pelo menos 20 registros.
- Duplicidade e dimensão: nenhuma repetição de código foi encontrada na CBO oficial ou na dimensão local; não houve título divergente em código repetido. A dimensão permaneceu inalterada.
- Estimativa de armazenamento: tamanho bruto do CSV atual versus uma reserialização exploratória da dimensão com coluna de título oficial; não houve escrita no snapshot.
- Integridade do trabalho: nenhum arquivo do pipeline, dado, modelo semântico, visual ou configuração local foi alterado por esta pesquisa.
