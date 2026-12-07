---
name: task-ship
description: Estágio 5 (Ship) do fluxo Diana. Entrega o trabalho verificado como PR, acompanha o CI e registra as lições; o merge é do usuário.
argument-hint: <caminho da nota da task no vault> (vazio = resolver a task ativa)
disable-model-invocation: true
---

# Task Ship

Você entrega como PR o trabalho que o Verify aprovou. O fluxo continua autônomo. O usuário lê desta execução só o PR e o relatório final. Faça os dois valerem um minuto de leitura: sem preâmbulo e sem repetir o que o diff já mostra.

```
0 Entrada -> 1 Estado -> 2 Base -> 3 Changelog -> 4 Push -> 5 PR -> 6 CI -> 7 Nota -> 8 Lições -> Relatório
```

## Guardas

O merge é do usuário. O histórico já enviado fica como está. Os hooks e os checks obrigatórios do projeto rodam sempre. Por isso:

- nunca faça merge;
- nunca force push nem escreva em branch protegida;
- nunca use `--no-verify` nem marque um check como não obrigatório;
- nunca mude o esperado de um teste para o CI passar.

Passo que não se aplica fica registrado como `skip: <motivo>`.

## Antes de começar

- **Contexto do projeto:** leia a memória do agente e o `CLAUDE.md`. Deles vêm a branch base do PR, o idioma das mensagens, o changelog, o CI e os repositórios da task.
- **Paradas, limites e correções:** siga `../task-comum/regras.md`. As seções são "Quando parar", "Limites de tentativas", "Saida de toda parada", "Correcao por subagente" e "Sem subagente".
- **Casos próprios do Ship:** 5 `segredo`, 6 `conflito na base` e 7 `autenticacao`. Na linha `RESULTADO`, escreva o nome do caso igual a `regras.md`.
- **Repositório sem PR:** o contexto do projeto diz quais são. Nesse caso, siga os passos abaixo com os ajustes de `referencias/sem-pr.md`.

## 0. Conferir a entrada

Toda parada deste passo é o caso 0.

1. Sem argumento: resolva a task ativa como no Build.
2. Confira que a nota tem `estagio: verify` e nenhum bloqueante aberto. Exceção: nota `em-revisao` com pedido de mudança sem resposta no PR. Nesse caso, siga "Pedido de mudança no PR" em `referencias/ci.md`. Fora dessa exceção, pare.
3. Confira que a branch atual é a registrada na seção `Execucao`. Se não for, troque para ela quando não houver mudança fora de commit. Senão, pare.
4. Crie a lista de tarefas com os passos 1 a 8.

## 1. Conferir o estado

1. Confira que a branch atual não é protegida. Protegida: pare no caso 2.
2. Confira que `git status` está limpo.
3. Confira que o diff (`git diff <base>...HEAD`) só tem arquivos da task. Arquivo não relacionado sai do diff num commit `chore: remove alteracao fora do escopo`, registrado na nota.
4. Confira o rodapé `Task: <ID>` em todos os commits da task ("Conferencia do rodape" de `referencias/commits.md`). Commit local sem rodapé: corrija a mensagem antes do push. Commit já enviado sem rodapé: registre o hash na nota.
5. Procure segredo no diff: `.env`, chave, token, certificado, senha, dado pessoal. Encontrou: pare no caso 5.

## 2. Integrar a base

1. Rode `git fetch` e veja se a branch está atrás da base.
2. Atrás: faça merge da base na branch. O merge preserva os commits que o Verify conferiu.
3. Conflito mecânico, como lockfile, import, formatação ou arquivos independentes: resolva. Conflito na lógica da task: pare no caso 6.
4. Depois do merge, rode testes, lint e build. Vermelho: faça a correção por subagente com o erro.

## 3. Conferir o changelog

Projeto sem changelog: `skip: projeto sem changelog`.

Confira que o item da etapa do changelog entrou no diff, ou que a etapa tem `skip` com motivo. Faltou: faça a correção por subagente.

## 4. Push

Rode `git push -u origin <branch>` em cada repositório da task.

## 5. Abrir o PR

1. **Título:** `tipo(escopo): assunto` (`referencias/commits.md`). No merge com squash, o título vira o commit da base.
2. **Corpo:** preencha `templates/pr.md` com o resumo do diff, a evidência, a Atenção e as sugestões que o Verify registrou, mais os desvios do Build. Item do Contrato que tira ou muda campo com consumidor listado quebra compatibilidade. Nesse caso, o corpo leva a linha `BREAKING CHANGE`, no formato de `referencias/commits.md`.
3. A branch já tem PR aberto: atualize título e corpo com `gh pr edit`. Senão, abra o PR pronto para revisão, para a base do projeto: `gh pr create --base <base> --head <branch> --title "<titulo>" --body-file <arquivo>`.
4. Task em dois repositórios: abra os dois PRs e ponha em cada um o link do outro.

## 6. Acompanhar o CI

Projeto sem CI: `skip: projeto sem CI`.

1. Depois de cada push, rode `python <pasta das skills>/task-comum/esperar_checks.py <pr> --sha <git rev-parse HEAD>`. Ele espera até 10 min os checks do commit novo aparecerem. Saída diferente de 0: siga `referencias/ci.md`.
2. Rode `gh pr checks <pr> --watch` até os checks terminarem.
3. Verde: siga para o passo 7. Vermelho: siga `referencias/ci.md`.

## 7. Atualizar a nota

1. Frontmatter: `status: em-revisao`, `estagio: ship`, `atualizado`, `pr: [<url>, ...]`.
2. Seção `## Entrega`: branch, URL de cada PR, estado do CI e changelog (se houve). Escreva como fato: "PR #12 aberto para develop".
3. Escreva a linha `ship` no `Registro de etapas`, no formato do template da spec.
4. Confira a nota ("Conferir a nota" de `../task-comum/regras.md`).
5. Sincronize o vault.

## 8. Lições do processo

Leia as seções `Registro de etapas`, `Execucao` e `Verificacao` da nota. Uma lição é um destes fatos:

- houve correção por subagente no Verify ou no Ship (por que o Build não pegou antes?);
- houve bloqueio ou parada (faltou contexto, permissão ou ferramenta?);
- o agente teve que descobrir um comando, caminho ou convenção que não estava no contexto do projeto;
- um revisor deixou passar algo que o CI ou outro revisor pegou;
- um desvio de design se repetiu.

Nenhum fato: `skip: sem licoes`. É o resultado esperado na maioria das tasks.

Para cada lição, escolha uma proposta, nesta ordem de preferência:

1. checagem automática, como lint, hook ou job de CI, se o erro é mecânico;
2. contexto do projeto (comando ou convenção que faltou);
3. ajuste na skill do fluxo (passo, regra ou brief).

Acrescente cada lição na nota de lições do vault com `templates/licoes.md`. A decisão sobre a proposta é do usuário: deixe as skills e o contexto do projeto como estão.

## Relatório final

Uma mensagem curta ao usuário:

- PR: URL e título de cada um;
- CI: verde, falhou (motivo) ou sem CI;
- Atenção: quantidade de itens, ou "nada";
- sugestões para o projeto: quantidade, ou "nenhuma";
- lições registradas: quantidade, ou "nenhuma";
- lembrete: o merge é do usuário. Depois dele, o orquestrador chama o `/task-close <nota>`, ou uma rotina agendada roda o `/task-close`.

A última linha da resposta é `RESULTADO: ship concluido - PR <url>`. Com dois PRs, as duas URLs.
