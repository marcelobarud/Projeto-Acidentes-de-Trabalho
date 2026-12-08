# Exportação documental por commit

## Fonte e destino

Após cada commit local, `docs/Ultimos_Documentos/` e `docs/Ultimos_Documentos.zip` acompanham exclusivamente o **HEAD** da branch em uso. O ZIP espelha os arquivos da pasta com os mesmos caminhos internos. Ambos são ignorados pelo Git e ficam fora da seleção de documentos.

O exportador compara o HEAD com o primeiro pai. Em um commit inicial, a referência é uma árvore vazia. Em cada execução, usa os blobs do próprio HEAD para copiar integralmente documentos novos, modificados ou renomeados, com seus caminhos relativos. Uma exclusão aparece só no manifesto. Uma renomeação que sai do escopo registra a origem e o destino, além da remoção do documento da cópia. A detecção de renomeações segue a similaridade do Git, que pode reportar uma renomeação com reescrita extensa como adição e exclusão.

O escopo automático inclui Markdown, reStructuredText e AsciiDoc na raiz, arquivos institucionais da raiz reconhecidos pelo nome, e extensões documentais sob `docs/` (Markdown, texto, PDF, Word, ODT e PPTX). Pastas e nomes comuns de brutos, credenciais e temporários ficam de fora. A lista de extensão é explícita: código, bases, arquivos internos do PBIP e ZIPs ficam fora mesmo quando o commit os inclui. Revise os documentos e o manifesto antes de compartilhar. A classificação de caminhos do script não identifica informações pessoais ou segredos no conteúdo.

As únicas imagens admitidas são as capturas documentais produzidas neste projeto nos caminhos exatos `docs/design/capturas/proposta-a.png`, `docs/design/capturas/proposta-b.png`, `docs/design/capturas/proposta-c.png`, `docs/design/capturas/refinamento-a.png`, `docs/design/capturas/refinamento-b.png`, `docs/design/capturas/refinamento-c.png`, `docs/design/capturas/refinamento-a-detalhe.png`, `docs/design/capturas/refinamento-b-detalhe.png` e `docs/design/capturas/refinamento-c-detalhe.png`. A autorização não se estende a outras imagens, nem às referências de terceiros em `docs/design/referencias/`. Inspecione cada captura antes de versionar ou exportar, inclusive quanto a dados pessoais e conteúdo de terceiros. A exportação continua usando os blobs do HEAD.

Também são autorizados, exclusivamente pelos caminhos exatos, a captura `docs/design/capturas/consolidada.png` e os recursos próprios `docs/design/consolidacao/fundo-comum.svg`, `docs/design/consolidacao/fundo-comum.png` e `docs/design/consolidacao/icones.svg`. Revise esses arquivos antes de versionar: referências externas, outras imagens e recursos incorporados em PBIP continuam fora da exportação.

As capturas complementares autorizadas são apenas `docs/design/capturas/consolidada-menu.png` e `docs/design/capturas/consolidada-filtros.png`, sujeitas à mesma revisão de conteúdo e extraídas exclusivamente do HEAD.

Para evidências do menu lateral funcional, também são autorizadas exclusivamente as capturas `docs/design/capturas/menu-recolhido.png`, `docs/design/capturas/menu-expandido.png` e `docs/design/capturas/menu-navegacao.png`. A autorização se limita a esses três caminhos literais; imagens de outros nomes ou locais permanecem fora da exportação.

Para evidências da página consolidada `Visão geral`, também são autorizadas exclusivamente as capturas `docs/design/capturas/visao-geral-recolhido.png` e `docs/design/capturas/visao-geral-expandido.png`. São os únicos novos caminhos autorizados por esta inclusão; preserve as capturas históricas anteriores sem substituí-las. As imagens só entram na exportação a partir dos blobs do HEAD.

