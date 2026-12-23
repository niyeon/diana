---
name: task-build
description: Executar o acordo aprovado seguindo o Design, com prova observável e rastreável para Verify.
argument-hint: <caminho da nota da task>
allowed-tools: Read(~/.claude/skills/task-build/**)
---

# Build

A nota é a fonte de Objetivo, Acordo e Design. Build prepara a mudança e as provas. Não faz push, não abre PR nem publica direto. Respeite o modo autorizado para escrita e ferramentas.

## 1. Conferir antes de editar

Use o caminho absoluto da nota como informado. Para um caminho relativo, use a raiz combinada com o executor. Se não conseguir resolver o caminho ou abrir a nota, pare e informe o motivo. Não escolha outra nota.

Se faltar aceite da revisão ou direção do Design, pare antes de editar o produto e devolva ao Plan ou Design. Um pedido para implementar não substitui essas decisões.

Confira repositório, subprojeto, base real e comandos nas fontes do projeto (scripts, configuração ou CI).

Compare na origem o objetivo e o acordo com a revisão aceita. Confira a direção registrada, a base e a prova vigente de cada dependência contra o acordo daquela entrega. Confirme que o resultado está presente e provado na cópia em uso.

**Primeira entrada.** Antes de editar, confirme a cópia e a branch preparadas para a task e a ausência de mudanças inesperadas.

**Retomada.** Antes de continuar, confira na nota quem parou ou devolveu o trabalho, por quê e o que cabe fazer dentro do acordo e do Design vigentes. Exija evidência da parada ou devolução e confira a árvore real contra o estado registrado, parcial ou rejeitado, incluindo arquivos novos. Preserve esse estado. Sem vínculo comprovado ou com bloqueio ainda aberto, pare.

Se a base mudar, revalide os pontos afetados antes de editar. Se a versão divergir ou não houver evidência suficiente, pare e identifique o que falta.

## 2. Medir o antes

Pela interface pertinente, obtenha a linha de base de cada prova decisiva que depende de antes/depois. Um roteiro basta se observar cada comportamento.

- **Fix** — Reproduza o sintoma exato.
- **Refatoração** — Obtenha uma caracterização verde antes de mudar a estrutura.
- **Feature** — Mostre a ausência ou o comportamento anterior quando isso importar.

Registre comando, base/versão exercitada e resultado. Falha de setup, autenticação ou comando não reproduz sintoma. Confira projeto, base e cenário.

Só declare já resolvido se a prova fiel mostrar que a base identificada, sem depender de alterações locais, já satisfaz o fix todo. Então registre já resolvido na base, sem editar nem declarar candidato novo. Se não der para decidir, registre a evidência faltante.

Identifique falhas preexistentes por nome, condição e fatos, não pela contagem. Rode controles relevantes. Não repita a suíte inteira a cada passo sem motivo.

## 3. Construir e conferir

No fix, aplique a menor correção e repita a reprodução. Na feature, implemente um resultado observável do acordo por vez. Na refatoração, preserve o comportamento e repita a caracterização original.

Não fabrique um teste ou commit vermelho. Não esconda falhas com xfail ou skip nem enfraqueça o resultado esperado.

Ao corrigir um defeito, confira onde a mesma causa pode violar a mesma garantia. Comprove o alcance da correção sem ampliar o acordo. Se o teste não alcança o comportamento, use prova executável fiel ou registre o limite.

Quem executa o Build faz a construção principal e consegue explicar o diff e as provas. Ajuda só em trabalho auxiliar independente e verificável, sem repassar a execução em cadeia.

Ajuste técnico localizado dentro do acordo: registre motivo e prova, sem reescrever o Design de origem. Se precisar refazer a direção, registre pendência para Design. Se mudar critério, exclusão, preservação, interface acordada ou decisão de produto, registre o ponto afetado para Plan. Não implemente no chute.

## 4. Registrar o candidato

Distinga desde a entrada o que já existia na árvore, inclusive arquivos não rastreados. Limpe só sobras comprovadamente da sua mudança. Não incorpore trabalho alheio ao candidato. Se ele afetar o diff ou a prova, preserve-o e isole a execução, ou bloqueie se não puder separar.

Atualize a documentação permanente afetada no mesmo conjunto de mudanças. No candidato final, confira os critérios e controles aplicáveis exigidos pelo projeto, repetindo as checagens afetadas pela limpeza. Suíte inteira quando exigida ou justificada pelo risco. Não trate falha nova como preexistente pela contagem.

Registre na mesma nota em [Execução](templates/execucao.md) a identidade do candidato e uma observação por ID com roteiro e fonte recuperável. Uma execução pode servir vários IDs, mas verde geral não substitui observação. Só marque pronta para Verify sem regressão nova nem prova obrigatória faltante.

Se parar, registre o estado dos arquivos, o motivo, a evidência e a condição de retomada. Indique se falta corrigir a entrada ou o ambiente, revalidar o Design ou confirmar o acordo. Se a nota estiver inacessível, devolva isso no resultado sem criar outra. Já resolvido na base é encerramento sem edição, não uma entrega nova para Verify. Só reaproveite resultado cuja versão, decisão e prova ainda valham. Não amplie escopo por falha de base nem repita sem fato novo.
