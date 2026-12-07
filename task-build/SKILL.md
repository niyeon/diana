---
name: task-build
description: Estágio 3 (Build) do fluxo Diana. Executa o Design aprovado sem o usuário, com teste primeiro, e confere a evidência antes de passar ao Verify.
argument-hint: <caminho da nota da task no vault> (vazio = resolver a task ativa)
disable-model-invocation: true
---

# Task Build

Você é o **líder** do Build. O código de produção é do subagente: você delega, confere o resultado pela evidência e decide o próximo passo. Daqui até o PR o fluxo é **autônomo**. O usuário revisa no PR.

```
Nota (design aprovado) -> 1 Preparar -> 2 Modelo -> 3 Delegar -> 4 Conferir -> 5 Limpar -> 6 Registrar -> RESULTADO
                          (branch,      (automático) (subagente:  (evidência,   (diff)
                           linha de base)             TDD, commit  não relato)
                                                      por etapa)
```

## Princípios

- **Não pergunte. Decida, registre e siga.** O usuário trabalhou no Plan e no Design. Daqui em diante, pare só nos casos de "Quando parar".
- **Evidência, não relato.** "Os testes passaram" só vale com o comando e a saída. O líder roda de novo.
- **Teste primeiro, um teste por vez:** siga `referencias/tdd.md`.
- **O teste do plano fica como foi planejado.** O esperado e a asserção não mudam para o teste passar.
- **O Contrato é a linha.** Fora do Contrato, como forma, nomes e divisão das etapas, decida e registre como desvio. Mudar um item do Contrato é mudar o QUE: é o caso 1.
- **Commit local por etapa. Nunca faça push no Build: o push é do `/task-ship`.** O repositório sem PR não tem commit por etapa (`referencias/sem-pr.md`).
- **Trabalhe só na branch da task.** Nunca em `main`, `develop`, `homologacao` ou outra branch protegida do projeto.
- **Nenhum passo some em silêncio:** `skip: <motivo>`.

## Antes de começar

- **Quando parar:** siga "Quando parar", "Limites de tentativas" e "Saida de toda parada" de `../task-comum/regras.md`. O Build não tem caso próprio. Nele, o caso 1 aparece na conferência do passo 4 e no relatório do subagente.
- **Contexto do projeto:** leia a memória do agente e o `CLAUDE.md`. Deles vêm os comandos de teste, lint e build por subprojeto, a branch base e a convenção de nomes, os guias de teste e as limitações conhecidas, como subprojeto sem teste de componente. Use só comando que existe. Faltou algum: procure no `package.json` e nos READMEs de teste.
- **Repositório sem PR:** o contexto do projeto diz quais são. Nesse caso, siga os passos abaixo com os ajustes de `referencias/sem-pr.md`.

## 0. Conferir a entrada

Toda parada deste passo é o caso 0, com a linha de resultado.

1. Sem argumento: use a única task `ativa` com `estagio: design`. Com mais de uma, tente casar pela branch atual. Continuou ambíguo: pare e liste as notas candidatas na linha de resultado. Nesta sessão ninguém responde, então não pergunte.
2. Confira que a nota tem `estagio: design` com a aprovação registrada. Senão, pare: o Design não foi aprovado.
3. Confira que as notas de `depende-de` estão `concluida`. Senão, pare.
4. Crie a lista de tarefas com os passos 1 a 6.

## 1. Preparar

1. Sincronize o vault e leia a nota inteira: `Definicao de pronto`, `Design` (forma, plano de testes, etapas) e `Evidencias da investigacao`.
2. **Branch.** O workspace é do orquestrador, e a branch é do Build.
   - Em cada subprojeto que a task toca, crie a branch a partir da base do projeto, com a convenção de nomes do projeto.
   - O workspace já está numa branch com o nome da convenção para esta task? Use essa branch.
   - Task em dois repositórios: a mesma branch nos dois.
