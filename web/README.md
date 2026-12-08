# Dashboard Web local · CAT 2026

**Estado** versão Web definitiva homologada manualmente pelo usuário em 08/12/2026. Desenvolvimento encerrado na Fase 6.3.

O dashboard Web compartilha a publicação dimensional v3 e a metodologia com o Power BI homologado no commit `a2c9f9c3ae12e1b82ee1e5437060a88a7e3f66e7`. A rota principal abre a interface CAT 2026 com Visão geral, Observatório, Análises e Metodologia.

## Executar no Windows

Requisitos verificados no equipamento: Python 3.13, Node.js 24 e npm 11. Execute no PowerShell, a partir da raiz do repositório.

```powershell
Set-Location web
python -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements.txt
npm.cmd ci
npm.cmd run build
.venv/Scripts/python.exe -m backend.main
```

Abra [o dashboard local](http://127.0.0.1:8766). Se a porta estiver em uso, inicie o servidor com `--port 8767` e abra [a porta alternativa](http://127.0.0.1:8767). Use Ctrl+C para encerrar. Depois da preparação inicial, basta reiniciar o processo Python. No desenvolvimento, `npm.cmd run dev` usa outra porta local e encaminha a API à porta 8766.

O caminho padrão é o snapshot v3 homologado sob `data/analitica/cat-dimensional/`. Se a publicação estiver em outra pasta, defina `$env:CAT_SNAPSHOT_DIR` com o caminho absoluto da pasta que contém `manifesto.json`, antes de iniciar o servidor. A API valida o manifesto e os CSVs ao abrir e serve o frontend e os agregados na mesma origem local.

## Testes

Execute em `web/`:

```powershell
.venv/Scripts/python.exe -m unittest discover -s tests -p 'test_*.py' -v
npm.cmd run build
npm.cmd run test:browser
node tests/quality.mjs
npm.cmd run benchmark
```

Os testes de navegador usam o Microsoft Edge instalado e o servidor já aberto. Para a porta alternativa, ajuste `$env:CAT_WEB_PORT = '8767'`. O roteiro de qualidade cobre as quatro páginas em cinco resoluções e grava capturas em `.local/fase-6-3/`. O benchmark abre processos próprios em portas efêmeras para medir a inicialização do backend, a primeira consulta, filtros e memória. Se o Edge estiver instalado em um caminho diferente, use `CAT_EDGE_PATH`.

## Documentação

- [Inventário definitivo, verificações e protocolo de medição da Fase 6.3](../docs/relatorios/fases/fase-6-3.md)
- [Acervo reutilizável e proveniência da Fase 6.4](../docs/relatorios/fases/fase-6-4.md)
- [Consolidação e checkpoint de recuperação da Fase 6.2.3](../docs/relatorios/fases/fase-6-2-3.md)
- [Sistema visual da Fase 6.2.2](../docs/relatorios/fases/fase-6-2-2.md)
- [Histórico do laboratório da Fase 6.2.1](../docs/relatorios/fases/fase-6-2-1.md)
- [Estrutura, testes e medições da Fase 6.1](../docs/relatorios/fases/fase-6-1.md)

- [Arquitetura, inventário de recursos e acesso aos dados](arquitetura.md)
- [Equivalência analítica e classificação das 69 medidas DAX](equivalencia-analitica.md)
- [Referências visuais e princípios de UI/UX](direcao-visual.md)
- [Protocolo de avaliação comparativa](avaliacao-comparativa.md)
- [Relatório da Fase 6.0](../docs/relatorios/fases/fase-6-0.md) · [Plano diretor](../docs/governanca/plano-diretor-visual.md)

## Roadmap proposto

| Fase | Entrega e evidência de aceite |
|---|---|
| **6.0 · Planejamento** | Inventários, proposta, equivalência, protocolo de comparação e decisões submetidas ao usuário. |
| **6.1 · Fundação e recorte funcional** | Fundação analítica preservada. Interface de referência recuperável no checkpoint da Fase 6.2.3. |
| **6.2 · Dashboard integrado e homologação Web** | Completar a experiência aprovada, incluindo geografia cadastral, temporalidade, rankings e metodologia. Homologar as regras expostas, regressões de interação, operação local, legibilidade, teclado e movimento reduzido. Registrar recursos analíticos preparados e recursos efetivamente expostos. |
| **6.2.1 · Exploração criativa** | Propostas editorial, modular e observatório preservadas no checkpoint. |
| **6.2.2 · Proposta integrada** | Direção visual B+C aprovada, com seis análises conectadas ao snapshot. |
| **6.2.3 · Metodologia e consolidação** | A interface premium foi promovida à rota principal. O endereço `/premium/` redireciona no servidor local FastAPI, preservando a escolha de página. |
| **6.3 · Homologação Web** | Aceite manual reportado pelo usuário e desenvolvimento encerrado. As evidências analíticas, funcionais, visuais e de desempenho estão no relatório da fase. |
| **6.4 · Destilação de conhecimento** | Receitas, amostras e capturas em acervo externo a partir da versão homologada. |
| **7 · Comparação** | Executar o protocolo nos dois produtos, reconciliar resultados e publicar internamente os dados agregados do estudo, as condições e as limitações. |
| **8 · Portfólio e LinkedIn** | Definir narrativa, formato, créditos e materiais compartilháveis a partir da evidência da Fase 7. Submeter qualquer publicação a autorização própria. |

## Decisões para aprovação

As decisões abaixo registram o checkpoint da Fase 6.0. A arquitetura foi aprovada na Fase 6.1 e a direção visual premium na Fase 6.2.2. O estado atual consta no relatório de consolidação.

1. Adotar React, TypeScript, Vite, CSS, ECharts e SVG, com FastAPI e DuckDB nativo locais. Autorizar a Fase 6.1 como incremento próprio.
2. Priorizar total, anatomia, filtros de período/tipo/CNAE/CBO e um ranking de resposta cruzada no primeiro recorte. Confirmar a distribuição dos demais assuntos entre telas depois do primeiro fluxo funcional.
3. Confirmar seleção compartilhada entre áreas analíticas, destaque no visual de origem, filtro nos destinos acordados e área de metodologia com contexto fixo. Aprovar a política de seleção mapa/ranking e a indicação explícita dos dois denominadores anatômicos.
4. Confirmar reaproveitamento dos contornos anatômicos com proveniência verificada e derivação de uma malha Web do IBGE. Manter as referências externas como inspiração até decidir sobre qualquer incorporação licenciada.
5. Confirmar o protocolo comparativo e, na Fase 6.1, definir os limites de latência e memória com base nas primeiras medições no Windows de 16 GB.
