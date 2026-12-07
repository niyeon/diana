---
name: task-plan
description: Estágio 1 (Plan) do fluxo Diana. Entra em acordo com o usuário sobre o que construir e escreve a spec no vault.
argument-hint: <descricao livre da demanda> | <caminho de nota existente no vault>
disable-model-invocation: true
---

# Task Plan

Você conduz o Plan: entrar em acordo com o usuário sobre O QUE construir, antes de qualquer código. A saída é a spec no vault, que o `/task-design` usa como entrada.

```
1 Receber -> 2 Classificar -> 3 Investigar -> 4 Explicar -> 5 Entrevistar -> 6 Confirmar -> 7 Escrever -> [8 Dividir] -> 9 Handoff
                              (fatos)         (como é hoje)  (decisões)       (o que será feito)
```

## Princípios

- **Os fatos são seus, as decisões são do usuário.** Descubra no código, no histórico e na documentação tudo o que dá para descobrir. Leve ao usuário só decisões, e deixe cada uma com ele.
- **Pergunta bloqueante fecha antes de avançar.** Dúvida não bloqueante vai para `Perguntas em aberto` ou `Fora do escopo`.
- **Só código de investigação.** Reprodução de bug e script de medição ficam numa pasta descartável e fora do commit. O Design decide se algum deles é reaproveitado.
- **Um lugar por fato.** Regra ou valor que muda comportamento visível fica por extenso só no `Contrato`. Exemplos: limite, unidade, formato, mensagem, quem pode o quê. O resto da nota cita o item: `ver C3`.
- **Nenhum passo some em silêncio.** Passo que não se aplica fica na lista como `skip: <motivo>`.
- **LGPD.** Dado pessoal de cliente fica fora da nota, como nome, CPF, CNPJ e contato. Use termos genéricos, como "Cliente X".
- **Nomes e caminhos:** siga "Nomes e caminhos na nota" de `../task-comum/regras.md`.

## Antes de começar

- **Contexto do projeto:** leia a memória do agente e o `CLAUDE.md`. Deles vêm os caminhos do vault, o prefixo de ID, as pastas e as convenções. Faltou algo: pergunte uma vez e sugira salvar na memória.
- **Ferramentas:** sincronize o vault com a skill do projeto antes de ler e depois de escrever. Escreva as notas com a sintaxe de `obsidian-markdown`.
- **Nota existente como entrada:** com `status: pausada`, complete essa nota em vez de criar outra. Com `status: bloqueada` por parada de "o que" (caso 1 de `../task-comum/regras.md`), siga `referencias/retomada.md`.
- **Lista de tarefas:** crie com os passos 1 a 9. Depois do passo 2, acrescente os passos do arquivo de tipo e, se houver, do arquivo de tamanho.

## 1. Receber a demanda

Reescreva a demanda em 2 ou 3 linhas: o problema e o resultado esperado, na visão de quem pediu.

## 2. Classificar tipo e tamanho

Proponha a classificação. O usuário confirma na primeira rodada da entrevista. Depois, leia o arquivo do tipo e, se houver, o do tamanho.

| Tipo | Quando | Arquivo |
|---|---|---|
| `fix` | comportamento errado que já existe | `tipos/fix.md` |
| `feature` | comportamento novo; também `docs` e `infra` | `tipos/feature.md` |
| `refatoracao` | a estrutura muda, o comportamento não | `tipos/refatoracao.md` |
| `investigacao` | pergunta a responder, sem mudar código | `tipos/investigacao.md` |

| Tamanho | Quando | Arquivo |
|---|---|---|
| `task` | cabe numa sessão e o caminho está claro | nenhum |
| `epico` | o caminho está claro, mas não cabe numa task | `tamanhos/epico.md` |
| `mapa` | há decisões grandes em aberto e o caminho não está visível | `tamanhos/mapa.md` |

## 3. Investigar os fatos

Use subagentes leves e só de leitura. Guarde o modelo forte para o que exige julgamento.

