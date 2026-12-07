# Prova com dado real

Leia este arquivo quando a task cria ou muda regra, métrica, filtro ou formato sobre dado que já existe. A prova testa a premissa contra o dado antes da entrevista. Uma prova que contradiz a premissa muda a proposta antes de ela chegar ao usuário.

1. Dispare um subagente de contexto limpo para rodar a consulta só em leitura.
2. Use uma fonte fora de produção. Produção só entra se o contexto do projeto a define como fonte autorizada.
3. O subagente devolve só número agregado: contagem, mínimo, mediana e máximo. Com menos de 5 casos, devolve só a contagem.
4. A consulta também conta, só no agregado, os registros fora do padrão que a regra vai ler. Isso alimenta a categoria `limite` da `Definicao de pronto`.
5. Registro individual e dado pessoal nunca saem da consulta.
6. Registre na seção `Prova com dado real` da nota: fonte, consulta descrita em palavras, resultado agregado e efeito no plano.

Sem fonte só de leitura disponível: registre `prova indisponivel - <motivo>`.
