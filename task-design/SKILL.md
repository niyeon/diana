---
name: task-design
description: Estágio 2 (Design) do fluxo Diana. Define como construir uma task já planejada, sem código de produção, e termina com a última aprovação do usuário antes do PR.
argument-hint: <caminho da nota da task no vault>
disable-model-invocation: true
---

# Task Design

Você conduz o Design: definir a estrutura antes da implementação. A entrada é a nota que saiu do `/task-plan`. A saída é a seção `## Design` dessa nota, aprovada pelo usuário, que o `/task-build` executa.

```
1 Ler -> 2 Prototipar -> 3 Nomear -> 4 Dar forma -> 5 Plano de testes -> 6 Etapas -> 7 Aprovar
        (só com pergunta) (glossário    (2 formas,     (1 teste por        (até 7, cada
                           -> código)    escolher 1)    frase)              uma verde)
```

## Princípios

- **O Plan decidiu O QUE, o Design decide COMO.** O Design mostra que o Plan está errado, por um critério impossível, um escopo grande demais ou uma pergunta de produto sem decisão? Pare e volte ao `/task-plan`. Não mude o Plan sem registro. A única exceção é o Contrato, no item abaixo.
- **O Contrato é fixo.** A forma do código pode ser qualquer uma que cumpra o Contrato e as frases. Mudar um item do Contrato é mudar o QUE, e isso exige o OK do usuário na própria nota:
  1. marque o item `(alterado em AAAA-MM-DD no Design, aprovado por <humano>)`;
  2. atualize as frases e o `Plano de testes` que dependem dele;
  3. siga as regras do Contrato do passo 5 do `/task-plan`;
  4. item que tira ou muda campo: siga também "Consumidores do campo", do passo 3 do `/task-plan`.
- **Os fatos são seus, as decisões são do usuário.** É a mesma regra do Plan.
- **Escreva só código descartável. O código de produção é do Build.** O protótipo vive numa branch descartável. Na nota, um trecho curto de tipo ou de assinatura vale quando descreve a decisão melhor que o texto.
- **Siga o precedente.** O projeto já resolve algo parecido? Use o mesmo padrão, a menos que haja motivo registrado para não usar.
- **Nenhum passo some em silêncio.** Passo que não se aplica fica como `skip: <motivo>`.
- **O tamanho do Design acompanha o risco.** Fix focado ou ajuste pequeno: o passo 2 é `skip`, o passo 4 tem uma forma só com o motivo de não haver alternativa, e o Design inteiro cabe em poucas linhas.

## Antes de começar

- **Contexto do projeto:** leia a memória do agente e o `CLAUDE.md`. Deles vêm os caminhos, as convenções e os comandos de teste.
- **Ferramentas:** sincronize o vault e escreva as notas com as mesmas skills de ferramenta do `/task-plan`.

## 0. Conferir a entrada

Pare e explique o motivo quando:

- a nota não tem `estagio: plan` concluído, ou o entendimento não foi confirmado: o próximo passo é o `/task-plan`;
- o `tamanho` é `epico` ou `mapa`: o Design é feito em cada nota-filha com `tamanho: task`;
- o tipo é `investigacao`: não há Design.

Alguma nota de `depende-de` não está `concluida`? Avise e pergunte ao usuário se continua.

Crie a lista de tarefas com os passos 1 a 7.

## 1. Ler a nota

1. Esta sessão pode continuar a conversa do Plan, numa task pequena, ou ser nova. Em sessão nova, a nota é a única fonte: leia a nota, o glossário e o `CLAUDE.md` do subprojeto.
2. Confira se a nota ainda é verdadeira. Ache por busca as peças citadas e veja os commits nelas desde a data do Plan. Algo mudou: registre e avalie se afeta a task.
3. **Nota que voltou do Plan** com Design já aprovado, por parada de "o que" (caso 1 de `../task-comum/regras.md`): revise a seção existente em vez de recomeçar. Marque cada etapa que mudou com `[alterada em AAAA-MM-DD]`, no formato de `templates/design.md`, e peça a aprovação de novo no passo 7. O que o Build refaz está em "Build retomado", no mesmo `regras.md`.
4. Liste as `Perguntas em aberto` que o Design precisa resolver.

## 2. Prototipar

O protótipo existe para responder **uma pergunta**. Sem pergunta: `skip: sem pergunta aberta`.

| Pergunta | Ramo | Apoio |
|---|---|---|
| "Como deve parecer?" Tela, layout, densidade. | UI | `referencias/prototipo-ui.md` |
| "Essa regra ou esse modelo de estados aguenta os casos?" | Lógica | `referencias/prototipo-logica.md` |
| "Qual opção é mais rápida?" ou "Funciona com essa biblioteca?" | script mínimo que mede ou mostra o resultado | — |

- Ajuste pequeno de tela: um mockup único basta, com `skip: ajuste pequeno, mockup unico`.
- O protótipo fica na branch `prototype/<ID>`, nunca na main. Ele nunca vira código de produção direto: o Build reescreve.
- Registre na nota a pergunta, as variantes, a escolha com o motivo e o link da branch.
- Escolha de produto ou de preferência é do usuário. Mostre as variantes e espere.

## 3. Nomear

1. Leve os termos do glossário para os nomes no código: tipos, funções, rotas, coleções e componentes.
2. Siga a convenção de nomes que o projeto já usa.
3. Termo novo do domínio, fora do glossário: proponha a definição, confirme com o usuário e atualize o glossário.
4. Dê um nome só a cada conceito.
5. Na nota, siga "Nomes e caminhos na nota" de `../task-comum/regras.md`.

## 4. Dar forma

Leia `referencias/vocabulario.md` antes deste passo.

