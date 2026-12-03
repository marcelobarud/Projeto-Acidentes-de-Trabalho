# Fase 4.2.5 — auditoria CNAE do snapshot local

**Consulta e execução:** 02/12/2026
**Escopo:** auditar a transformação do código CNAE observável na CAT, confrontar a chave local com a referência oficial CNAE 2.0 e oferecer uma tabela candidata reproduzível. A atividade não altera o snapshot, o pipeline ativo, o modelo semântico ou o PBIP.

## Fonte oficial e forma dos códigos

- **IBGE/CONCLA, API CNAE v2, nível de classe:** [`/api/v2/cnae/classes`](https://servicodados.ibge.gov.br/api/v2/cnae/classes); documentação da [API CNAE](https://servicodados.ibge.gov.br/api/docs/CNAE?versao=2) e página da [CNAE no IBGE/CONCLA](https://cnae.ibge.gov.br/classificacoes/por-tema/atividades-economicas/classificacao-nacional-de-atividades-economicas.html).
- O payload consultado contém 673 classes, com IDs de cinco algarismos, descrição de classe e hierarquia seção, divisão e grupo. Exemplo de formato: código local `8610` e classe IBGE `86101`.
- SHA-256 do payload consultado: `79a99d49b0c5a578c50860485970e025762e5e9ea346e486b5e0105266b4c846`.

## Auditoria da transformação

Inspecionei `scripts/cat/transformacao.py` e o contrato [CAT piloto](../dados/contrato-cat-piloto.md). A ingestão lê a coluna de CNAE do empregador, conserva o original em `cnae_codigo_original`, trata somente `0000` como marcador ausente e valida o campo analítico contra quatro algarismos. Não há regra que corte ou remova um quinto dígito. Portanto, a hipótese anterior no relatório exploratório de que o preparo local remove o dígito verificador não está sustentada pelo código: os quatro algarismos já são a forma observada na fonte/piloto. O cruzamento feito aqui compara esse código local exatamente com os quatro primeiros algarismos do ID oficial de cinco algarismos, sem inferir subclasses e sem substituir o valor de origem.

O prefixo de quatro algarismos identificou unicamente uma classe no payload consultado: 673 classes, zero colisões. Essa univocidade só autoriza uma correspondência estrutural à classe CNAE 2.0; não prova a semântica do campo da CAT, sua vigência cadastral, nem que a atividade foi executada no local do evento. O atributo continua sendo CNAE do empregador.

## Reconciliação no snapshot

O snapshot ativo foi verificado com `python scripts/configurar_powerbi.py --verificar` antes da análise. A auditoria leu `DimCNAE.csv` e agregou `FatoCAT.csv` por `cnae_key`; não imprimiu nem exportou linhas de fato.

| Resultado | Chaves na DimCNAE | Registros de CAT | Interpretação |
|---|---:|---:|---|
| Correspondência unívoca por chave de classe | 660 | 602.633 | Código local de quatro algarismos encontra prefixo único de uma classe oficial |
| Sem correspondência | 25 | 322 | Código informado sem prefixo correspondente no payload consultado |
| Ausente | 1 | 21.897 | Chave de ausência, incluindo o marcador de origem tratado pelo contrato |
| **Total** | **686** | **624.852** | Reconciliação aprovada |

A cobertura ponderada por registros com classe correspondente é **96,4441%**. Os 25 códigos residuais não receberam descrição inferida. A categoria de ausência permanece distinta de código sem correspondência.

## Referência candidata e hierarquia

O script [scripts/cat/cnae_referencia.py](../../scripts/cat/cnae_referencia.py) valida o formato do payload, IDs repetidos, unicidade dos prefixos e consistência entre classe, grupo e divisão. Ele pode gravar um crosswalk candidato com a chave e o código local preservados, acrescidos de código/descrição de classe, grupo, divisão, seção, edição, URL e status de correspondência. A ausência e os sem correspondência ficam explicitamente classificados; nenhuma linha de `FatoCAT` é publicada.

Exemplo PowerShell, com o payload e o resultado candidato em `%TEMP%` (fora do Git):

```powershell
$ref = Join-Path $env:TEMP 'cnae-ibge-classes.json'
$saida = Join-Path $env:TEMP 'cnae-crosswalk-candidato.csv'
Invoke-WebRequest 'https://servicodados.ibge.gov.br/api/v2/cnae/classes' -OutFile $ref
$cfg = python scripts/configurar_powerbi.py --verificar | ConvertFrom-Json
$snapshot = Join-Path (Join-Path (Get-Location) 'data/analitica/cat-dimensional') $cfg.snapshot
python scripts/cat/cnae_referencia.py --snapshot $snapshot --referencia-json $ref --saida-csv $saida
```

O CSV é uma referência candidata local, não uma carga incremental conectada ao modelo. Sua promoção exige autorização e decisão de arquitetura sobre versão da referência, armazenamento do crosswalk e atualização das descrições. As chaves e códigos de origem devem permanecer preservados.

## Testes e limites

- `python scripts/cat/cnae_referencia.py --auto-teste`: aprovado para correspondência válida, chave ausente, código sem correspondência, chave local duplicada e colisão de prefixo oficial.
- `python -m py_compile scripts/cat/cnae_referencia.py`: aprovado.
- Execução no snapshot verificado e payload IBGE coletado em 02/12/2026: aprovada; 624.852 registros reconciliados, com resultado 602.633 + 322 + 21.897.
- Não houve alteração de dimensões ou dados ativos, não houve deduplicação, e o mapeamento não foi aplicado ao Power BI.
- A referência é uma coleta pontual; edições ou payloads futuros devem ser baixados e hasheados novamente. Os artefatos brutos e o CSV candidato ficam fora do repositório.

**Recomendação:** manter o crosswalk como artefato candidato somente até a decisão de promoção. Não usar as correspondências como exposição, nexo causal, atividade do estabelecimento de ocorrência ou denominador de taxa sem validação metodológica separada.
