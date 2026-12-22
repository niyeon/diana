---
diana: 2
pendencia-produto: nao
id: LAB-02
projeto: estante
base: <commit completo ou revisão equivalente>
tipo: fix
tamanho: task
status: rascunho
estagio: plan
depende-de:
pai:
---

# Salvar ou corrigir o comportamento acordado

## Objetivo
Problema e resultado esperado, em uma linha. Ambos integram o conteúdo cujo aceite fica vinculado ao acordo.

## Acordo
Critérios observáveis, preservações e exclusões aprovadas. Use P1, P2… nos critérios e preservações a provar. Contrato específico só quando necessário; escreva a regra uma vez.

## Evidências
Fato, fonte e base. Se for fix, roteiro e antes observado. Se for refatoração, comportamento e cobertura. Deixe a checagem repetível. Separe hipóteses não verificadas e evidências complementares indisponíveis dos fatos com fonte.

## Pendências
Somente quando existirem: o que impede a decisão agora e a próxima checagem, ou decisão e responsável. Decisão de produto pendente exige pendencia-produto: sim e mantém a nota sem liberação.

## Design
Direção: caminho técnico e padrão a reaproveitar.
Prova: por ID do Acordo, ação na interface e observação esperada. Um roteiro pode servir mais de um ID quando comprovar cada um.

## Registro
Registre a referência à confirmação e ao conteúdo exato aceito, a revisão do Design com sua base e as provas das dependências. Diferencie isso do histórico de execução. Não invente um aceite. Os campos acima exemplificam uma task. Se usar status e estagio, mantenha-os de acordo com o último registro. Eles não substituem o aceite nem as provas. Para uma filha, indique a origem da mãe e as dependências aplicáveis. Na mãe ficam a divisão e a revisão integrada.
