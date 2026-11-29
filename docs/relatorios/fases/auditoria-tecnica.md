# Auditoria técnica do protótipo e da extração

**Data de verificação:** 29/11/2026. **Referência inicial:** `cc22507`. Os resultados descritos nesta página são evidências locais ou oficiais, e as melhorias listadas são recomendações.

## Diagnóstico inicial

A branch `main` estava alinhada a `origin/main`, com dois commits e sem alterações pendentes. Não foram localizados `AGENTS.md` no repositório ou nos diretórios-pai consultados, nem configurações de agentes versionadas. O diretório residual `mockup/` estava vazio e fora do índice Git.

| Artefato | Estado inicial e papel |
|---|---|
| [README](../../../README.md) e [projeto.md](../../projeto.md) | Instruções para abrir o PBIP, fontes, regras de contagem e decisões. O pipeline mensal, a unidade de evento e o modelo dimensional eram pendências. |
| [Extrator AEPS](../../../scripts/extrair_aeps.py) | Baixa e transforma a tabela 31.11. A implementação atende à amostra nacional do protótipo. |
| [CSV](../../../data/aeps_2025_partes_corpo.csv) e [JSON](../../../data/aeps_2025_partes_corpo.json) | Mesmas 135 linhas agregadas, em representação tabular e estruturada. O JSON guarda também URL, condição preliminar e totais com e sem CAT. |
| [Gerador PBIP](../../../scripts/gerar_projeto_powerbi.py) e [geometria](../../../powerbi/silhueta.json) | Gerador determinístico e caminhos vetoriais reutilizáveis. O CSV é incorporado à partição M pelo gerador. |
| [PBIP](../../../powerbi/Acidentes%20de%20Trabalho.pbip) | Atalho com referência relativa ao relatório. As definições PBIR e TMDL são texto versionável. O tema-base tem licença própria, e os caches `.pbi/` são locais. |

## Auditoria do Power BI

O modelo semântico tem uma tabela Import, `Acidentes`, compatibilidade 1601 e cultura `pt-BR`. Não há relacionamentos ou dimensões. O grão é **ano × categoria publicada de parte do corpo × motivo**, no universo nacional com CAT registrada. As sete colunas são ano, identificador da região, região, parte do corpo, motivo, quantidade e sinalizador de presença na silhueta. Existem 45 categorias, três motivos e 17 grupos anatômicos. O único Power Query é uma partição M tipada com `#table`, gerada do CSV e sem conexão de rede no modelo. Em um clone, o Desktop precisa processá-la com **Início → Atualizar**.

| Medida DAX | Cálculo e contexto atual |
|---|---|
| `Com CAT registrada` | Soma de `Quantidade`. Conta ocorrências agregadas da tabela oficial conforme o filtro de motivo. |
| `Na figura` | Soma com o sinalizador anatômico verdadeiro. |
| `Fora da figura` | Soma com o sinalizador falso. Mantém ocorrências como partes múltiplas genéricas, sistemas e categorias sem parte específica. |
| `% do recorte` | Numerador no contexto da célula dividido pelo total com CAT após remover filtros de ID da região, região, parte e indicador de figura. Motivo e ano permanecem. Ao migrar para dimensões, a mesma regra precisará remover os filtros das dimensões pertinentes. Validar também quando houver filtros simultâneos na mesma tabela, por causa das combinações que o motor pode reduzir a valores existentes. |

A especificação Vega recebe a chave e o nome da região e as medidas de volume e percentual. Onze IDs têm contorno. Os nove grupos comuns às vistas usam uma geometria compartilhada. Tórax e abdome aparecem na frente, e dorso e coluna aparecem atrás. O espelhamento desenha lados simétricos para a mesma chave de região. A seleção em Deneb filtra a tabela nativa e os três cartões têm `NoFilter` explícito para a origem Deneb. O seletor nativo de motivo atua sobre os indicadores, a silhueta e a tabela. A escala raiz quadrada é recalculada pelo máximo das regiões visíveis no recorte. A intensidade de duas vistas de motivos distintos só é comparável com uma escala comum.

| Recorte AEPS 2025 | Com CAT | Na figura | Fora da figura | Mãos e dedos |
|---|---:|---:|---:|---:|
| Todos | 829.297 | 703.734 | 125.563 | 236.168 |
| Típico | 597.680 | 541.743 | 55.937 | 220.611 |
| Trajeto | 209.158 | 151.594 | 57.564 | 14.697 |
| Doença do trabalho | 22.459 | 10.397 | 12.062 | 860 |

