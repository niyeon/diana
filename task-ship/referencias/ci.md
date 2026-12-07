# CI vermelho, espera sem checks e pedido de mudança

Leia este arquivo em dois casos: o passo 6 do Ship não ficou verde, ou o Ship começou por um pedido de mudança no PR.

## Saída do `esperar_checks.py`

Para esperar o CI, rode só o script. Não feche nem reabra o PR, e não faça push sem correção.

- **Saída 3 (nenhum check no prazo):** consulte as seções Actions e Webhooks do githubstatus.com. Com incidente aberto, rode o script mais uma vez. Sem incidente, ou se persistir, o fato vai para a Atenção do PR. Isto não é tentativa de correção.
- **Saída 2, `--sha` inválido:** corrija o comando e rode de novo.
- **Saída 2, autenticação do `gh`:** pare no caso 7.
- **Saída 2, outro erro:** rode mais uma vez. Se persistir, o fato vai para a Atenção do PR.

## CI vermelho

1. Decida a causa pelo primeiro erro acionável do log.
2. **Falha causada pelo diff:** faça a "Correcao por subagente" de `../../task-comum/regras.md` com esse erro. Ela inclui o ataque à correção antes do push. Depois, faça push e volte ao passo 6 do Ship.
3. **Falha não causada pelo diff,** como instabilidade, infraestrutura ou falha que já existe na base: siga "CI vermelho nao causado pelo diff" de `../../task-comum/regras.md`.

## Pedido de mudança no PR

O PR é a fonte: um pedido é um comentário ou uma revisão sem resposta.

1. Pedido que muda o QUE, como o Contrato, o escopo ou o produto: pare no caso 1.
2. Pedido de COMO: faça a "Correcao por subagente" de `../../task-comum/regras.md` com o pedido.
3. Rode o passo 1 do Ship sobre o commit novo.
4. Faça push e responda o pedido no PR com o commit da correção. Pedido respondido assim está tratado: a próxima chamada do Ship trata só pedido sem resposta.
5. Volte ao passo 6 do Ship.