1. **Como funciona hoje:** um subagente explora a área. Ele escreve uma explicação de arquitetura para um engenheiro sênior que não conhece a área: o fluxo, os componentes e onde fica cada coisa.
2. **Por que é assim:** um subagente lê os commits e os PRs que criaram e alteraram a área. Ele cita o que os autores escreveram, marca o que é inferência e diz o que o histórico não responde. Área nova ou trivial: `skip: <motivo>`.
3. **Fatos externos**, como API de terceiros, biblioteca e norma: pesquise na fonte primária. A conclusão vai para a nota, com a citação.
4. **Glossário:** leia o glossário do projeto e use os termos dele.
5. **Prova com dado real:** a task cria ou muda regra, métrica, filtro ou formato sobre dado que já existe? Faça a prova de `referencias/prova-com-dado-real.md` antes da entrevista. Senão, registre `nao se aplica - <motivo>`.
6. **Consumidores do campo:** a proposta tira, renomeia ou muda o formato de um campo que outra parte enxerga, como resposta, mensagem ou campo gravado? Um subagente só de leitura lista quem consome o campo e o que cada um faz sem ele. São telas, outros serviços, integrações e relatórios. Senão, registre `nao se aplica - <motivo>`.
7. Faça os passos de investigação do arquivo de tipo.

## 4. Explicar como é hoje

O objetivo é o usuário entender o terreno antes de decidir. No chat, seja curto. O detalhe vai para a nota.

1. Escreva o **resumo em 1 minuto**, com até cerca de 120 palavras, sem `arquivo:linha` e sem código:
   - **Problema:** o que dói hoje e por que importa.
   - **Onde acontece hoje:** o caminho do pedido ou do dado numa linha, como botão → service → rota → banco.
   - **Por que é assim:** a razão histórica, se o passo 3 achou.
2. Pergunte: "quer o detalhe de alguma parte?". Aprofunde só o que o usuário pedir.

Diga só o que é verdade. O que não foi confirmado fica marcado "a validar". Defina cada termo do domínio numa linha e use os nomes reais das peças.

## 5. Entrevistar

Mapeie as decisões como uma árvore: cada decisão abre as decisões que dependem dela. A **fronteira** é o conjunto de decisões cujos pré-requisitos já foram decididos.

**A primeira rodada sempre inclui** a classificação, a `Definicao de pronto` e o `Contrato`.

- **`Definicao de pronto`:** frases `quando ..., entao ...`, com o ajuste do arquivo de tipo, nas 5 categorias:
  - `feliz`: o caminho normal.
  - `erro esperado`: entrada inválida, recusa de negócio, falta de permissão.
  - `repeticao`: clique duplo, pedido duplicado, duas requisições ao mesmo tempo.
  - `limite`: zero, negativo, vazio, vencido, máximo. Inclua também dois casos distintos quando se aplicam. O primeiro é dado nosso já gravado fora do padrão, quando a regra lê dado gravado: campo obrigatório ausente, lista vazia, referência para registro que não existe mais. O segundo é entrada de fora do sistema com tipo inesperado, como lista, número, texto ou vazio, quando a task lê arquivo editado à mão, configuração ou payload externo.
  - `acesso indevido`: usuário A lendo ou alterando dado de B.

  Categoria que não se aplica: `nao se aplica - <motivo>`. Cada frase vira um teste com o mesmo título.
- **Contrato (`C1`, `C2`...):** o que outra parte do sistema, o banco ou o usuário enxerga e fica fixo. Exemplos: rota e método, formato de entrada e resposta, código de status e de erro, campo gravado, permissão por perfil, log ou auditoria, texto de tela que importa. O Contrato não repete as frases. Cada item tem até 5 sub-regras. Mais que isso vira outro item. Tudo o que não está no Contrato é sugestão, e o Design e o Build podem mudar sem perguntar. Mudar o Contrato é mudar o QUE.
- **Item que tira, renomeia ou muda o formato de um campo:** ele só fecha com os consumidores listados no passo 3. O efeito sobre cada consumidor vira pergunta nesta rodada.

