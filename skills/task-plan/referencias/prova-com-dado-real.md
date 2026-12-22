# Prova com dado real

Leia este arquivo quando a task cria ou muda regra, métrica, filtro ou formato sobre dado que já existe. A prova testa a premissa contra o dado antes de propor o acordo. Uma prova que contradiz a premissa muda a proposta antes de ela chegar ao usuário.

1. A consulta roda só em leitura, com acesso mínimo à fonte autorizada.
2. Use uma fonte fora de produção. Produção só entra se o contexto do projeto a define como fonte autorizada.
3. A consulta devolve só números agregados: contagem, mínimo, mediana e máximo. Com menos de 5 casos, devolve só a contagem.
4. A consulta também conta, só no agregado, os registros fora do padrão que a regra vai ler. Use os desvios para decidir se o Acordo precisa de um critério de limite.
5. Registro individual e dado pessoal nunca saem da consulta.
6. Registre em Evidências: fonte, consulta descrita em palavras, resultado agregado e efeito no plano.

Sem fonte só de leitura disponível, registre em Evidências o motivo. Se a falta impedir uma decisão agora, indique a próxima checagem em Pendências.
