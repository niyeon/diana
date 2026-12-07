# Vocabulário de forma

Use estes termos exatamente. Uma linguagem consistente é o objetivo.

| Termo | Significado |
|---|---|
| **Módulo** | Qualquer coisa com interface e implementação: função, classe, pacote, fatia que atravessa camadas. |
| **Interface** | Tudo o que o chamador precisa saber para usar o módulo corretamente: assinatura, invariantes, ordem de chamada, modos de erro, configuração obrigatória, desempenho. Não é só a assinatura. |
| **Implementação** | O código dentro do módulo. |
| **Profundidade** | Quanto comportamento o chamador ou o teste acessa por unidade de interface que precisa aprender. Um módulo **profundo** tem muito comportamento atrás de uma interface pequena. Um módulo **raso** tem interface quase tão complexa quanto a implementação. Evite módulos rasos. |
| **Seam** | Lugar onde o comportamento pode ser trocado sem editar o código daquele lugar. É onde fica a interface. Onde pôr o seam é uma decisão própria. |
| **Adapter** | Coisa concreta que satisfaz a interface num seam, como um repositório MongoDB ou um fake em memória. |

## Regras

- **Teste da exclusão:** imagine apagar o módulo. A complexidade some? Ele só repassava. A complexidade reaparece em vários chamadores? Ele se paga.
- **A interface é a superfície de teste:** o chamador e o teste passam pelo mesmo seam. O teste precisa passar por trás da interface? A forma do módulo provavelmente está errada.
- **Um adapter é um seam hipotético. Dois adapters são um seam real.** Crie seam só onde algo varia.
- **Profundidade é propriedade da interface:** um módulo profundo pode ter partes pequenas por dentro. Elas só não fazem parte da interface.

## Para facilitar o teste

1. **Receba as dependências, não as crie.** `processar(pedido, gateway)` é testável. `new Gateway()` dentro da função não é.
2. **Retorne um resultado e evite efeito colateral.** `calcularDesconto(carrinho): Desconto` é testável. `aplicarDesconto(carrinho): void`, que altera o carrinho, é menos.
3. **Interface pequena.** Menos métodos e menos parâmetros dão menos testes e um setup mais simples.