Para evidências da Fase 4.2.2, também são autorizadas exclusivamente `docs/design/capturas/fase-4-2-2-pagina.png`, `docs/design/capturas/fase-4-2-2-filtro.png`, `docs/design/capturas/fase-4-2-2-detalhes.png` e `docs/design/capturas/fase-4-2-2-cartoes.png`. A autorização não inclui capturas ou arquivos brutos do Performance Analyzer; seus dados operacionais permanecem fora do conjunto exportável.

Os caminhos estruturados autorizados são `docs/dados/inventario-cat.json`, `docs/dados/amostras-cat.json`, `docs/dados/qualidade-cat-piloto.json` e `docs/dados/qualidade-cat-2026.json`. São metadados públicos e estatísticas agregadas, revisados para compartilhamento. O resumo de 2026 usa a opção `--resumo-publicavel` da auditoria, com supressão de cruzamentos raros. Os arquivos autorizados entram quando adicionados, modificados ou renomeados no último commit. Relatórios operacionais em `data/qualidade/`, outros JSONs, CSVs, dados tratados e microdados ficam fora do escopo.

`docs/dados/cenarios-cat-2026.json` também está na lista de permissão. Contém os totais simulados, as distribuições agregadas e a evidência de rastreabilidade por arquivo, sem chaves de linha ou fingerprints individuais.

A documentação de planejamento da versão Web é exportável pelos caminhos exatos `web/README.md`, `web/arquitetura.md`, `web/avaliacao-comparativa.md`, `web/direcao-visual.md` e `web/equivalencia-analitica.md`. A seleção depende das mudanças no HEAD. Os demais arquivos sob `web/` seguem fora da exportação automática, incluindo futuras dependências, configuração, código, builds e dados.

## Executar e conferir

Com Git e Python disponíveis no Windows, execute na raiz após cada commit:

```powershell
python scripts/exportar_documentos.py
Get-Content -LiteralPath 'docs/Ultimos_Documentos/COMMIT.md'
git status --short --branch
```

Confira o hash de `git rev-parse HEAD` no manifesto e a relação de documentos. O manifesto informa projeto, branch, HEAD, primeiro pai, data e mensagem do commit, listas por tipo de alteração, contagem exportada e data de exportação em UTC. Um commit sem mudanças documentais produz apenas `COMMIT.md` na pasta e no ZIP. Uma repetição com a mesma branch, HEAD e conteúdo conserva o par e a data da exportação anterior.

O script valida a raiz Git e os dois destinos fixos. Recusa colisões de caminhos no Windows, conteúdo rastreado nos destinos, links, junctions e artefatos existentes sem manifesto reconhecido. Um bloqueio local serializa as execuções. O script prepara a pasta e o ZIP separadamente e verifica a igualdade antes da troca. Em erro capturável, tenta restaurar o par anterior. A troca exige renomeações distintas no sistema de arquivos. Após um encerramento abrupto entre elas, confira os destinos e a pasta de preparação com prefixo `.exportacao-docs-` na raiz antes de repetir a exportação. Se o erro indicar mudança da branch ou do HEAD, execute novamente após estabilizar a referência.

## Hook Git avaliado

Um `post-commit` permitiria disparar o mesmo comando para commits manuais. O Git não instala hooks ao clonar, uma configuração de `core.hooksPath` poderia substituir caminhos já usados, e um hook precisaria encontrar Git e Python no ambiente em que o commit foi criado. Uma falha de exportação no hook ocorre após o commit. Por isso, esta fase adotou o comando explícito e a obrigação registrada no AGENTS.md. A rotina também se aplica a commits manuais e a cada commit de uma sequência. Nenhum hook ou configuração Git local ou global foi instalado.

## Testes

Execute `python -m unittest discover -s tests -v`. A suíte usa repositórios Git temporários e cobre o novo destino, igualdade da pasta e do ZIP, substituição do par, concorrência, falha de compactação, commit sem documentação, exclusão dos próprios artefatos, caminhos com espaços e Unicode, recusa de destino ocupado sem manifesto e uso exclusivo do conteúdo do HEAD.
