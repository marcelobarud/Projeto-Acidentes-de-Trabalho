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

Gere ou valide a publicação analítica plana com `python scripts/publicar_cat_2026.py`. Execute `python scripts/publicar_cat_dimensional.py` e copie o caminho indicado no campo `snapshot_ativo`. Abra `CAT 2026.pbip` no Power BI Desktop, escolha **Transformar dados > Editar parâmetros**, atribua esse caminho absoluto a `CaminhoPublicacaoCAT` e atualize. Repita a configuração quando o publicador apontar para outro snapshot. O valor vazio no repositório sinaliza que a instalação local precisa de configuração.

O parâmetro referencia a pasta imutável da versão. Cada consulta seleciona seu arquivo pelo nome exato e valida o cabeçalho contra o manifesto interno e o esquema do modelo. A DimCalendario usa os limites de ocorrência e emissão no manifesto, completa os anos correspondentes e ordena o nome do mês pelo seu número. O Python valida hashes, contagens e integridade antes de ativar a versão. [Contrato dimensional](contrato-dimensional-cat-2026.md)

O projeto original continua disponível como prova de conceito. A página técnica do novo projeto serve para homologação. As medidas de contagem total, elegíveis e não elegíveis estabelecem a reconciliação inicial para as futuras medidas da silhueta. [Relatório da fase](../relatorios/fases/fase-3-1.md)
