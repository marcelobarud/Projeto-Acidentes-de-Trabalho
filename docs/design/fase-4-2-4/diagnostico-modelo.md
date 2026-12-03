# Diagnóstico técnico do modelo — Fase 4.2.4

Inspeção local em 2 de dezembro de 2026, sem alterar o modelo ou o snapshot. O usuário aprovou a versão salva da Fase 4.2.3; este diagnóstico não reinterpreta esse aceite como teste de todos os casos de erro.

## Datas automáticas

O modelo mantém onze relações principais, incluindo a dimensão explícita `DimCalendario`, e uma relação adicional entre `DimCalendario.Data` e uma tabela oculta automática de datas gerada pelo Desktop. `DimCalendario.Data` declara essa hierarquia como padrão. A busca estrutural não identificou referências diretas à `LocalDateTable` nos visuais. A [Microsoft descreve](https://learn.microsoft.com/en-us/power-bi/transform-model/desktop-auto-date-time) que o recurso cria tabelas e relações ocultas; sua [orientação](https://learn.microsoft.com/en-us/power-bi/guidance/auto-date-time) alerta para custo de tamanho e atualização e favorece dimensão explícita quando apropriada. Inferência: a tabela atende à hierarquia automática; não há prova de efeito nas medidas atuais. Não remover a relação sem testar uso da hierarquia, filtros e atualização em cópia.

## Opções de acesso

`legacyRedirects` e `returnErrorValuesAsNull` foram salvos pelo Desktop e estão no HEAD aprovado. A [especificação Microsoft](https://learn.microsoft.com/en-us/openspecs/sql_server_protocols/ms-ssas-t/60094cd5-1c7e-4353-9299-251bfa838cc6) descreve que o primeiro permite redirecionamentos legados considerados inseguros e o segundo pode representar erros de célula como nulos. Isso constitui risco potencial de diagnóstico, não evidência de erro existente. Antes de mudar, reproduzir em cópia com dados controlados que gerem erros e comparar atualização e medidas; alterações relevantes ao modelo requerem apresentação ao usuário.

## Portabilidade e serialização

O parâmetro `CaminhoPublicacaoCAT` permanece vazio no commit, com valor específico configurado somente localmente. `python scripts/configurar_powerbi.py --verificar` confirmou o snapshot local e 624.852 registros. Em novo checkout, configure o caminho com o helper conforme a documentação da Fase 3.2.1 antes da atualização; o commit sanitizado não foi reaberto pelo Codex no Desktop. As demais diferenças locais TMDL observadas nesta fase são linhas finais de serialização; preservá-las. A documentação do [projeto PBIP](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-overview) recomenda cautela ao editar externamente.

Nenhuma alteração foi feita em relações, opções, consultas ou modelo. Antes de aplicar qualquer proposta, documentar resultados e obter direcionamento para efeitos relevantes.
