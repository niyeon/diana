---
name: task-design
description: Definir direção técnica proporcional ao risco para uma entrega já acordada.
argument-hint: <nota da task>
allowed-tools: Read(~/.claude/skills/task-design/**)
---

# Design

Todo Build recebe uma direção técnica. Design não implementa nem exige um segundo aceite de rotina. Use a nota vigente do Plan e escreva nela. Em laboratório, só fontes fictícias ou cópias de fontes públicas autorizadas, com provas locais isoladas, inclusive protótipos. Não contate terceiros, publique, sincronize, ou use dados reais.

## 1. Conferir a entrada

Use apenas uma task com acordo confirmado. Para um épico, escolha uma filha pronta, não a mãe.

Investigação termina no Plan. Para qualquer implementação, leia a nota e as dependências na origem vigente. Confira o repositório, o subprojeto e a base registrados. Se houver divergência, pare e revalide o que foi afetado na base correta.

Se a task for filha de um épico, siga a referência à nota mãe. Aplique o acordo comum aprovado junto aos critérios da filha, sem copiá-lo. Se o acordo estiver inacessível ou divergir, pare.

Cada dependência em depende-de é obrigatória. Confira se a evidência da entrega corresponde ao acordo comum e aos critérios vigentes daquela dependência. Novo aceite não atualiza prova antiga. Confirme que o resultado necessário está disponível na base ou cópia que a filha vai usar.

No modo PR, confirme a integração na base acordada para os alvos exigidos pela dependência: PR aberto, CI verde ou recibo de envio não bastam.

No modo só local, comprove o resultado na base combinada. Se a cópia da filha já existir, confira nela também. Um rascunho isolado não basta.

Se já estava resolvido na base, aceite a evidência desse resultado na base, sem exigir PR fictício.

Sem comprovação, bloqueie Design e Build. Releia o estado antes de cada nova tentativa. Uma dependência concluída não invalida a aprovação vigente. Reuse fatos do Plan. Confira somente precedente, limites, dono do estado e interfaces que mudam a decisão.

Se uma novidade obriga a mudar critério, exclusão, preservação ou regra de interface acordada, ou depende de decisão de produto, volte só ao ponto afetado do Plan. Não reabra uma decisão já confirmada.

## 2. Escolher a direção

Use o caminho existente quando atende bem. Não invente alternativa. Dentro do acordo e das permissões vigentes, escolha e justifique a direção técnica.

Quando houver opções reais com custo, impacto ou difícil reversão, compare quem controla os dados, a interface para quem chama, a simplicidade, os riscos e a facilidade de testar.

**Antes de fechar a direção:** se houver alternativas reais numa decisão importante, difícil de reverter ou disputada, aplique [Design duas vezes](referencias/design-duas-vezes.md). Se uma dúvida puder inverter a escolha, esclareça-a antes de fechar. O aceite do acordo não substitui essa comparação.

Prototipe apenas para responder uma dúvida concreta, em artefato descartável separado. Registre a conclusão e a evidência sem dados sensíveis. Descarte UI, seletor e painel. Só a lógica pura isolada pode ser aproveitada no Build com testes. Verify comprova o candidato real.

## 3. Definir as provas e a ordem

Ligue cada critério e regra relevante do Plan a pelo menos uma prova, por referência. Uma prova pode cobrir vários critérios. Escolha a interface mais próxima do comportamento real. Se a ordem muda o resultado, registre-a no roteiro. Se a prova tem efeito colateral, indique ambiente e dados de teste autorizados.

- **Fix** — Reaproveite a reprodução do Plan. Indique como comparar o mesmo sintoma antes e depois da correção.
- **Refatoração** — Planeje a mesma prova de caracterização antes e depois da mudança estrutural. Ela deve passar nas duas versões.
- **Feature** — Cubra o caso principal e as situações que expõem os riscos da opção escolhida.

Por ID, escreva a ação e o resultado que seria observável na interface. Lista correta e filtro selecionado são observações diferentes mesmo numa única execução. Se o teste existente não alcança uma delas, nomeie a lacuna e a alternativa fiel. Não registre como coberta. Sem caminho fiel, executável e autorizado para prova decisiva, não marque prontidão.

Se o resultado depender da ordem das operações ou de estado compartilhado, explicite o que deve continuar verdadeiro, identifique quem altera o estado e escolha uma sequência que possa contrariar essa garantia. Por exemplo, um sincronizador lê o estado antes da operação e reaplica a versão antiga depois dela. Indique o efeito persistido a conferir quando aplicável. Build escreve e executa os testes. Verify confere a versão a entregar.

**Antes de fechar o Design**, identifique o que pode invalidar a solução ou o roteiro de prova, mesmo com uma única direção. Se uma premissa decisiva continuar em dúvida, peça a outro agente autorizado, em contexto independente, que tente refutá-la. Se a política do projeto permitir, prefira outro modelo ou provedor. Reaproveite qualquer contraponto válido que já cobriu a questão, inclusive o de Design duas vezes. Sem agente, confronte a premissa com evidências diretamente. Resolva lacunas técnicas dentro do acordo sem pedir aval. Se a decisão for de produto, devolva esse ponto ao Plan.

## 4. Registrar e encaminhar

Se a pessoa esclarecer um critério sem mudar o acordo, vincule no Registro da mesma nota o ID do critério, a decisão e a referência à confirmação recuperável. Se a decisão mudar o acordo, devolva esse ponto ao Plan.

Preencha a [seção Design](templates/design.md) já existente na nota. Registre a direção e as provas com a revisão do acordo, a base observada e as versões das dependências que usou. Confira o registro na origem. Pequena mudança: direção, preservações, prova. Quando ajudar, acrescente porquê, alternativa, resultado de protótipo, risco e etapas.

Não repita o acordo ou toda análise. Sem segunda aprovação técnica rotineira. Se faltar decisão reservada ao usuário, o acordo não estiver atualizado, uma dependência seguir pendente ou não houver direção/prova suficiente, pare com o motivo: não declare entrada pronta.

Para liberar o Build, passe a origem e a revisão conferida da nota, a base e os limites vigentes. Se não conseguir recuperar esse vínculo, pare.

Se a implementação revelar que a direção não cabe no código, reavalie apenas esse ponto. Desvio técnico justificado mantém o acordo. Qualquer mudança em critério, exclusão, preservação ou regra de interface acordada retorna ao ponto afetado do Plan mesmo se o resultado principal passar. Revalide o Design e repita as provas atingidas após confirmação do novo acordo. Mudanças de registro não requerem aprovação.
