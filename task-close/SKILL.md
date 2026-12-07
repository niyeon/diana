---
name: task-close
description: Fecha as tasks cujo PR já foi mergeado. Leva ao vault só o que precisa durar, trata decisões e débitos e conclui a nota.
argument-hint: <caminho da nota> (vazio = varrer todas as tasks em-revisao)
disable-model-invocation: true
---

# Task Close

O Close roda **depois do merge**. Ele leva ao vault o que precisa durar e conclui a nota da task. Ele é autônomo: aplica as mudanças no vault, que o git permite reverter, e relata o que fez.

## Princípio: cada pergunta tem uma fonte durável

A nota da task é temporária: ela serve à execução e às métricas, e depois sai do vault. O que dura fica na fonte certa:

| Pergunta | Fonte |
|---|---|
| Como o sistema é hoje? | o código e os testes |
| Como, quando e por quem mudou? | o commit e o PR |
| Por que é assim? | o vault: decisões, glossário e o que o código não mostra |

Por isso, nada do que o Close escreve fora da nota faz link para a nota da task. Para apontar a mudança, use o **link de origem**: o PR, ou o commit publicado no repositório sem PR.

## Antes de começar

- **Quando parar:** siga "Quando parar", "Saida de toda parada" e "Reentrada" de `../task-comum/regras.md`, inclusive o parágrafo do Close. No Close, o caso 7 aparece no passo 1, quando a consulta do PR não tem autenticação. O caso 8 aparece no passo 6. PR ainda aberto não é parada.
- **Contexto do projeto:** leia a memória do agente e o `CLAUDE.md`. Deles vêm onde ficam as notas de arquitetura, as decisões, a lista de débitos técnicos e a pasta de tasks concluídas, além das regras e da verificação automática do vault, se houver.

## 0. Escolher as tasks

1. Com argumento: só aquela nota. Ela precisa estar `em-revisao` ou vir do Ship de um repositório sem PR. Senão, é o caso 0.
2. Sem argumento: todas as notas com `status: em-revisao`. Nenhuma ou várias é o normal, não é parada (parágrafo do Close em `../task-comum/regras.md`).
3. Task de repositório sem PR, chamada pelo orquestrador logo depois que o Ship publicou: pule o passo 1 (Conferir o PR) e feche direto. No `Resultado`, escreva "publicada no commit <hash>" no lugar do PR.
4. Sincronize o vault.

## 1. Conferir o PR

Para cada task, consulte cada PR da nota com `gh pr view <url> --json state,mergedAt,baseRefName`.

| Estado | Ação |
|---|---|
| todos mergeados | feche, com os passos 2 a 6 |
| algum aberto | pule: a task continua em revisão, e isso não é parada |
| algum fechado sem merge | marque `status: pausada`, registre "PR #n fechado sem merge em <data>" e não feche |

## 2. Atualizar a documentação de arquitetura

1. Abra só as notas de arquitetura que a task afetou.
2. Escreva só o que o código não mostra sozinho. São as fronteiras entre módulos e sistemas, as integrações, os fluxos que atravessam repositórios, as convenções e as restrições que não aparecem no código. O detalhe que o código já diz fica no código.
3. Descreva **como o sistema é hoje**. A história da mudança fica no link de origem.
4. Acrescente o que é novo e corrija o que ficou desatualizado, no nível do item 2. Um módulo novo entra como fronteira e papel, sem os detalhes dele. Mexa só no trecho afetado.
5. O projeto usa mapas ou índices como gabarito de revisão, como pontos de log ou de auditoria? Atualize-os se a task mexeu neles.

## 3. Decisões

Uma decisão de arquitetura só nasce com o OK do usuário, no Plan ou no Design. O critério são três condições: difícil de reverter, surpreendente sem contexto e resultado de um trade-off real.

1. **A task gerou uma decisão que não foi registrada?** Deixe a nota de decisão sem criar. Liste a decisão no relatório como **proposta**: título, contexto numa linha e por que cumpre as três condições.
2. **A task mudou uma decisão antiga, e o Plan ou o Design registrou a decisão nova?**
   1. Confira que a decisão nova cobre tudo o que continua valendo da antiga. Não cobre: siga o item 3.
   2. Confira que a decisão nova cita a abordagem antiga em "Opções consideradas", com o motivo de ter sido abandonada. Faltou: acrescente a linha com o motivo registrado na nota da task. Sem motivo registrado: siga o item 3.
   3. Apague a decisão antiga. O git guarda o texto dela.
   4. Troque os links para a decisão antiga pela decisão nova.