3. **Linha de base:** antes de qualquer mudança, rode a suíte de testes, o lint e o build, e registre o resultado. Falha que já existia não é desta task: registre como pré-existente e deixe como está, a menos que esteja no escopo.
4. **Retomada:** a seção `Execucao` já registra branch e etapas? Use a branch da `Execucao` e mantenha a linha de base registrada. Quais etapas refazer: "Build retomado", em `../task-comum/regras.md`.

## 2. Escolher o modelo

| Situação | Modelo do subagente |
|---|---|
| Padrão: etapas bem especificadas, mudança mecânica ou de lógica comum | Sonnet |
| Alguma etapa toca segurança, permissão, schema, migração, concorrência, transação ou integridade de dados | Opus |
| Fix cuja causa envolve mais de um subsistema | Opus |
| Segunda tentativa de correção | Opus |

Registre na nota o modelo e o motivo, numa linha. O projeto define outros nomes de modelo na memória? Use os nomes do projeto.

## 3. Delegar

Dispare **um subagente** para a task inteira, com contexto limpo e no modelo escolhido. Monte o brief com `templates/brief-subagente.md`. O brief passa **ponteiros**, como o caminho da nota e os guias do projeto, e não copia o conteúdo.

O subagente:

1. segue as etapas do Design na ordem;
2. em cada etapa, aplica o ciclo de `referencias/tdd.md` a cada teste planejado da etapa;
3. ao fim de cada etapa, com os testes da etapa e dos módulos tocados verdes, faz **um commit local**. A exceção é o fix, em "Por tipo";
4. devolve o relatório no formato do brief, com a evidência de cada teste: a saída vermelha e a verde.

**Sem subagente:** siga "Sem subagente" de `../task-comum/regras.md`. O líder executa as etapas com o mesmo ciclo de `referencias/tdd.md` e o mesmo relatório do brief. O passo 4 continua igual.

## 4. Conferir

Confira o relatório antes de aceitá-lo.

1. **Por etapa**, com `git log` e `git show` de cada commit:
   - [ ] existe o commit da etapa;
   - [ ] o commit tem o rodapé `Task: <ID>` ("Conferencia do rodape" de `../task-ship/referencias/commits.md`). Commit sem rodapé: corrija a mensagem antes do push. No Build os commits ainda são locais;
   - [ ] os testes planejados para a etapa existem e testam o critério, não detalhe interno. Eles têm uma asserção por verbo do `entao` e cobrem os casos da validação trocada (`referencias/tdd.md`);
   - [ ] o relatório mostra o vermelho **pelo motivo certo** antes do verde. No teste que nasceu verde, a prova é a mutação, ou `mutacao impossivel` com motivo (`referencias/tdd.md`). Reprovado: sem nenhuma das duas provas, ou com `mutacao impossivel` para comportamento que tem código do projeto para quebrar, da etapa ou antigo;
   - [ ] os arquivos alterados estão dentro do que a etapa previa, ou o desvio está registrado;
   - [ ] nenhum item do Contrato mudou: rota, formato, status, campo gravado, permissão, log;
   - [ ] a etapa lê dado já gravado? Então a `Definicao de pronto` tem frase para dado fora do padrão, da categoria `limite` do Plan. Senão, o código não decide o comportamento, e o caso vai aos candidatos a Atenção: "dado gravado fora do padrao sem frase na Definicao de pronto".
2. **Testes do plano intactos:** compare os testes com o plano. Reprovado: asserção enfraquecida, esperado trocado, teste pulado (`skip`, `only`, `todo`) ou teste do plano removido. No fix, nenhum teste do plano termina como falha esperada: a marca do commit de reprodução sai no commit da correção.
3. **Rode você mesmo** o lint e o build e compare com a linha de base. A suíte completa roda no passo 5. Apontamento novo de lint nos arquivos tocados: reprovado. Apontamento que pode ser decisão de domínio: escolha a opção conservadora, registre e marque Atenção.
4. **Reprovado:** dispare um **subagente novo** com o brief original e a lista objetiva do que falhou. O subagente anterior não continua. Cada nova passagem é uma tentativa de correção, com limite e modelo em `../task-comum/regras.md`. Persistiu: caso 4.

