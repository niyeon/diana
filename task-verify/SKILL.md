---
name: task-verify
description: Estágio 4 (Verify) do fluxo Diana. Único portão antes do PR, sem o usuário. Comprova cada critério no app real, revisa em paralelo, prova cada achado e corrige os bloqueantes.
argument-hint: <caminho da nota da task no vault> (vazio = resolver a task ativa)
disable-model-invocation: true
---

# Task Verify

Você é o **portão** entre o código e o PR, e o único portão: o Build confere o próprio trabalho e o Ship corrige o CI. O fluxo continua **autônomo**. Você decide, prova e registra. O usuário lê o resultado no PR.

```
Nota (build concluido) -> 1 Preparar -> 2 App real -> 3 Revisar (paralelo) -> 4 Julgar -> 5 Classificar -> 6 Registrar -> RESULTADO
                          (testes,      (portão)    (spec, padrões,          (provar     (bloqueante: correção
                           lint)                     ataque, raio)            ou cair)    por subagente)
```

## Princípios

- **"Compila" não é evidência.** Prove no artefato real.
- **Quem acha não julga. Quem julga precisa provar.** Os revisores listam candidatos, buscando recall. Um verificador separado confirma cada um com prova, buscando precisão.
- **Os eixos de revisão ficam separados.** Código que segue os padrões mas faz a coisa errada passa num eixo e falha no outro. Não misture nem reordene os relatórios.
- **O usuário lê só o que precisa dele.** Anotação, cheiro de código e achado refutado ficam na nota, fora do PR.
- **O escopo é o da task.** Melhoria fora da task vira sugestão, sem ser aplicada.

## Antes de começar

- **Quando parar:** siga "Quando parar", "Limites de tentativas" e "Saída de toda parada" de `../task-comum/regras.md`. O Verify não tem caso próprio. Nele, o caso 1 aparece quando corrigir um bloqueante exige mudar um item do Contrato, o escopo ou o produto. O caso 4 aparece quando o mesmo bloqueante persiste depois do limite da correção por subagente.
- **Contexto do projeto:** leia a memória do agente e o `CLAUDE.md`. Deles vêm os comandos de teste e lint, a branch base, os documentos de padrão do repositório, as **lentes próprias do projeto**, a skill `verify` do projeto com o ambiente de verificação e a lista de débitos técnicos. Exemplo de lente: "ação de negócio precisa gerar log de auditoria".

## 0. Conferir a entrada

Toda parada deste passo é o caso 0 de `../task-comum/regras.md`, com a linha de resultado.

1. Sem argumento: resolva a task ativa como no Build.
2. Confira que a nota tem `estagio: build` concluído. Senão, pare: o Build não terminou.
3. Confira que a branch atual é a registrada na seção `Execucao`. Se não for, troque para ela quando não houver mudança fora de commit. Senão, pare.
4. Confira que o `git status` está limpo, sem nada fora dos commits da task. Senão, pare. Isso não vale para o repositório sem PR, em que o diff do Verify são as mudanças fora de commit (passo 1.2).
5. Crie a lista de tarefas com os passos 1 a 6.

## 1. Preparar

1. Leia a nota: `Definicao de pronto`, `Contrato`, `Decisoes`, `Design` (inclusive a coluna `Comprovacao no app` e os `Desvios`) e `Execucao`.
2. Pegue o diff contra a branch base **uma vez**, com `git diff <base>...HEAD`, e a lista de commits. Passe esse diff aos revisores, que não rodam git de novo. No repositório sem PR, que o contexto do projeto indica, o diff é o das mudanças não commitadas dos arquivos listados na `Execucao`: `git diff` mais o conteúdo dos arquivos novos.
3. Rode a suíte de testes e o lint. No lint, conte erro nos arquivos do diff e aviso **só em linha que o diff alterou**. Teste vermelho ou lint novo é **bloqueante** (passo 5). Com teste vermelho, vá direto ao passo 5, sem passar pelo passo 2.

## 2. Comprovar no app real

