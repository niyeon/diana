# Como escrever uma skill da Diana

Escreva para que o agente siga o mesmo processo em toda execução e para que o mantenedor entenda na primeira leitura. As regras marcadas *escolha da Diana* não vêm das referências.

## Estrutura

1. **Propósito primeiro.** A skill abre com o que ela entrega e por quê, em 2 ou 3 linhas. Depois vêm os passos. *Escolha da Diana.*
2. **Caminho principal limpo.** No arquivo da skill fica o que todo caso usa. O que só alguns casos usam vai para um arquivo de apoio, quando um ponteiro com condição basta para o agente chegar lá. Exemplos: reentrada, repositório sem PR, código de saída raro.
3. **Um conceito, um lugar.** Definição, regra e exceção comum do mesmo conceito ficam sob o mesmo título. A exceção de caso raro vai para o apoio, e o ponteiro fica junto do conceito.
4. **Ponteiro com condição.** Aponte só para arquivo que o agente vai abrir e diga quando abrir. Exemplo: "Task de repositório sem PR: leia `referencias/sem-pr.md`." Uma remissão como "ver passo 4.4 de outra skill" vira a regra no lugar único dela, na skill ou em `task-comum/regras.md`.
5. **Critério de conclusão verificável.** Cada passo termina numa condição que o agente confere. Escreva "todo item do Contrato tem linha no Plano de testes", não "plano revisado".
6. **Tabela para consulta por chave.** Use tabela quando o agente procura uma linha por caso, estágio ou limite. Regra solta com condição e ação é frase. *Escolha da Diana.*

## Frases

7. **Uma instrução por frase**, no imperativo. A condição vem antes da instrução, e o caso comum vem antes do raro.
8. **Frase curta.** Divida a instrução com mais de 20 palavras e a outra frase com mais de 25. Use ponto, não ponto e vírgula.
9. **Diga o que fazer.** Escreva o comportamento esperado. Proibição fica só para guarda dura, como merge, force push e dado real, e vem junto com o que fazer no lugar.
10. **Palavra-guia em vez de explicação.** Use um termo que o modelo já conhece e repita o termo, não a explicação. Exemplos: *portão*, *vermelho*, *Contrato*, *fatia vertical*.
11. **Um nome por coisa**, em todo o repositório.
12. **Parêntese com frase gramatical completa.** Na dúvida, escreva outra frase.
13. **Português com acento, formato de máquina sem acento.** *Escolha da Diana.* O que um script ou o orquestrador lê fica exatamente como no template: a linha `RESULTADO`, o assunto de commit `<ID>: <rótulo>`, as linhas do `Registro de etapas`, os títulos de seção da nota, as chaves e os valores do frontmatter e a saída dos scripts. No texto, escreva esses nomes em fonte de código, iguais ao template: `Execucao`, `Definicao de pronto`.

## Poda

14. **Frase que não muda o comportamento sai.** Se o modelo já faz aquilo sem a frase, ela só custa atenção. Apague a frase inteira. Na dúvida, decida pela simulação do `CONTRIBUTING.md`, não por debate.
15. **O ambiente é fonte.** Não repita o que o agente acha olhando, como `package.json`, configuração e `--help`. Escreva o que ele não acha: a convenção não escrita e o motivo de uma escolha.
16. **Descrição de uma linha.** As skills da Diana têm `disable-model-invocation: true`, então a descrição é para o humano.

## Fontes

- Matt Pocock, `writing-for-agents` e `SKILL-MECHANICS.md`: escada de informação, divulgação progressiva, co-locação, critério de conclusão, palavra-guia, negação, no-op decidido pela execução, ambiente como fonte, descrição de skill invocada pelo usuário. <https://github.com/mattpocock/skills> (`skills/productivity/writing-for-agents/`).
- pstack, `technical-writing`: regras de frase do ASD-STE100 (uma instrução por frase, condição antes do passo, frase curta, um nome por coisa) e do Global English (parêntese como unidade gramatical completa, ponto em vez de ponto e vírgula). <https://github.com/cursor/plugins> (`pstack/skills/technical-writing/SKILL.md`).
