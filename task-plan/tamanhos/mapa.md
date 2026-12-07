# Tamanho: mapa

Trabalho grande e nebuloso: o caminho até o resultado ainda não está visível. O mapa **planeja, não executa**. Cada item do mapa é uma **decisão**, não uma parte da implementação. Quando o caminho fica claro, o mapa termina e vira um ou mais épicos.

## Nota de mapa

Crie uma nota com `tamanho: mapa` e estas seções:

```markdown
## Destino
<como é o fim deste mapa: uma spec, uma decisão travada ou uma mudança. 1-2 linhas.>

## Notas
<domínio, skills a consultar, preferências desta frente>

## Decisoes ate agora
- [[<nota da decisão>]]: <resumo de uma linha da resposta>

## Ainda nao especificado
<o que está no escopo, mas ainda não dá para formular como pergunta precisa>

## Fora do escopo
- [[<nota>]]: <resumo e por que está fora>
```

O mapa é um **índice**. Cada decisão fica na nota dela, e o mapa só resume e faz link.

## Notas de decisão

Cada decisão é uma nota com `tipo: decisao`, `pai: [[<mapa>]]`, `depende-de` e `modo`.

| Modo | Quem conduz | Uso |
|---|---|---|
| `pesquisa` | agente sozinho | buscar um fato externo de que a decisão depende |
| `prototipo` | com o usuário | algo concreto e descartável para reagir, como "como deve parecer" |
| `entrevista` | com o usuário | conversa em rodadas, como no passo 5 do `SKILL.md`. É o caso padrão. |
| `tarefa` | agente ou usuário | trabalho manual que desbloqueia uma decisão, como criar conta de teste ou liberar acesso |

O corpo da nota tem `## Pergunta`, com a decisão que ela resolve. A resposta entra em `## Resposta` só quando a decisão é resolvida.

**Decisão ou "Ainda não especificado"?** Você consegue formular a pergunta com precisão agora? Então é uma nota de decisão, mesmo que ela ainda dependa de outra. Senão, fica em `Ainda nao especificado`.

## Modo 1: montar o mapa

1. **Nomeie o destino** com uma entrevista, como no passo 5. O destino define o escopo.
2. **Mapeie a fronteira** com uma entrevista em largura: cubra o espaço todo, sem aprofundar um tema. Não apareceu nenhuma incerteza grande? Então não precisa de mapa: mude para `epico` ou `task`.
3. Crie a nota de mapa e as notas de decisão que já podem ser formuladas, com as dependências.
4. Dispare as decisões de modo `pesquisa` em subagentes, em paralelo.
5. Pare. Montar o mapa é o trabalho de uma sessão.

## Modo 2: andar no mapa

1. Leia a nota de mapa. As notas de decisão você abre só quando precisa.
2. Escolha a decisão: a que o usuário indicar, ou a primeira livre, com todas as dependências resolvidas.
3. Resolva a decisão conforme o `modo` da nota.
4. Escreva a resposta na nota da decisão, mude para `concluida` e acrescente uma linha em `Decisoes ate agora`.
5. Crie as novas decisões que a resposta deixou claras. Tire de `Ainda nao especificado` o que virou nota. A resposta mostra que algo está além do destino? Mova para `Fora do escopo`.

**Uma decisão por sessão**, exceto as de modo `pesquisa`.

## Fim do mapa

O mapa termina quando `Ainda nao especificado` está vazio e não há decisão aberta. O próximo passo é o `/task-plan` em modo `epico`, com a nota de mapa como entrada.
