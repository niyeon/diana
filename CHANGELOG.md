# Changelog

## Em desenvolvimento

- O Claude Code pode escolher as cinco etapas conforme o pedido. Plan, Design e Build autorizam a leitura dos próprios arquivos de apoio na instalação global padrão.
- Build explicita a parada antes de editar o produto quando faltam aceite ou direção do Design.

- Instalação global opcional para Claude Code e Codex (Node.js 24 ou superior), com conferência byte a byte e preservação de arquivos existentes.

- Plan recupera da nota mãe os compromissos da filha antes do aceite. Design vincula esclarecimentos aos critérios e Verify consulta essas decisões quando a interpretação pode mudar o veredito.
- Ship confirma na nota a intenção de cada escrita remota antes de executá-la.
- O guia de execução acompanha as cinco skills e o exemplo opcional de modelos. O executor combina sessões, cópias de trabalho e armazenamento das notas com a pessoa. O instalador global substitui o instalador da prévia. O integrador foi removido.
- Plan dimensiona as tarefas pelas provas necessárias. A Revisão do Épico confere o resultado conjunto na base combinada.
- Plan, Design e Verify orientam quando pedir contraponto independente. Design explicita garantias de estado compartilhado e Build confere o alcance das correções.
- Na retomada, Build confere a origem e o estado da parada, inclusive após edição parcial ou conflito técnico devolvido por Ship. O envio continua com Ship.

## v2.0.0-rc.1

Prévia para experimentar a Diana no **Codex Local**. O fluxo agora vai de **Plan → Design → Build → Verify → Ship**, com uma nota de trabalho por tarefa e um único aceite humano. O pacote inclui as cinco skills, o instalador, um integrador local e um guia para rodar o primeiro fix.

### O que mudou

- **Plan:** entende a demanda no contexto do projeto antes de classificá-la. Confirma com você o que muda a entrega e registra o acordo. Uma investigação que só pede uma resposta termina no Plan, sem spec de implementação.
- **Design:** continua obrigatório antes do Build, mas pode ser curto. Registra a direção e como provar cada critério. Não pede outro aceite de rotina se o acordo não mudou.
- **Build:** confere a nota, o acordo e a base antes de editar. Registra a linha de base quando ela é necessária e liga as provas ao candidato exato. Não exige teste vermelho só para cumprir tabela.
- **Verify e Ship:** o Verify libera só o candidato que realmente conferiu. O Ship não repete a verificação: entrega a versão liberada no modo combinado. Em modo local, termina em rascunho; merge continua humano.
- **Instalação:** as cinco skills e os arquivos de apoio são instalados juntos, sem substituir uma instalação existente. A nota fica fora do diff e é passada pelo caminho, sem copiar resumo entre etapas. Sessões, worktrees, modelos e regras de cada projeto ficam com quem orquestra, não com as skills.

### O que não vem da v1

- **Close e Sofia:** a v2 não depende de vault, sincronização ou atualização automática de documentação após o merge. A nota é de trabalho, não documentação permanente do projeto. O pacote não a apaga nem a arquiva automaticamente.
- **Ferramentas antigas:** o pacote não carrega o validador Python da spec da v1, o relatório mensal do vault ou o script antigo de espera do CI. O integrador desta prévia valida a passagem para o Build no piloto local; ele não é um orquestrador nem um publicador.

### O que foi testado

- **Instalação limpa no Windows:** 6/6 testes de instalação e 30/30 do integrador.
- **Piloto numa cópia de um projeto real:** uma correção passou pelas cinco skills no Codex até o rascunho local. A versão entregue tinha os mesmos cinco arquivos conferidos pelo Verify.
- **Regressão das skills:** simulações de fix, feature, refatoração e investigação, mais seis casos de parada e passagem. Isso não equivale a quatro execuções completas em projetos reais.
- **GitHub e CI reais:** em um ensaio separado, com código fictício, o Ship abriu um PR em rascunho. O CI executou 2/2 testes na mesma árvore liberada pelo Verify. Não houve merge. Esse ensaio não habilita publicação pelo integrador local distribuído no pacote.

### Para experimentar

Comece pelo guia rápido em um **clone descartável**, com Node.js 22+, Git e um disco que aceite hard links. Nesta prévia, o integrador cobre uma tarefa local, sem épico nem dependências. **Claude Code CLI, troca de executor e instalação em worktrees vinculadas ainda não foram validados.** Não instale por cima da v1 para fazer o primeiro teste.