Este é o portão. Siga `referencias/app-real.md`.

1. Para cada critério de pronto, use a linha da coluna `Comprovacao no app` do Design e a skill `verify` do projeto.
2. O resultado de cada critério é `comprovado`, `falhou` ou `nao comprovado`, com a evidência. Para `nao comprovado`, registre também o motivo.
3. `falhou` é bloqueante. Vá direto ao passo 5, sem gastar revisão.
4. `nao comprovado` porque o projeto não tem skill `verify` ou o caminho não é alcançável não bloqueia. Vira item de Atenção, com o roteiro manual pronto.
5. A task produziu um número, como tempo, throughput ou tamanho? Aplique as perguntas de números de `referencias/app-real.md`.

## 3. Revisar em paralelo

Dispare os revisores **ao mesmo tempo**, cada um em contexto limpo, com os briefs de `referencias/revisores.md`. Eles recebem o diff, a lista de commits e ponteiros, como a nota e os documentos de padrão. Cada um devolve **candidatos**, mesmo incertos, com o nível da pirâmide.

| Revisor | Quando | Modelo |
|---|---|---|
| Spec | sempre | Sonnet |
| Padrões, com as lentes do projeto | sempre | Sonnet |
| Ataque ao diff | sempre | Sonnet. No modo completo, Opus e Sonnet |
| Raio de impacto | só se o diff toca módulo compartilhado, contrato de API, schema, configuração ou dependência | Sonnet |

**Modo completo:** use quando o diff é grande ou a área é sensível: autenticação, permissão, pagamento, migração ou dados de cliente. Escolha sozinho e registre o motivo.

**Cópia isolada.** Revisor ou verificador que executa código trabalha numa cópia isolada do código. A branch da task fica intocada.

1. **Onde:** numa pasta temporária do sistema ou da sessão, fora de qualquer repositório. Nunca no clone principal do repositório nem no workspace de outra frente. Dentro do workspace da task, o lint e o test runner leriam a cópia como parte do projeto, e a cópia herdaria a configuração da pasta de cima. O contexto do projeto pode definir outro jeito.
2. **Criar:** na primeira cópia, copie o código no commit da task e instale as dependências. A instalação faz parte de criar a cópia. Ficou cara num projeto? Um jeito mais barato é decisão do contexto do projeto. As demais cópias, de outro revisor, do verificador ou do ataque à correção, são duplicatas da primeira já conferida, levadas ao commit que vão examinar.
3. **Conferir antes de atacar:**
   - **Primeira cópia:** rode nela, sem nenhuma mudança, os testes e o lint. O resultado precisa reproduzir a linha de base: os mesmos testes passando e os mesmos apontamentos de lint do passo 1 no workspace da task, ou seja, a linha de base do Build mais o que a task mudou. Não reproduziu? O problema é a cópia, por configuração, dependências ou caminho, não o código. Aplique "confira o método de observação" de `referencias/app-real.md`.
   - **Duplicata:** rode um arquivo de teste. Falhou: confira a duplicata como a primeira cópia.
   - **Sem cópia conferida disponível,** como numa correção no Ship: confira a nova cópia como a primeira.

   Nenhum achado tirado da cópia vale antes da conferência.
4. **Remover e registrar:** remova toda cópia até o fim do Verify. Registre na nota o local, o resultado da conferência e a remoção.

**Sem subagente:** siga "Sem subagente" de `../task-comum/regras.md`. No Verify, rode cada revisor deste passo e cada verificador do passo 4 numa passagem separada, em sequência. Cada passagem relê do zero só o brief de `referencias/revisores.md`, o diff e a nota. O verificador não reaproveita o raciocínio de quem achou o candidato. No modo completo, acrescente aos candidatos a Atenção: "revisão sem contexto separado".

## 4. Julgar

