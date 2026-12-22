# Guia de execução da Diana v2

As skills definem entrada, evidência, saída e quando parar. Quem conduz (pessoa ou orquestrador) escolhe conversas, agentes, modelos, diretórios, worktrees e chamadas. Perfis de modelo por papel são configuração do executor: se o par pedido não existir, relate; não substitua em silêncio. Este guia não cria automação, não libera escrita, não substitui validação e não é necessário ler em cada etapa.

## Piloto manual

Siga o primeiro fix no [README](README.md). A mesma nota permanece durante todo o fluxo.

## Contrato de orquestração

- Mantenha uma nota canônica, com caminho explícito e uma raiz de trabalho indicada, repositório/subprojeto e base identificados. Em outra worktree, verifique pela origem canônica que a revisão da nota, da mãe e das dependências é a vigente; uma cópia antiga pode ser internamente válida. Confirme que candidato e evidências realmente estão acessíveis e pertencem à execução. Histórico de chat ou HEAD igual não transportam arquivos. Não eleja outro caminho nem junte cópias divergentes.
- Plan só fornece a entrada de Design após acordo vigente. Design só fornece a entrada do Build após prontidão v2 gravada e conferida. Não trate texto escrito, recibo antigo ou resposta de ferramenta ausente como sucesso.
- Build devolve candidato e provas por ID na nota, ou uma saída de bloqueio, ou já resolvido na base sem edição. Só chame Verify para candidato pronto. Bloqueios dizem onde retomar: entrada/ambiente, Design para direção, Plan para acordo. Quem executa Build mantém a implementação principal; ajuda auxiliar não é repasse da construção.
- O integrador não exige uma declaração de modo para conferir a entrada do Build. Sem campo, vale o padrão autorizado do projeto; no Acordo, use Modo: só local se o Plan restringir a entrega a este PC. Modo: PR pode registrar uma decisão explícita, sem dispensar autorização. O modo reportado pelo integrador não é permissão de envio. Mudar a entrega combinada exige voltar ao Plan; se só mudou a direção técnica, não repita o aceite por rotina.
- Veja o veredito de Verify: se pedir correção dentro do acordo, obtenha novo candidato por Build e nova prova sobre ele. Se mudar o acordo, reabra só o ponto afetado de Plan. Ship recebe somente a liberação vigente e os alvos exatos de Verify, com modo autorizado. Nunca selecione o primeiro retorno do Build pelo HEAD se Verify comprovou outra árvore. Se há dúvida sobre o candidato acessível, não publique.
- O fluxo termina no Ship, com um recibo por alvo. O merge continua humano. Para uma dependência liberar trabalho, confira o resultado integrado na base acordada ou comprovadamente presente na cópia local que será usada; envio, rascunho ou CI verde não comprovam integração.

## Épicos e dependências no integrador

Para uma task avulsa sem dependências, os comandos continuam iguais. Use uma única cópia e guarde as notas juntas em `.diana/notes/`, fora do versionamento. Os recibos pertencem à cópia que os emitiu.

1. Prepare a mãe com `tamanho: epico`, em Plan, e liste as filhas de implementação em uma seção própria. Registre a Revisão do Épico separadamente na mãe, com responsável e dependências.

   ```md
   ## Filhas
   - LAB-01
   - LAB-02
   ```

2. Nas duas tasks, indique `pai: EP-01` se a mãe for `EP-01.md`. Se a segunda precisar da primeira, escreva `depende-de: LAB-01` em LAB-02. Deixe vazio onde não houver dependência. Filhas dependem de irmãs e tasks avulsas podem depender de outras avulsas do mesmo projeto. Use os IDs completos, separados por vírgula, sem ciclos.
3. Use `proposta` e `aprovar` na mãe. Confira o acordo comum, os objetivos, critérios e dependências das filhas na mesma confirmação. O modo da mãe vale onde a filha não declara modo. A filha não pode liberar PR contra uma restrição local. Uma mudança no acordo comum ou na divisão exige atualizar o aceite na mãe. Registros de execução e revisão ficam fora do acordo.
4. Na task a executar, atualize `base` para o HEAD completo da cópia. Para cada dependência direta concluída, mantenha na nota de origem `status: concluida` e uma linha `Commit: <SHA completo>` em `## Entrega`. Use o commit integrado na base, inclusive após squash, ou o commit local que contém o resultado autorizado. Se já estava resolvido, indique o commit verificado sem criar outro.
5. Confira o resultado necessário na base atual. Em `## Evidencias` da consumidora, escreva uma linha por dependência, por exemplo `LAB-01 @ <HEAD completo>: listagem vazia exibiu 0 itens no teste da CLI`. Substitua os marcadores pelos hashes reais. O integrador confere ancestralidade e vínculo da prova com a base. Quem executa o Design confere o comportamento, inclusive se uma alteração posterior desfez o resultado.
6. Rode `design` e `conferir-build` na filha. O Design registra o vínculo com o aceite da mãe. Se a base ou as evidências mudarem, revalide o que foi afetado antes de registrar o Design novamente. A mãe nunca entra no Build.