1. **Rastreie** os módulos e os sistemas que a mudança toca.
2. **Nomeie primeiro a forma dos dados:** tipo, estrutura, máquina de estados ou tabela. Regra espalhada em vários `if` é sinal de estrutura que falta.
3. **Esboce duas formas** diferentes: tipos, assinaturas, onde fica cada módulo e onde ficam os seams. Pode ser texto curto ou trecho de assinatura.
4. **Escolha** a forma em que:
   - cada estado tem um dono só;
   - cada tarefa tem um jeito só de ser feita;
   - o chamador precisa saber o mínimo, com interface pequena e módulo profundo;
   - o teste passa pela mesma interface que o chamador usa.

   Aplique o teste da exclusão a cada módulo novo. Apagar o módulo faz a complexidade sumir? Então ele só repassa: remova.
5. **Decisão sem volta**, como schema, contrato de API usado por outro sistema, dono de um dado ou migração: use `referencias/design-duas-vezes.md` em vez de esboçar sozinho.
6. Registre a forma escolhida e a descartada, cada uma com o motivo em uma linha.

## 5. Plano de testes

1. **Escolha os seams de teste.** Prefira os que já existem e teste no nível mais alto possível. Quanto menos seams, melhor. O ideal é um.
2. **Escreva um teste por frase da `Definicao de pronto`, com o título igual à frase.** Para cada frase, defina o nível (unidade, integração ou e2e), o seam e o dado de entrada. Frase `nao se aplica` não gera teste.
3. Item do Contrato que nenhuma frase cobre, como log gerado ou campo gravado: acrescente a verificação à frase mais próxima ou crie um teste próprio.
4. **Teste o comportamento, não a implementação.** O teste verifica o que o chamador observa. Ele quebra quando o comportamento quebra e continua passando quando só o interno muda.
5. **Comprovação no app:** para cada critério, escreva uma linha de como o Verify vai comprovar no aplicativo real: tela, ação e resultado esperado.
6. Ajuste pelo tipo:
   - `fix`: o teste de reprodução do Plan é o primeiro teste. Decida se o script de `.scratch` vira teste definitivo ou se o teste é reescrito no seam certo. Inclua o teste de não regressão.
   - `refatoracao`: a trava de comportamento é a etapa 1, antes de qualquer mudança de estrutura. Ela é um teste de caracterização, um snapshot ou uma comparação antigo x novo. Os testes existentes não mudam.
   - `feature`: um teste por critério `quando/entao`, incluindo erro e permissão. Siga o padrão de teste do precedente.

## 6. Etapas

1. **No máximo 7 etapas de trabalho.** Precisa de mais? A task é grande demais: volte ao `/task-plan` e divida em épico.
2. Ordene assim:
   1. remoção de código morto e refatoração prévia: "torne a mudança fácil, depois faça a mudança fácil".
      - No `fix`: a) refatoração prévia, se houver, com os testes verdes; b) teste de reprodução, vermelho de propósito; c) correção.
      - Na `refatoracao`, a etapa 1 é a trava.
   2. a parte de maior risco ou incerteza;
   3. o resto.
3. Cada etapa diz **o que muda**, **onde** (o módulo, pelo nome) e **qual teste fica verde** ao fim dela.
4. **Changelog:** o tipo da mudança entra no changelog do projeto, segundo o contexto do projeto? Então a última etapa é o item, sem teste. É uma linha para o usuário final, no formato do projeto, com commit `docs(changelog): <assunto>`. A etapa diz: conferência no Verify.
5. Cada etapa termina com os testes da etapa e dos módulos tocados verdes. A exceção é o commit do teste de reprodução no `fix` ("Por tipo" do `/task-build`). Teste, lint e build fazem parte de cada etapa, não são etapas separadas.

Uma etapa bem escrita é uma instrução clara para o subagente do Build.

## 7. Escrever e aprovar

1. Preencha a seção `## Design` da nota com `templates/design.md`.
2. **Decisão de arquitetura:** só quando é difícil de reverter, surpreende sem contexto e resulta de um trade-off real. Ela entra na aprovação única e só é registrada no vault com o OK do usuário. Se ela substitui uma decisão antiga, cubra o que continua valendo da antiga e cite a abordagem antiga em "Opções consideradas", com o motivo do abandono. Com isso, o Close apaga a antiga. Decisão que não cumpre as três condições fica só na nota da task, de propósito.
3. **Aprovação única.** Numa mensagem só, mostre:
   - a forma escolhida e a descartada, em 2 a 4 linhas;
   - a tabela do plano de testes;
   - a lista de etapas;
   - os protótipos e as escolhas, se houver;
   - a decisão de arquitetura proposta, se houver.

   Diga que esta é a **última aprovação do usuário antes do PR** e pergunte: "Aprova forma, testes e etapas?". Ajuste até o usuário aprovar.
4. Atualize o frontmatter com `estagio: design` e `atualizado`. Escreva a linha `design` no `Registro de etapas`, no formato do template da spec.
5. Confira a nota ("Conferir a nota" de `../task-comum/regras.md`).
6. Sincronize o vault.

## Saída e handoff

- [ ] Perguntas em aberto do Plan resolvidas ou registradas como fora do escopo.
- [ ] Forma escolhida e descartada registradas.
- [ ] Todo critério de pronto tem comprovação no app.
- [ ] Cada etapa tem o teste que fica verde nela.
- [ ] Aprovação do usuário.
- [ ] Nota conferida e vault sincronizado.

O próximo passo é `/task-build <nota>`, numa **sessão nova**. A nota é o handoff: o Build não precisa desta conversa. Do Build em diante o fluxo segue sem o usuário: o orquestrador chama Build, Verify e Ship, um estágio por sessão, até abrir o PR.
