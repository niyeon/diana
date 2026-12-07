# Retomada depois de parada de "o que"

Leia este arquivo quando a entrada é uma nota com `status: bloqueada` por parada de "o que" (caso 1 de `../../task-comum/regras.md`). Um estágio posterior descobriu que cumprir a `Definicao de pronto` exige mudar o Contrato, o escopo ou o produto.

1. Retome essa nota. A nota e o ID continuam os mesmos.
2. Leia a linha `Parada` para saber o que mudou.
3. Crie a lista de tarefas só com os passos 1, 3, 5, 6, 7 e 9.
4. **Passo 3:** investigue só o que o problema tocou. Inclua os Consumidores do campo, se o problema mexe num campo.
5. **Passo 5:** entreviste só a fronteira afetada: o `Contrato`, a `Definicao de pronto` e o que depende deles.
6. **Passos 6 e 9:** iguais ao caminho normal.
7. **Passo 7:** não rode os itens 1 e 2, que definem o ID e criam a nota. Atualize a nota existente e reescreva a linha `plan` do `Registro de etapas`. Os itens 3 a 7 valem igual.
8. Ao terminar, marque `status: ativa` e `estagio: plan`. As linhas antigas do `Registro de etapas` ficam até cada estágio concluir de novo.

O próximo passo é o usuário aprovar o Design de novo, com `/task-design <nota>`.
