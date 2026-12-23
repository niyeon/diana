---
name: task-verify
description: Comprovar o acordo e revisar o candidato do Build antes de entregá-lo ao Ship, com evidência por critério.
argument-hint: <caminho da nota da task>
disable-model-invocation: true
---

# Verify

Comprove o acordo no candidato entregue pelo Build. Registre o veredito na mesma nota. Preserve o código, o Objetivo, o Acordo e o Design. Não publique nem sincronize.

## 1. Identificar o candidato

Use o caminho absoluto da nota como informado. Para um caminho relativo, use a raiz combinada com o executor. Se não conseguir resolver o caminho ou abrir a nota, pare e informe o motivo. Não escolha outra nota.

Confira a prontidão do Build, o repositório, a base, o acordo aceito e o modo de entrega.

Compare a árvore real com o candidato registrado. Inclua arquivos novos, alterações, remoções e insumos locais relevantes. HEAD sozinho só basta quando representa tudo que será testado. A nota operacional fica fora do artefato.

- **A árvore diverge do registro.** Pare e registre a divergência. Peça ao Build que esclareça a origem e identifique o candidato correto antes de testar.
- **O Build registrou um novo candidato e a árvore confere.** Examine o diff e repita as provas afetadas. Reaproveite evidências anteriores apenas se demonstrar que continuam válidas. Se não puder delimitar o impacto, não reaproveite a aprovação anterior.

Confira o acordo e as dependências na origem vigente, mesmo com HEAD igual. Se o acordo mudou, devolva o ponto ao Plan. Se uma dependência perdeu a prova, pare até revalidá-la.

## 2. Comprovar o comportamento

Para cada critério e preservação, confira se a prova do Build demonstra o resultado pedido no Design para esse candidato. Uma única execução pode cobrir vários IDs. Julgue a cobertura por conta própria. Reaproveite provas válidas e obtenha as observações ausentes ou afetadas. Repita a suíte inteira se o projeto exigir ou se um risco justificar. Um resultado geral da suíte não prova cada ID.

Se Ship enviar um novo artefato da mesma árvore, confira o vínculo com o Build e repita as provas afetadas antes de liberar essa versão. Se o impacto for incerto, revalide todas as provas obrigatórias.

Confirme a origem do aplicativo, binário ou pacote usado. Falha de ambiente, versão errada ou teste que não alcança o critério deixam o comportamento sem prova. Para efeitos colaterais, use ambiente e dados de teste autorizados. Confira a ação e o estado persistido quando necessário. Não escreva em dados reais.

Confira os controles exigidos pelo projeto e os aplicáveis ao Build. Rode os que faltam ou foram afetados. Compare falhas da base por nome e condição. Uma falha antiga sem agravamento não é, por si só, regressão. Falha nova ou agravada bloqueia.

## 3. Revisar e decidir

**Escopo.** Confira critérios, exclusões e preservações. **Engenharia.** Examine o diff, os limites do Design, os padrões documentados, a documentação afetada e os efeitos da mudança.

Antes de concluir cada ID, confronte o resultado prometido com as provas e os achados que possam contrariá-lo, mesmo leves. Se a prova não alcança a interface onde surgiu a divergência, verifique ali o comportamento em dúvida. Se interpretações plausíveis mudarem o veredito, confira o acordo e as decisões vinculadas ao ID no Registro. Se ainda faltar uma decisão de produto, marque o critério como **não comprovado** e devolva só essa dúvida ao Plan.

Para bloquear por um achado, mostre a violação do acordo ou a regressão comprovada. Uma preferência de estilo não basta. Se uma suspeita relevante ainda for contestável, busque prova direcionada. Quando possível, separe quem levantou a suspeita de quem a confirma.

Em mudança compartilhada ou sensível, peça contraponto se leituras plausíveis de um risco concreto puderem mudar o veredito. Peça a outro agente autorizado que conteste a interpretação em contexto independente. Quando permitido, prefira outro modelo ou provedor. Reaproveite uma leitura válida para o risco e o candidato. Sem agente, confira diretamente.

Se a evidência determinar o próximo passo, siga sem pedir aval. Se um risco em aberto ou uma validação humana pendente puder mudar a decisão, pare. Indique a próxima prova necessária. Sem confirmação no candidato, registre pendência em vez de declarar falha. Não repita uma rodada sem fato novo.

## 4. Registrar o veredito

Registre na nota a revisão do acordo, o modo autorizado, o candidato exato de cada alvo, os controles, a revisão de escopo e engenharia e as ressalvas relevantes. Para cada ID, indique roteiro, fonte recuperável, origem do artefato quando aplicável e resultado. Quando um achado põe o ID em dúvida, explique nesse resultado qual observação resolve a dúvida ou o que falta comprovar.

- **Comprovado** — o resultado observado satisfaz o acordo.
- **Falhou** — a observação contradiz o acordo.
- **Não comprovado** — falta evidência suficiente. Diga qual.

Critério, preservação ou controle obrigatório que falhou ou ficou sem prova impede a liberação. Só evidência complementar é opcional. Registre a ausência se ela importar para a decisão.

**Não pronto.** Toda parada invalida a liberação anterior. Devolva ao Build o defeito, a prova e o limite da correção. Se a direção precisar mudar, volte ao Design. Se mudar o acordo, volte ao Plan só no ponto afetado.

**Pronto.** Se a task termina no Verify, registre a conclusão e pare aqui. Nos demais casos, libere Ship na mesma nota apenas para os candidatos conferidos e o modo autorizado. Em modo só local, Ship termina em rascunho.
