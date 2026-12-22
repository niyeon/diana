---
name: task-ship
description: Entregar o candidato liberado pelo Verify via PR e CI, ou só como rascunho se o Plan determinou local.
argument-hint: <caminho da nota da task>
disable-model-invocation: true
---

# Ship

Entregue somente o que Verify liberou, no modo acordado. Acompanhe o CI quando houver PR. Nunca faça merge.

## 1. Conferir a liberação

Use o caminho absoluto da nota como informado. Para um caminho relativo, use a raiz combinada com o executor. Se não conseguir resolver o caminho ou abrir a nota, pare e informe o motivo. Não escolha outra nota.

Confira o acordo vigente, o modo autorizado e o veredito pronto do Verify para o candidato exato de **cada alvo**. Sem essa liberação recuperável, não entregue.

- **Parar no Verify** — encerre sem executar Ship.
- **Só local** — produza um rascunho local. Não faça push, não abra PR remoto e não sincronize.
- **PR com CI** — é o padrão quando o projeto e a task autorizam. Se o repositório não usa PR, não presuma modo local. Se o modo estiver indefinido, pare e esclareça no Plan. Publicação direta fica fora deste fluxo.

## 2. Comparar o que vai sair

Prepare a base e o artefato conforme o projeto. Compare o conteúdo real com o candidato liberado, inclusive arquivos novos e removidos. HEAD igual não basta. Não repita a matriz de provas.

- **Mudou apenas o metadado** e o conteúdo é comprovadamente igual? Prossiga sem repetir os testes.
- **Mudou o código ou a árvore de origem?** Pare antes de enviar. Devolva ao Build a versão de partida, a evidência e o limite da mudança. O Build identifica o novo candidato e o Verify revalida as provas afetadas.
- **Mudou o artefato gerado sem mudar o código?** Identifique a versão gerada e sua origem. Solicite ao Verify as provas afetadas nesse artefato. Se o impacto for incerto, descarte a aprovação anterior.
- **Há conflito?** Pare a entrega do alvo. Encaminhe o conflito técnico ao Build. Se mudar o acordo, devolva ao Plan.

Só retome com liberação vigente para a versão exata. Não force push nem contorne hooks, proteções ou checks.

## 3. Entregar

No modo local, salve o rascunho e siga para o registro. Diferencie os testes locais do CI remoto que não rodou.

No modo PR, antes de cada escrita remota, registre a intenção na nota. Só prossiga após confirmar na origem que a ação, o repositório, o destino e a versão registrados correspondem ao que será enviado. Se não puder confirmar, pare.

Garanta que tanto o envio quanto a abertura do PR usem a versão conferida, inclusive no momento da escrita. Se a ferramenta não garantir isso, pare antes do envio.

Envie o candidato e abra ou atualize o PR. Identifique-o pelo repositório, base, branch de origem e task. Resuma mudança, evidência e risco relevante.

Na retomada, consulte separadamente a branch remota e o PR antes de repetir uma escrita. Preserve o último SHA confirmado enquanto a versão nova estiver pendente. A ausência de PR não comprova que o push falhou. Se uma consulta falhou ou uma resposta se perdeu, confirme o resultado antes de reenviar ou criar outro PR.

## 4. Acompanhar o CI

Defina prazo para a espera e para cada consulta. Para cada check obrigatório, confira fonte e tipo previstos na política, tentativa vigente, SHA exato e PR correspondente. Um check homônimo de outra integração ou uma tentativa contraditória sem identificação não comprovam aprovação.

| Situação | Ação |
|---|---|
| Check ausente ou em execução, erro de consulta ou prazo esgotado | Registre CI pendente e continue conferindo os demais alvos. Não declare falha de teste nem aprovação. |
| Projeto dispensa CI explicitamente | Registre a dispensa, sem declarar que os testes passaram. |
| Check falhou | Identifique o check. Se exigir correção de código, devolva ao Build a versão rejeitada, a evidência e o limite. Exija novo candidato e novo Verify antes de reenviar. |
| A branch avançou | Não atribua o resultado ao novo commit. Preserve a mudança. Se a origem for desconhecida, confirme a relação com o acordo antes de escolher o candidato para Verify. |

## 5. Registrar o resultado

Na mesma nota, guarde um recibo por alvo com repositório, base, versão, PR ou caminho do rascunho, estado do CI, horário da consulta e pendências. Preserve sucessos parciais. Na retomada, não repita entregas confirmadas.

Ao terminar, confira novamente a versão de cada PR. As consultas não são simultâneas. Se todos os PRs existem e só faltam checks, registre CI pendente. Só conclua quando todos os alvos tiverem a entrega combinada e cumprirem os controles obrigatórios.

Rascunho local não é publicação. PR aberto ou CI aprovado não significa merge. O merge continua humano.
