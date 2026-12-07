# Repositório sem PR

Leia este arquivo quando a task é de um repositório sem PR. Esse repositório publica direto na branch principal, pela ferramenta do projeto, como um vault de documentação com script de sincronização. O contexto do projeto diz quais são. Os passos do `SKILL.md` continuam valendo, com os ajustes abaixo.

1. **Sem branch da task.** Trabalhe na branch principal, só nos arquivos da task. As regras "trabalhe só na branch da task" e "nunca em `main` ou outra branch protegida" não valem aqui, porque o contexto do projeto declara esse repositório assim.
2. **Antes de começar,** rode a sincronização de entrada da ferramenta (pull).
3. **Sem commit por etapa.** As mudanças ficam no working tree. Quem publica é o `/task-ship`, pela ferramenta do projeto.
4. **Registre cada etapa na seção `Execucao`:** o teste que ficou verde e os arquivos alterados.
5. **Liste na seção `Execucao` todos os arquivos que a task alterou ou criou.** O Ship publica exatamente essa lista.

O resto vale igual: TDD, conferência do líder, limpeza e "Quando parar".
