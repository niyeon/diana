---
name: task-plan
description: Entender a demanda e confirmar o acordo de entrega; também responde investigações sem implementação.
argument-hint: <demanda> | <nota existente>
allowed-tools: Read(~/.claude/skills/task-plan/**)
---

# Plan

Entenda o pedido no contexto do projeto. Para uma investigação, entregue uma resposta. Para uma mudança, registre o acordo que orienta o Design. Não implemente.

No laboratório, use fontes públicas autorizadas ou fictícias e dados de teste isolados. Não faça contato externo, publicação ou sincronização.

## 1. Entender antes de classificar

Se a task já pertence a um [épico](tamanhos/epico.md), consulte a nota mãe antes de propor o acordo. Recupere o escopo aprovado, as dependências e os compromissos destinados à filha. Inclua na proposta o que ela deve comprovar. Se a própria entrega viabiliza uma prova, planeje-a para o candidato.

Rascunhe o problema, o resultado pedido e os limites. Guarde hipóteses de causa ou solução em Evidências, separadas do Objetivo.

Localize no projeto o comportamento em questão. Código e execução mostram o que acontece. Documentação, testes de aceitação e histórico ajudam a estabelecer o esperado. Se divergirem, confira versões e contexto.

Diga em poucas linhas onde o pedido se encaixa. Se ainda faltar um fato que mude a entrega ou o rumo da investigação, faça uma pergunta focada e espere. Se estiver claro, prossiga.

## 2. Investigar

Escolha o tipo pelo que observou, sem decidir o tamanho ainda. Abra apenas o guia pertinente e reveja a escolha se os fatos mudarem.

- [Fix](tipos/fix.md) quando o comportamento esperado falha.
- [Feature](tipos/feature.md) quando o resultado é novo.
- [Refatoração](tipos/refatoracao.md) quando a estrutura muda e o comportamento deve permanecer.
- [Investigação](tipos/investigacao.md) quando a pessoa quer uma resposta.

Se houver dúvida entre tipos, faça a menor checagem que os distingue. Investigue o que muda o acordo. Busque no histórico os motivos e em fontes primárias os fatos externos. Se um campo exposto mudar, identifique os consumidores e combine o resultado para cada afetado. Se a premissa depender de dados existentes, consulte [prova agregada](referencias/prova-com-dado-real.md) quando houver acesso autorizado. Não inclua dados pessoais.

Explique o que confirmou, o que inferiu e o que ficou sem prova. **Investigação termina aqui**, no chat. Só salve uma nota de pesquisa se a pessoa pedir.

Para uma mudança, registre cada lacuna na mesma nota.

- Se impede decidir agora, indique em Pendências a próxima checagem.
- Se é um efeito ou preservação a provar no candidato, inclua o critério no Acordo. O Design define a prova.
- Se é evidência complementar, registre a ausência em Evidências. Prova obrigatória ausente impede a liberação que depende dela.

## 3. Confirmar o acordo

Antes de propor a entrega, verifique se ela ainda depende de uma premissa contestável. Nesse caso, peça a outro agente autorizado, em contexto independente, que tente refutá-la. Quando permitido, prefira outro modelo ou provedor. Reaproveite uma leitura que já examinou a premissa. Só investigar arquivos não cumpre esse papel. Sem agente, confronte a premissa com evidências.

Pergunte apenas pelas decisões relevantes em aberto. Recomende uma opção quando útil. Se outra pessoa decide, use o [questionário](templates/questionario.md) quando ajudar. Guarde o rascunho e aguarde a decisão. Permissão para encaminhar ou resposta parcial não resolve o que falta.

Antes de pedir o aceite, disponibilize o objetivo e o acordo completos na mensagem ou em uma revisão acessível indicada nela. Inclua resultado observável, regras de interface, exclusões e limites de entrega. Numere os critérios e as preservações a provar (P1, P2…) antes do aceite. Mantenha esses IDs até Verify. O ID da task identifica a tarefa, não um critério.

Registre se a pessoa pediu para parar no Verify ou entregar só um rascunho local. Esses limites prevalecem sobre o padrão de PR do projeto. Nenhum deles autoriza push, PR remoto ou sincronização.

**Em qualquer modo**, vincule a confirmação à versão apresentada. Preserve o que já foi aceito. Um esclarecimento que mantém a regra fica vinculado ao ID, sem novo aceite. Se a nota acrescentar uma obrigação ou exclusão ausente da proposta, corrija a nota ou confirme só a mudança antes de avançar. Se faltar aceite, peça e espere. Mantenha a task em planejamento se faltar uma decisão necessária, o aceite ou uma prova decisiva para delimitar o fix.

## 4. Dimensionar após o aceite

Conte os resultados que precisam de prova, inclusive preservações que exigem nova verificação. Um ID pode agrupar vários resultados independentes. Vários passos do mesmo fluxo podem provar um só resultado.

Prefira até cinco critérios por task, avulsa ou filha. Acima de sete, reveja o corte e separe os resultados verificáveis por conta própria. Mantenha juntas as garantias inseparáveis. Independentemente da contagem, separe resultados que pedem verificações de risco independentes. Entre cortes igualmente coesos e completos, prefira o que repete menos provas.

Se precisar de várias entregas, organize um [épico](tamanhos/epico.md). Valide a divisão sem pedir novo aceite do mesmo escopo. Indique uma filha pronta para Design, nunca a mãe.

## 5. Registrar e encaminhar

Use [uma nota por task](templates/spec.md) na origem persistente combinada, fora de cópias temporárias. Separe o acordo da técnica e das evidências. Registre a confirmação humana, a revisão recuperável do objetivo e do acordo aceitos, os limites e a documentação duradoura afetada. Use as categorias como lembretes. Não invente contratos.

Com o acordo confirmado e sem bloqueios, encaminhe ao Design. O Build ainda depende da direção técnica.

## Ao retomar

Use a mesma nota e ID. Leia o motivo da parada em Pendências ou no registro da etapa que devolveu a task. Se não estiver claro, esclareça antes de seguir.

Preserve o confirmado. Se mudar critério, exclusão, preservação ou regra de interface, reabra só esse ponto. Invalide a prontidão anterior e as provas afetadas. Confirme a mudança antes de liberar e revalide a direção e as provas atingidas. Não peça novo aceite por mera atualização técnica.