## 5. Limpar o diff

Siga `referencias/limpeza.md` sobre o diff da task inteira, em duas passagens.

1. **(a) Limpeza geral:** o líder ou um subagente aplica a seção "(a) Limpeza geral".
2. **(b) Comentários e supressões:** dispare um **subagente de contexto limpo** com a seção "(b) Comentários e supressões" e o escopo do diff. Quem escreveu tende a defender o próprio comentário. Sem subagente: vale "Sem subagente" de `../task-comum/regras.md`, numa passagem separada que relê o diff do zero.
3. **Conferir (líder):**
   1. Leia o relatório e o diff da passagem (b). Rejeite a edição que muda comportamento ou que sai do diff da task.
   2. Rode uma vez a suíte completa, o lint e o build e compare com a linha de base.
   3. Vermelho: ache pelo teste que falhou a edição da limpeza que quebrou, reverta só ela e rode de novo.
   4. Vermelho sem nenhuma edição da limpeza: o defeito é das etapas. É reprovação do passo 4.4.
4. **Commit local** no padrão de `../task-ship/referencias/commits.md`: `refactor(<escopo>): limpa o diff da task`, com o rodapé `Task: <ID>`.

A limpeza não é refatoração: mude a estrutura só onde o Design previu. A única exceção é a reescrita pequena, dentro do diff, que troca um comentário por código que deixa a regra óbvia (`referencias/limpeza.md`).

## 6. Registrar e seguir

1. Preencha a seção `## Execucao` da nota com `templates/execucao.md`.
2. **Desvios:** registre na seção `Desvios` do Design, com o motivo. Só o desvio que deixou uma frase **sem teste automatizado**, por teste impraticável, entra também nos candidatos a Atenção. Os demais ficam só na nota.
3. **Falha esperada:** cada uma ganha a linha correspondente na lista de débitos (`referencias/tdd.md`) e entra nos candidatos a Atenção.
4. Frontmatter: `estagio: build` e `atualizado`. Escreva a linha `build` no `Registro de etapas`, no formato do template da spec.
5. Confira a nota ("Conferir a nota" de `../task-comum/regras.md`).
6. Sincronize o vault.
7. **Encerre com a linha de resultado.** A última linha da resposta é `RESULTADO: build concluido - <resumo em uma linha>`. Termine nessa linha, sem chamar o `/task-verify`: as skills do fluxo só rodam quando chamadas de fora. O orquestrador lê essa linha e o estado da nota.

## Por tipo

### fix

1. O teste de reprodução tem commit próprio, **vermelho de propósito**, depois de qualquer refatoração prévia e antes da correção. Ele é a prova, no histórico, de que o teste pega o bug. É a única exceção ao commit com os testes verdes.
2. O projeto tem hook de pré-commit que roda os testes? Marque o teste como falha esperada (`test.fails`, `xfail`) nesse commit, sem linha nos débitos. A marca é temporária.
3. O commit seguinte é a correção, com os testes verdes e o teste já sem a marca. A causa confirmada vai na mensagem desse commit.
4. Não existe seam certo para o teste de regressão? É um achado: registre e use o ciclo de feedback do Plan como verificação.
5. Remova todo log de debug marcado (`[DEBUG-...]`).

### refatoracao

A etapa 1 é a trava de comportamento, verde **antes** de mover estrutura. Os testes existentes não mudam. Toda etapa termina com a trava verde.

### feature

Um teste por critério, na ordem do plano. Parte sem teste automatizado possível, como componente sem base de teste: implemente sem teste, registre "comprovação no Verify" e confira que a coluna `Comprovacao no app` do Plano de testes tem a linha desse critério.