3. **A task mudou uma decisão antiga, e nenhuma decisão nova a substitui por inteiro?** Mantenha a decisão antiga e acrescente um aviso logo abaixo do título:
   - sem decisão nova registrada: `> [!warning] Mudou em <link de origem>. Decisao nova proposta, aguardando o OK do usuario.`;
   - com decisão nova que não cobre tudo ou não tem o motivo: `> [!warning] Mudou em <link de origem>. A decisao [[<nova>]] nao cobre tudo; complemento proposto, aguardando o OK do usuario.`

   Liste no relatório a **proposta**, de decisão nova ou de complemento da registrada, para o OK do usuário.

## 4. Débitos e pendências

1. **Débito resolvido pela task:** apague a linha da lista de débitos, em todas as seções em que aparece. O registro fica no link de origem.
2. **Pendência residual** vira uma **linha na lista de débitos** que se entende sozinha, sem a nota. São o item de Atenção não resolvido, o roteiro manual pendente e a sugestão para o projeto aceita no PR. A linha diz:
   - o que falta;
   - onde, pelo nome do módulo ou da área;
   - por que importa;
   - a natureza: `pendente`, `a validar` ou `aceito`;
   - o link de origem.
3. **Débito que a task criou durante a execução**, como a falha esperada do Build, e que cita o ID da task: troque o ID pelo link de origem. A troca não conta como débito criado: a linha já existia.
4. Já existe item no roadmap ou outra task para a pendência? Cite o item do roadmap ou o ID da task, sem link para a nota.
5. Siga as regras de formato da lista de débitos do projeto, como a contagem no título da seção.

## 5. Fechar a nota

1. Frontmatter: `status: concluida`, `concluida_em: <AAAA-MM-DD>` e `atualizado`.
2. Escreva a linha `close` no `Registro de etapas`, no formato do template da spec: `merge em <AAAA-MM-DD|sem pr>`, débitos criados e removidos no passo 4.
3. Seção `## Resultado`: o que ficou pronto, os PRs com a data do merge e as pendências residuais, com o destino de cada uma. Escreva **fato que não envelhece**, como "PR #12 mergeado em develop em 22/11/2026". Numa task concluída não há "aguardar", "pendente de merge" nem próximo passo. Sem próximo passo, escreva "nenhum - task concluida".
4. Mova a nota para a pasta de tasks concluídas do projeto, se o projeto separa por pasta.

## 6. Conferir e sincronizar

1. Rode a verificação automática do vault do projeto, se houver. Erro em nota alheia: só relate.
2. Erro causado por este fechamento: corrija e rode a verificação de novo. Isso inclui erro numa nota que o Close editou e link quebrado pela decisão que ele apagou. Cada correção é uma tentativa de correção, com o limite da tabela de `../task-comum/regras.md`.
3. Persistiu depois do limite: caso 8 para essa task.
   1. Desfaça pelo git todas as alterações deste fechamento no vault: frontmatter, linha `close`, `## Resultado`, documentação, decisões apagadas ou marcadas, links trocados e débitos.
   2. Devolva a nota à pasta de antes e ao estado de antes: `em-revisao` e `estagio: ship`.
   3. Marque `status: bloqueada` e registre a linha `Parada` na seção `## Resultado`.
   4. Não sincronize essas notas.
4. Task fechada: confira a nota ("Conferir a nota" de `../task-comum/regras.md`).
5. Sincronize o vault, com o commit `<ID>: concluida`.

## Relatório

Por task: fechada, ainda em revisão, pausada (PR fechado sem merge) ou parada (caso e motivo). Para as fechadas: as notas de documentação alteradas, as decisões apagadas e as que as substituíram, as decisões marcadas com aviso, os débitos removidos e criados, o resultado da verificação do vault e o commit do vault. Por último, se houver, as **decisões propostas** que aguardam o OK do usuário.

A última linha da resposta é a linha de resultado do Close, no formato de `../task-comum/regras.md`.
