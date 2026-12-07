# Tipo: investigação

Uma pergunta a responder, só com leitura. O código não muda.

## Definição de pronto

- A pergunta está respondida com fontes: `arquivo:linha`, commit, PR ou documentação.
- O que é inferência está marcado como inferência.
- O que não foi possível responder está listado.
- A pergunta é uma escolha entre alternativas? A resposta traz uma recomendação com tabela de trade-offs.

## Fluxo

- **Passo 3:** investigue com subagentes. Para "por que é assim", use o histórico.
- **Passo 4:** a explicação é a própria entrega.
- **Passo 5:** entreviste só para delimitar a pergunta: escopo, profundidade e para que serve a resposta.
- **Passo 6:** `skip: investigacao, a explicacao do passo 4 e a entrega`.
- **Passo 7:** salve a resposta na nota da task, no formato abaixo, com `status: concluida`. A nota é temporária, então pergunte ao usuário se a resposta precisa durar. Se precisa, leve ao vault só o que o código não mostra, na nota de arquitetura, com o `Lido em`. Uma escolha entre alternativas que cumpre as três condições vira decisão do vault, com o OK do usuário.

## Formato da resposta

Comece com `Lido em: <hash curto da base lida>`. Depois, estas partes:

- Visão geral
- Conceitos-chave
- Como funciona
- Onde cada coisa fica
- Armadilhas
- Alternativas e trade-offs, com recomendação, se a pergunta é uma decisão

## Investigação que leva a uma mudança

Encerre a investigação sem implementar. Abra uma nova task com `/task-plan`, com o tipo certo (`fix`, `feature` ou `refatoracao`). Copie para `Evidencias da investigacao` da nova nota as conclusões que ela usa, com o ID desta investigação. A nova task não depende de link para esta nota.