Em todos os motivos, 15,14% ficam fora da figura. Os 108.691 acidentes sem CAT do anuário estão fora de todo o universo carregado e, portanto, fora do cartão “Fora da figura”. [AEPS 2025, tabela 31.11](https://www.gov.br/previdencia/pt-br/assuntos/previdencia-social/arquivos/copy_of_aeps-2025/secao-iv-2013-acidentes-do-trabalho/capitulo-31-acidentes-do-trabalho/31-11-quantidade-de-acidentes-do-trabalho-por-situacao-do-registro-e-motivo-segundo-a-parte-do-corpo-atingida-2013-2019)

**Reaproveitamento recomendado.** Manter o PBIP, a geometria, o conceito de seleção por ID, os controles da página e as verificações de contagem. Para produção, revisar acessibilidade e escala comparável, testar ausência de dados e categorias desconhecidas e preservar uma chave de região estável. O `autosize: none` usa um canvas Vega fixo. A disponibilidade do Deneb depende do AppSource e das políticas do ambiente que abre o relatório. A escala, o funcionamento por teclado e a apresentação em dispositivos menores exigem validação específica. O gerador interpreta caminhos SVG absolutos com pares de coordenadas inteiras e, ao ser executado, pode sobrescrever edições manuais nos arquivos que emite. Definir uma fonte de verdade antes de adotar edição externa e manual simultâneas. [Estrutura PBIP/PBIR](https://learn.microsoft.com/power-bi/developer/projects/projects-report) · [Guia PBIR do Deneb](https://deneb.guide/docs/pbir-guide)

## Auditoria da extração Python

| Aspecto | Evidência e avaliação |
|---|---|
| Origem e dependências | `urllib.request`, `HTMLParser`, `csv`, `json` e outros módulos da biblioteca padrão. `zip(..., strict=True)` requer Python 3.10+. Única URL fixa, uma requisição com timeout de 30 segundos e decodificação UTF-8 fixa. |
| Extração | Percorre todas as tags `tr` e seleciona linhas com sete células e seis colunas numéricas ou marcador `-`. Confere a primeira linha `Total`. O seletor depende do formato da página, pois não localiza a tabela pelo título ou cabeçalho. |
| Transformação | Remove separador de milhar e interpreta `-` como zero nesta publicação. Conserva o rótulo publicado após normalizar espaços, aplica correspondência por descrição e prefixo e transforma os três motivos em linhas. Quando `Ignorado` tem zero com CAT, exclui essa categoria do detalhe e mantém a contagem sem CAT nos metadados. |
| Validações | Reconciliou seis colunas com o total oficial, mais as identidades `total = com CAT + sem CAT` e `com CAT = soma dos motivos` em cada parte. Rejeita categoria inédita. Não checa unicidade das categorias, ano e títulos do cabeçalho ou completude dos conjuntos de categorias separadamente. |
| Saídas | CSV UTF-8 sem BOM, delimitado por vírgula e com cabeçalho. JSON UTF-8 com texto não escapado, esquema implícito e URL. As gravações são sequenciais sem troca atômica do par. Há risco de uma falha deixar CSV e JSON de coletas diferentes. |
| Erros e rastreabilidade | Exceções interrompem a execução. Ausência de retry, arquivo bruto, horário da coleta, checksum, versão do layout e registro por execução. Duas execuções contra uma tabela revisada podem produzir totais distintos sob o mesmo nome. |
| Incremental | Adequado a uma tabela HTML nacional anual. A fonte mensal CAT publica arquivos e requer descoberta de recursos, leitura de ZIP/CSV, controle por recurso e versão do conteúdo. A validação de totais, o controle de tipos e a preservação da descrição podem inspirar a carga mensal. |

**Melhorias recomendadas.** Fixar o recorte por edição e cabeçalho, guardar bruto e manifesto fora do Git, explicitar semântica de hífens e zeros, testar linhas truncadas ou repetidas e publicar saídas validadas de forma atômica. Registrar a versão do mapa anatômico junto ao dado. A arquitetura mensal proposta está detalhada na [proposta de arquitetura](../../arquitetura/pipeline-e-modelagem.md).

## Validações da fase

- **Extração e geração.** Em cópia isolada no TEMP, ambos os scripts compilaram e executaram com Python 3.13.15. A tabela oficial estava acessível e a extração produziu 135 linhas. Os 27 arquivos comparados permaneceram iguais após normalização das quebras de linha. CSV e JSON foram reconciliados linha a linha.
- **Estrutural.** Dezenove arquivos com declaração de esquema passaram pela validação contra as definições oficiais da Microsoft. A verificação de esquema cobre a estrutura do arquivo, enquanto a carga no Desktop é a evidência de processamento do modelo M e DAX.
- **Funcional no Desktop.** O Power BI Desktop 2.160.1151.0 carregou o projeto isolado e, após atualização local, mostrou 829.297 com CAT, 703.734 na figura e 125.563 fora. A seleção de “Mãos e dedos” filtrou a tabela para 236.168, com 28,5% do recorte, e manteve os cartões. Com o motivo “Trajeto”, os cartões passaram a 209.158, 151.594 e 57.564, enquanto o detalhe da região mostrou 14.697 e 7,0%. A seleção atenuou as demais regiões nas duas vistas. Serviço, dispositivos móveis, teclado e múltiplas regiões simultâneas ficaram fora do teste funcional.
