# Exportação documental por commit

## Fonte e destino

Após cada commit local, a pasta `Ultimos_Documentos/` da raiz acompanha exclusivamente o **HEAD** da branch em uso. Os documentos originais continuam nos diretórios versionados. A pasta de compartilhamento é ignorada pelo Git. O ZIP legado `docs/Ultimos_Documentos.zip` foi preservado como artefato local da Fase 1 e não participa da política.

O exportador compara o HEAD com o primeiro pai. Em um commit inicial, a referência é uma árvore vazia. Em cada execução, usa os blobs do próprio HEAD para copiar integralmente documentos novos, modificados ou renomeados, com seus caminhos relativos. Uma exclusão aparece só no manifesto. Uma renomeação que sai do escopo registra a origem e o destino, além da remoção do documento da cópia. A detecção de renomeações segue a similaridade do Git, que pode reportar uma renomeação com reescrita extensa como adição e exclusão.

O escopo automático inclui Markdown, reStructuredText e AsciiDoc na raiz, arquivos institucionais da raiz reconhecidos pelo nome, e extensões documentais sob `docs/` (Markdown, texto, PDF, Word, ODT e PPTX). Pastas e nomes comuns de brutos, credenciais e temporários ficam de fora. A lista de extensão é explícita: código, bases, arquivos internos do PBIP e ZIPs ficam fora mesmo quando o commit os inclui. Revise os documentos e o manifesto antes de compartilhar. A classificação de caminhos do script não identifica informações pessoais ou segredos no conteúdo.

## Executar e conferir

Com Git e Python disponíveis no Windows, execute na raiz após cada commit:

```powershell
python scripts/exportar_documentos.py
Get-Content -LiteralPath 'Ultimos_Documentos/COMMIT.md'
git status --short --branch
```

Confira o hash de `git rev-parse HEAD` no manifesto e a relação de documentos. O manifesto informa projeto, branch, HEAD, primeiro pai, data e mensagem do commit, listas por tipo de alteração, contagem exportada e data de exportação em UTC. Um commit sem mudanças documentais produz apenas `COMMIT.md`. Uma repetição com a mesma branch, HEAD e conteúdo conserva a data da exportação anterior.

O script valida a raiz Git e o destino fixo. Recusa caminhos que colidam no Windows, conteúdo rastreado no destino, links, junctions e diretórios ocupados sem manifesto reconhecido. O bloqueio local serializa exportações. O script prepara a cópia antes da troca e tenta restaurar a exportação anterior se a troca falhar ou a referência mudar durante a publicação. Alterações no índice e na área de trabalho seguem nos seus arquivos originais. Se o erro indicar mudança da branch ou do HEAD, execute de novo após estabilizar a referência.

## Hook Git avaliado

Um `post-commit` permitiria disparar o mesmo comando para commits manuais. O Git não instala hooks ao clonar, uma configuração de `core.hooksPath` poderia substituir caminhos já usados, e um hook precisaria encontrar Git e Python no ambiente em que o commit foi criado. Uma falha de exportação no hook ocorre após o commit. Por isso, esta fase adotou o comando explícito e a obrigação registrada no AGENTS.md. A rotina também se aplica a commits manuais e a cada commit de uma sequência. Nenhum hook ou configuração Git local ou global foi instalado.

## Testes

Execute `python -m unittest discover -s tests -v`. A suíte usa repositórios Git temporários e cobre criação, modificação, renomeação, exclusão, commit sem documentação, idempotência, caminhos com espaços e Unicode, substituição de export antigo, destino ocupado sem manifesto reconhecido, arquivos fora do escopo e conteúdo local divergente do HEAD.
