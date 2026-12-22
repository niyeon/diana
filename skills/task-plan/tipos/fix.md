# Fix

Há evidência de que o comportamento deveria funcionar e não funciona. Fix pede correção; investigação aqui é um procedimento, não uma troca automática de tipo.

1. Capture o menor caso que ainda falha pelo sintoma relatado, na mesma superfície. Erro de setup não é o sintoma. Registre pré-condição, comando ou roteiro e resultado observado.
2. Isole a causa que importa para delimitar a correção. Se um teste barato já resolve, não invente hipóteses. Se há opções plausíveis, faça checagens discriminantes; em intermitência torne a ordenação repetível quando possível.
3. Registre comportamento corrigido e não regressão próxima. Se a causa for localizada, a prova simples e não houver mudança sensível de contrato, dados, segurança ou concorrência, limite a investigação à causa e aos efeitos próximos. Não peça aprovação técnica extra.
4. Se o sintoma não se confirma, marque reprodução inconclusiva; se confirma mas não há evidência suficiente para delimitar a causa, marque fix em investigação. Mostre a próxima checagem e não libere implementação no chute.
