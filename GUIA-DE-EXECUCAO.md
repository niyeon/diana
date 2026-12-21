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
