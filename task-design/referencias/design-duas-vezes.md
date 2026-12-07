# Design duas vezes

Leia este arquivo quando a forma é difícil de reverter: schema, contrato de API usado por outro sistema, dono de um dado ou migração. Para o resto, as duas formas do passo 4, esboçadas por você, bastam.

A primeira ideia raramente é a melhor.

## Passos

1. **Enquadre o problema** para o usuário: as restrições que qualquer interface precisa cumprir, as dependências e um esboço ilustrativo, que não é uma proposta. Mostre e continue. O usuário lê enquanto os subagentes trabalham.
2. **Dispare 3 subagentes em paralelo**, cada um em contexto novo. Todos recebem o mesmo brief técnico: arquivos, acoplamentos, o que fica atrás do seam, o vocabulário de `vocabulario.md` e os termos do glossário. Cada um recebe uma restrição diferente:
   - A: "Minimize a interface: 1 a 3 pontos de entrada."
   - B: "Maximize a flexibilidade: suporte muitos casos de uso."
   - C: "Otimize para o chamador mais comum: o caso padrão deve ser trivial."
3. Cada subagente entrega:
   1. a interface: tipos, métodos, parâmetros, invariantes, ordem e modos de erro;
   2. um exemplo de uso pelo chamador;
   3. o que a implementação esconde atrás do seam;
   4. as dependências e os adapters;
   5. os trade-offs: onde a interface rende muito e onde rende pouco.
4. **Apresente uma forma por vez.** Depois, compare as três por profundidade, por localidade, ou seja, onde a mudança se concentra, e pela posição do seam.
5. **Recomende** uma, ou um híbrido se partes combinarem bem. Seja direto: o usuário quer uma leitura forte, não um cardápio. A decisão é do usuário.
6. Registre na nota as três formas, uma linha cada, e o motivo da escolha. Avalie se cabe uma decisão de arquitetura no vault, pelas três condições do passo 7 do `SKILL.md`.