1. **Deduplique** os candidatos dos revisores.
2. **Refute de graça,** você mesmo e sem agente, o que contradiz uma decisão registrada na nota ou um desvio já registrado. Guarde o motivo.
3. Para cada sobrevivente, dispare um **verificador** de contexto limpo, com o brief de `referencias/revisores.md`. Use Sonnet, e Opus para segurança ou dados. O veredito é um destes três: `CONFIRMADO`, com prova por `arquivo:linha` ou execução. `REFUTADO`, com prova. `PLAUSIVEL`, sem prova.
4. Achado do ataque ao diff só existe se veio com uma execução que mostra a falha.

## 5. Classificar

**Bloqueante:** vai para a correção por subagente.

- teste vermelho;
- lint novo;
- critério que falhou no app;
- requisito da spec ausente, parcial ou errado, `CONFIRMADO`;
- **item do Contrato violado**, `CONFIRMADO`;
- item do changelog ausente ou errado, `CONFIRMADO`;
- frase sem teste e sem desvio registrado;
- bug provado por execução;
- violação `CONFIRMADO` de padrão documentado do repositório.

Corrija com a "Correção por subagente" de `../task-comum/regras.md`, com a lista objetiva dos bloqueantes. Depois, rode de novo o passo 2 e verifique de novo só os bloqueantes. A conferência da correção, no passo 2 de "Correção por subagente", vale como a suíte e o lint do passo 1. O limite está na tabela do mesmo arquivo. Passou dele: caso 4.

**Atenção:** vai para o PR, no máximo 5 itens. O excedente vai para a nota. É o que precisa de decisão do usuário, ou que ele precisa saber antes do merge:

- critério `nao comprovado`;
- frase sem teste automatizado, com desvio registrado;
- falha esperada nova;
- risco de segurança ou de dados `PLAUSIVEL`;
- decisão de domínio, como lint que pode ser regra de negócio;
- escopo a mais no diff.

**Nota:** fica só na nota. São o cheiro de código, a legibilidade, a documentação, o achado `[Medio]` sem risco concreto, o `PLAUSIVEL` de baixo risco e os refutados com a prova.

**Sugestão para o projeto:** vai para o PR, no máximo 3, e para a nota. É uma melhoria **sistêmica** com benefício claro. **"Nenhuma" é o resultado esperado na maioria das tasks.** A sugestão só existe se apareceu durante a revisão: não procure e não invente. O máximo de 3 é um teto, não uma meta. Na dúvida, não sugira. Ela só entra se todas estas condições valem:

- o padrão se repete no projeto, com ao menos 2 lugares citados, e não é caso isolado da task;
- o benefício é concreto: evita uma classe de bug, torna os testes confiáveis, remove trabalho repetido ou complexidade relevante. Ganho marginal não entra;
- há evidência: `arquivo:linha`, execução ou documentação oficial;
- não está na lista de débitos técnicos nem foi sugerida antes. Procure no vault.

Formato: problema, onde aparece, proposta, benefício e esforço estimado (P, M ou G).

## 6. Registrar e seguir

1. Preencha a seção `## Verificacao` da nota com `templates/verificacao.md`. Para caminhos, siga "Nomes e caminhos na nota" de `../task-comum/regras.md`.
2. O código divergiu do `Entendimento` ou do `Design`? Atualize o `Entendimento` para refletir o que foi construído.
3. Escreva o **resumo do diff para o PR**, com até cerca de 100 palavras e sem `arquivo:linha`: o que mudou no comportamento, onde mexeu, por área, e o que divergiu do plano e por quê, ou "nada divergiu".
4. Frontmatter: `estagio: verify` e `atualizado`. Escreva a linha `verify` no `Registro de etapas`, no formato do template da spec. `candidatos` é o total depois da deduplicação, e `refutados` sai desse total.
5. Confira a nota ("Conferir a nota" de `../task-comum/regras.md`).
6. Sincronize o vault.
7. **Encerre com a linha de resultado.** A última linha da resposta é `RESULTADO: verify concluido - <bloqueantes corrigidos N, atencao N>`. Termine nessa linha, sem chamar o `/task-ship`: as skills do fluxo só rodam quando chamadas de fora. O orquestrador lê essa linha e o estado da nota.