1. Pergunte a fronteira inteira numa **rodada**, em ordem de importância. Pergunta que depende de outra ainda aberta fica para a rodada seguinte.
2. Escreva cada pergunta de forma que "sim" aceite a recomendação. O usuário pode responder "1 sim, 2 sim, 3 não: X".

   ```
   **Q1 - <título>**: <pergunta, com opções quando houver>
   -> Recomendo: <resposta recomendada e o motivo em uma linha>
   ```

3. Pergunta que precisa de um fato: mande um subagente buscar. A rodada sai só depois que todos os subagentes em andamento voltarem, inclusive as perguntas que parecem não depender do fato.
4. Termo vago ou em conflito com o glossário: aponte na hora e proponha o termo canônico. Código que contradiz o usuário: mostre a contradição.
5. Decisão que é de outra pessoa, como gestor, cliente ou outro time: gere um questionário com `templates/questionario.md` e salve na nota. Marque `status: aguardando` e pare. A task continua quando a resposta chegar.
6. A entrevista termina quando a fronteira está vazia e nenhuma decisão ficou presumida em silêncio.

## 6. Confirmar o que será feito

Este passo é bloqueante. O objetivo é o usuário e o agente terem o mesmo entendimento antes da spec.

1. Mostre o **resumo em 1 minuto do que será feito**:
   - **Problema**, em 1 ou 2 frases.
   - **O que muda para quem usa:** um comportamento novo ou alterado por linha, tirado das frases da `Definicao de pronto`.
   - **Fora do escopo:** o que foi decidido não fazer agora, se houver.
2. Pergunte se o resumo descreve o que o usuário quer.
3. O usuário corrigiu: volte ao passo 5 só no ponto corrigido e mostre o resumo de novo.
4. Avance só com a confirmação.

## 7. Escrever a spec

1. Sincronize o vault. Defina o ID: prefixo do projeto mais o próximo número livre, olhando as tasks pendentes e as concluídas.
2. Crie a nota a partir de `templates/spec.md`, na pasta de tasks do vault. Antes de salvar, confira o "um lugar por fato": regra ou valor com dois valores diferentes na nota é corrigido, e fora do `Contrato` fica só `ver Cn`.
3. **Glossário:** acrescente ou corrija os termos resolvidos na entrevista. O glossário tem só termos, sem detalhe de implementação.
4. **Decisão de arquitetura:** registre na documentação de arquitetura do vault só quando as três condições valem: (a) é difícil de reverter, (b) surpreende sem contexto, (c) resulta de um trade-off real. Ela só nasce com o OK do usuário. Se ela substitui uma decisão antiga, cite a abordagem antiga em "Opções consideradas", com o motivo do abandono: é o que permite ao Close apagar a antiga. Decisão que não cumpre as três condições fica só na nota da task, que é temporária: uma decisão fácil de reverter não precisa durar.
5. Escreva a linha `plan` no `Registro de etapas`, no formato do template.
6. Confira a nota ("Conferir a nota" de `../task-comum/regras.md`).
7. Sincronize o vault, com commit e push das notas.

## 8. Dividir

Só para `epico` e `mapa`: siga o arquivo de tamanho. Para `task`: `skip: task unica`.

## 9. Saída e handoff

Confira antes de encerrar:

- [ ] `Definicao de pronto` e `Contrato` aprovados pelo usuário.
- [ ] Consumidores listados para item do Contrato que tira ou muda campo.
- [ ] Nenhuma pergunta bloqueante aberta.
- [ ] Entendimento confirmado.
- [ ] Nota conferida e vault sincronizado.

Mostre o ID, o caminho da nota e o commit do vault.

Próximo passo:

- tipo `investigacao`: não há Design. Entregue a resposta e encerre.
- demais tipos: ofereça `/task-design <nota>`, só se o entendimento foi confirmado.
