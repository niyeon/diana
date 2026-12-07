# Repositório sem PR

Leia este arquivo quando a task é de um repositório sem PR. Esse repositório publica direto na branch principal, pela ferramenta do projeto. O contexto do projeto diz quais são. Os passos do `SKILL.md` continuam valendo, com os ajustes abaixo. Não há branch da task, push, PR nem CI.

A branch principal desse repositório só não conta como protegida para a ferramenta de publicação do projeto. Todo commit ou push nela passa por essa ferramenta.

1. **Entrada (passo 0):** confira que a branch atual é a principal.
2. **Estado (passo 1):** no lugar dos itens 1 a 4, confira que só os arquivos listados na seção `Execucao` estão alterados. Faça o item 5 (segredo).
3. **Passos 2, 4, 5 e 6:** `skip: repositorio sem PR`. Confira o changelog (passo 3) só se o contexto do projeto pedir.
4. **Publicar:** rode a ferramenta do projeto com exatamente os arquivos da seção `Execucao` e a nota da task. Use a mensagem de commit que o vocabulário do projeto define para o estágio `ship`.
   - Erro de validação: corrija e rode de novo.
   - Conflito: pare no caso 6.
   - Recusa: pare no caso 7.
5. **Nota (passo 7):** `estagio: ship`. Na seção `## Entrega`, escreva "publicada no commit <hash>", sem PR. Os itens 3 a 5 do passo 7 valem igual.
6. **Lições (passo 8):** iguais às do caminho com PR.
7. **Fechar:** sem merge a esperar, o orquestrador chama o `/task-close <nota>` logo depois. Deixe essa chamada para ele e encerre com `RESULTADO: ship concluido - publicada no commit <hash>`.
