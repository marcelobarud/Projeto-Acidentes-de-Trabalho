# Fase 4.2.5 — snapshot dimensional candidato isolado

**Execução:** 02/12/2026
**Estado:** candidato técnico local, não homologado e não promovido.
**Escopo:** testar a junção dos atributos de referência CBO e CNAE às dimensões do snapshot atualmente configurado, sem alterar a fato, o snapshot ativo, o PBIP ou seu ponteiro.

## Procedimento reproduzível

O script [criar_candidato_425.py](../../scripts/exploratorios/criar_candidato_425.py) valida a configuração local em modo somente leitura, valida o snapshot de origem e cria uma cópia isolada fora do repositório. Por padrão, lê os dois artefatos candidatos no `%TEMP%` e grava em `%TEMP%\cat-fase-4-2-5-candidato`. Para uma nova execução, escolha um diretório de saída ainda inexistente:

```powershell
python scripts/exploratorios/criar_candidato_425.py `
  --cbo "$env:TEMP\fase-4-2-5-cbo\DimCBO.candidato.csv" `
  --cnae "$env:TEMP\cnae-crosswalk-candidato-20261202.csv" `
  --saida "$env:TEMP\cat-fase-4-2-5-candidato-validacao"
```

O script recusa saídas dentro do repositório e diretórios já existentes. Não há opção para ativar ou trocar o snapshot. O candidato contém `manifesto-origem.json` preservado byte a byte e `manifesto-candidato.json`, que identifica expressamente `candidato_nao_homologado`, `promovido: false` e `ponteiro_alterado: false`. Esse manifesto **não é** o manifesto do contrato de produção e não pode ser validado nem publicado como `cat-dimensional-v2`.

## Construção e preservação

- **CBO:** junção exata pela `Chave`; as quatro colunas originais precisam ser idênticas às da referência candidata e permanecem inalteradas. São anexados status de correspondência, títulos e hierarquia oficial. A dimensão resultante tem 2.214 linhas e 14 colunas.
- **CNAE:** junção pela `Chave`, com conferência adicional de `cnae_codigo` contra `codigo_cnae_local`. Chave, rótulo, código e situação de origem permanecem intactos. São anexados classe, grupo, divisão, seção, resultado, edição e URL de referência. A dimensão resultante tem 686 linhas e 15 colunas.
- **FatoCAT e outras dimensões:** copiados sem transformação. A fato mantém SHA-256 `a2c576085fdab7d1f59e055e46e6f89d1cef9c7ae9ffa8e9c996881aa8e91e8c`, 80.818.733 bytes e 624.852 linhas. Os hashes das demais dimensões são gravados no manifesto candidato e conferidos contra os originais durante a execução.
- O script não altera códigos sem correspondência, não remove linhas, não deduplica, não reclassifica e não calcula taxas. Os artefatos de referência são unidos somente às dimensões.

## Reconciliação independente

O snapshot configurado é `snapshot-cc577a9d48b9fb090f0d2e7b`; o hash SHA-256 de seu manifesto de origem é `1130c02da65ef7163ae537eda34409fc5cd3d72da58717c23b3804f8db02d42d`. A cópia preserva 624.852 registros de CAT em `FatoCAT` e a validação encontrou zero chaves órfãs, zero chaves duplicadas e chaves únicas nas nove dimensões.

O recorte de ocorrência de **1º de janeiro a 30 de setembro de 2026**, recalculado diretamente de `FatoCAT.csv` e da elegibilidade em `DimAnatomia.csv`, reconciliou:

| Recorte | Registros de CAT |
|---|---:|
| Total com `data_acidente` entre 01/01 e 30/09/2026 | 624.843 |
| Elegíveis à silhueta | 525.062 |
| Fora da silhueta | 99.781 |

O total físico da fato é nove linhas maior que esse recorte; as nove linhas restantes têm `data_acidente` em 01/10/2026 e ficam fora do filtro de competência definido. Isso explica por que a reconciliação do snapshot completo (624.852) não deve ser confundida com o recorte Jan–Set (624.843). O manifesto também retém os totais publicados do snapshot completo, sem os substituir pelos valores filtrados.

### Cobertura observada dos candidatos

| Dimensão / situação | Chaves | Registros de CAT |
|---|---:|---:|
| CBO — cobertura | Suprimido | >99,8% (faixa) |
| CNAE com correspondência unívoca por chave de classe | 660 | 602.633 |
| CNAE residual agrupado (sem correspondência ou ausente) | 26 | 22.219 |

As situações não alteram o grão nem o número de linhas da fato. O cruzamento CNAE compara o código local de quatro algarismos com o prefixo de quatro algarismos do identificador de classe IBGE; essa chave estrutural não prova atividade efetivamente exercida, vigência cadastral, nexo causal ou exposição. Os códigos e rótulos de origem continuam disponíveis para auditoria.

## Evidências do candidato executado

- SHA-256 do arquivo candidato CBO: `0c0ab278094714c4bcc82944669ac0ecd528a730040d7ed5bfb386f9ac5d417b` (685.945 bytes).
- SHA-256 do crosswalk CNAE: `a2d15e7a5923d274df33c145193be4605479f95cd6143728b6eda1020a347fae` (236.602 bytes).
- SHA-256 da `DimCBO.csv` candidata: `0c0ab278094714c4bcc82944669ac0ecd528a730040d7ed5bfb386f9ac5d417b`.
- SHA-256 da `DimCNAE.csv` candidata: `17f7dfc3ff58ff2efd9f6bc63d15f8a3bb4bb60004f96de9fe0845448d77b69f`.
- Valor conhecido CBO `010105`: “Oficial general da aeronáutica”; o marcador `000000` permanece sem título oficial.
- Valor conhecido CNAE local `0111`: classe IBGE `01113`, “CULTIVO DE CEREAIS”.
- A segunda geração foi concluída em 8,158 s. Os arquivos de dados e o manifesto de origem ocupam 81.782.205 bytes; o diretório total observado, incluindo o manifesto candidato, ocupa 81.788.778 bytes.
- Identidade calculada a partir dos hashes das entradas: `aafaf41ce6c0fe31ad4648c50c1f54638cd9692eefdf93026d248346fd2d7ba4`.

## Testes executados e limites

- `python -m py_compile scripts/exploratorios/criar_candidato_425.py`: aprovado.
- Execução completa do gerador em dois diretórios temporários novos: aprovada; os dois resultados tiveram a mesma identidade candidata, as mesmas chaves e os mesmos hashes de dados.
- Verificação estrutural de todas as dimensões, contagens, unicidade, FKs e igualdade byte a byte dos arquivos não-alvo: aprovada; zero órfãs e nenhuma diferença em `FatoCAT` ou nas outras dimensões.
- Reconciliação independente Jan–Set/2026: aprovada em 624.843 = 525.062 + 99.781.
- `python scripts/configurar_powerbi.py --verificar`, antes e depois da geração: aprovado; o snapshot configurado permaneceu válido.
- O candidato fica fora do Git, em `%TEMP%`. Nenhuma carga incremental conectada, atualização no Power BI, mudança do modelo, promoção ou validação funcional do relatório foi executada.

## Decisão pendente

O artefato permite revisão e análise do enriquecimento, mas não determina o contrato dimensional futuro. Permanecem pendentes a aprovação das fontes/edições e de suas regras de correspondência, a decisão sobre nomes e tipos das novas colunas, a definição de política de atualização incremental e a autorização explícita para eventual promoção. Até essa decisão, manter o candidato isolado e não apontá-lo no PBIP.
