# Tipo: refatoração

A estrutura muda, o comportamento não. A feature acrescenta comportamento e o fix corrige comportamento. A refatoração não faz nenhum dos dois.

## Definição de pronto

- **Comportamento igual:** a trava de comportamento passa antes e depois da mudança.
- **Leitura mais fácil:** um ganho concreto e verificável. "Código mais limpo" não serve. Exemplos: menos camadas entre a chamada e a regra; menos ramificações; wrapper de um só chamador removido; tipo que impede estado inválido.
- Formato das frases:
  - `Quando <entrada ou ação>, entao <mesma saída de hoje>.`
  - `<ganho de leitura mensurável>.`

## Investigação (passo 3)

1. **Mapeie o contrato:** o que os chamadores observam hoje. São as entradas, as saídas, os erros e os efeitos colaterais.
2. **Mapeie a cobertura:** quais testes já cobrem esse contrato. Type check e lint não contam como trava.
3. A cobertura não basta? Registre: "a trava de comportamento é a primeira etapa do Build". O Design define a trava: teste de caracterização, snapshot ou comparação antigo x novo.
4. **Nomeie a estrutura que falta.** Exemplos: máquina de estados no lugar de booleanos espalhados, tabela no lugar de if/else. O Design decide a forma alvo.
5. Liste o código morto e os wrappers que podem sair antes da mudança. Remova antes de acrescentar.

## Regras de escopo

- Bug encontrado durante a refatoração vira task `fix` separada. A refatoração não o corrige.
- Comportamento novo vira task `feature` separada.
- Escreva os dois casos em `Fora do escopo`, com link para a nota nova.
- Refatoração ampla, como renomear ou trocar um tipo usado no projeto inteiro, tem tamanho `epico`. Ela segue a sequência expandir → migrar em lotes → contrair (`tamanhos/epico.md`).
