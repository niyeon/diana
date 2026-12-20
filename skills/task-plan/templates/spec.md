---
diana: 2
pendencia-produto: nao
id: LAB-02
projeto: estante
base: abcdef1
tipo: fix
tamanho: task
status: rascunho
estagio: plan
depende-de:
pai:
acordo-aprovado:
design-para:
---

# Salvar ou corrigir o comportamento acordado

## Objetivo
Problema e resultado esperado, em uma linha. Ambos integram o conteúdo cujo aceite fica vinculado ao acordo.

## Acordo
Critérios observáveis, preservações e exclusões aprovadas. Use P1, P2… nos critérios e preservações a provar. Contrato específico só quando necessário; escreva a regra uma vez.

## Evidencias
Fato, fonte e base. Se for fix, roteiro e antes observado. Se for refatoração, comportamento e cobertura. Deixe a checagem repetível. Separe hipóteses não verificadas e evidências complementares indisponíveis dos fatos com fonte.

## Pendências
Somente quando existirem: o que impede a decisão agora e a próxima checagem, ou decisão e responsável. Decisão de produto pendente exige pendencia-produto: sim e mantém a nota sem liberação.

## Design
Direção: caminho técnico e padrão a reaproveitar.
Prova: por ID do Acordo, ação na interface e observação esperada. Um roteiro pode servir mais de um ID quando comprovar cada um.

## Registro
Histórico mutável, separado da aprovação. Após confirmação humana, o integrador registra acordo-aprovado para o conteúdo de Objetivo e Acordo. Ao concluir a direção técnica, registra design-para vinculado ao acordo, à base, às dependências declaradas, à direção e às evidências, sem pedir novo aceite técnico de rotina. Dependências são IDs separados por vírgulas. A nota-mãe carrega o acordo comum; a filha aponta para a mãe. Os valores acima exemplificam uma task fictícia. Em épico, a mãe registra as fatias e critérios integrados da Revisão de Épico; a filha registra só seus critérios, dependências e ponteiro para a mãe.
