# Modelo dimensional da CAT 2026

`powerbi/CAT 2026.pbip` usa uma estrela de importação independente do projeto de prova de conceito. A publicação dimensional é derivada da composição provisória B. Cada linha da fato representa um registro de CAT publicado, incluindo as repetições residuais.

```mermaid
flowchart LR
  Cal[Calendário] -->|ocorrência ativa| F[Fato CAT]
  Cal -. emissão inativa .-> F
  Ana[Anatomia] --> F
  Tip[Tipo de acidente] --> F
  At[CNAE e CBO] --> F
  Dem[Sexo e faixa etária] --> F
  Les[Natureza e agente] --> F
  Rec[Recurso] --> F
```

| Tabela | Grão e finalidade |
|---|---|
| `FatoCAT` | Uma linha por registro da publicação analítica. Datas e chaves para os recortes. O ordinal de rastreabilidade permanece no CSV. |
| `DimCalendario` | Uma linha por dia. Ano, mês, ano-mês, trimestre e ordenação cronológica. Relação ativa por ocorrência e papel de emissão separado. |
| `DimAnatomia` | Uma linha por combinação anatômica identificada no extrato. Descrição original, grupo, sub-região, classificação e elegibilidade. |
| `DimTipoAcidente`, `DimNaturezaLesao`, `DimAgenteCausador` | Uma linha por categoria publicada ou estado sem dado. |
| `DimCNAE`, `DimCBO` | Uma linha por código textual observado ou estado de qualidade. Hierarquias oficiais ficam condicionadas à validação da referência. |
| `DimSexo`, `DimFaixaEtaria` | Categorias disponíveis, com ausência explícita, sem imputação. |
| `DimRecurso` | Uma linha por recurso da composição. Competência nominal e procedência. |

Os relacionamentos seguem direção única das dimensões para a fato. Datas de ocorrência, datas de emissão e competências nominais permanecem distinguíveis. A geografia cadastral do empregador depende de futura validação. UF de ocorrência, CID-10 e lateralidade ficam fora da importação de apresentação.

## Atualizar em outro computador

Gere ou valide a publicação analítica plana com `python scripts/publicar_cat_2026.py` e a dimensional com `python scripts/publicar_cat_dimensional.py`. Com todas as instâncias do Power BI Desktop fechadas, execute `python scripts/configurar_powerbi.py` na raiz. O comando valida o snapshot e os dez CSVs, fixa a escolha local e ajusta o parâmetro do PBIP. Abra `CAT 2026.pbip` e atualize. `python scripts/configurar_powerbi.py --verificar` confere o parâmetro, a seleção local e o snapshot; pode criar um arquivo operacional de bloqueio, mas não altera o parâmetro nem a seleção.

Na primeira execução, a seleção usa o ponteiro ativo validado. Depois, o nome do snapshot fica em `data/analitica/cat-dimensional/caminho-powerbi.local.json`, ignorado pelo Git, e o valor absoluto fica como alteração local em `expressions.tmdl`, arquivo rastreado. **Não inclua essa alteração local no índice ou nos commits.** Modificações no DAX e nos visuais devem preservar o arquivo de expressões e o seu literal local. Se um checkout substituir o valor, feche o Desktop e reexecute o comando para recuperar a seleção já fixada; o procedimento não é automático. Se o valor atual apontar a outro caminho, a ferramenta recusa trocá-lo silenciosamente.

Ao disponibilizar uma publicação aprovada, valide-a pelo pipeline, feche o Desktop e use `python scripts/configurar_powerbi.py --snapshot snapshot-<identidade>` com o nome efetivo aprovado. A troca é explícita; uma mudança do ponteiro ativo, por si só, não muda o snapshot fixado. Após a troca, reabra e atualize o projeto. O valor vazio versionado mantém o PBIP portável entre máquinas; cada instalação precisa de configuração local inicial.

O parâmetro referencia a pasta imutável da versão. Cada consulta seleciona seu arquivo pelo nome exato e valida o cabeçalho contra o manifesto interno e o esquema do modelo. A DimCalendario usa os limites de ocorrência e emissão no manifesto, completa os anos correspondentes e ordena o nome do mês pelo seu número. O Python valida hashes, contagens e integridade antes de ativar a versão. [Contrato dimensional](contrato-dimensional-cat-2026.md)

O projeto original continua disponível como prova de conceito. A página técnica do novo projeto serve para homologação. As medidas de contagem total, elegíveis e não elegíveis estabelecem a reconciliação inicial para as futuras medidas da silhueta. [Relatório da fase](../relatorios/fases/fase-3-1.md)
