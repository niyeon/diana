# Diana

Cinco skills para conduzir uma demanda de desenvolvimento desde o entendimento do problema até a entrega revisável.

Você pode chamar cada etapa pelo nome ou deixar o modelo escolhê-la conforme o pedido. A escolha da etapa preserva os requisitos de aceite, revisão e autorização de entrega.

Para começar, consulte o [Guia de Execução](GUIA-DE-EXECUCAO.md).

```mermaid
flowchart LR
    P[Plan] --> D[Design] --> B[Build] --> V[Verify] --> S[Ship]
    P -->|Investigação| R[Resposta]
    V -->|Correção| B
```

- [Plan](skills/task-plan/SKILL.md) investiga o projeto e confirma o resultado esperado.
- [Design](skills/task-design/SKILL.md) define a solução e como demonstrar que funciona.
- [Build](skills/task-build/SKILL.md) implementa o acordo e registra as provas.
- [Verify](skills/task-verify/SKILL.md) confere o candidato exato e decide se está pronto.
- [Ship](skills/task-ship/SKILL.md) entrega no modo autorizado e acompanha o CI quando houver PR, sem fazer merge.

## Instalação global opcional

Escolha a [versão da Diana](GUIA-DE-EXECUCAO.md#escolher-a-versão) e extraia o ZIP completo em uma pasta própria. Abra o terminal onde estão `instalar.mjs`, `GUIA-DE-EXECUCAO.md` e `skills/`. Use Node.js 24 ou superior. Não precisa de `npm install`.

Se já usa a Diana, consulte [como atualizar](GUIA-DE-EXECUCAO.md#atualizar-uma-instalação) antes de adicionar outra cópia.

```sh
node instalar.mjs
```

Escolha Claude Code (`~/.claude/skills`), Codex (`~/.agents/skills`) ou ambos. A escolha inicia a cópia das cinco skills para o usuário atual. Enter sem escolha cancela.

Para instalar e conferir nos dois executores sem o menu, execute

```sh
node instalar.mjs --both
node instalar.mjs --verify --both
```

Para usar só um, troque `--both` por `--claude` ou `--codex` nos dois comandos. Guarde a pasta extraída com o guia. A [conferência](GUIA-DE-EXECUCAO.md#instalação-global) compara as cópias com essa pasta, byte a byte.

## Como usar

Copie o pedido que corresponde ao seu momento e envie ao agente no projeto.

### Primeira configuração

```text
Quero usar a Diana neste projeto. Consulte https://github.com/niyeon/diana/releases
e confirme a versão estável mais recente. Se não puder confirmá-la, pare e me avise.
Leia o GUIA-DE-EXECUCAO.md dessa versão. Confira meu ambiente e proponha
só as escolhas que faltam. Aguarde meu aceite antes de configurar.
Depois, valide as cinco skills e me diga como começar.
```

### Atualizar

```text
Atualize a Diana neste ambiente para a versão estável mais recente de
https://github.com/niyeon/diana/releases. Se não puder confirmá-la, pare e me avise.
Compare a instalação com o CHANGELOG.md e o GUIA-DE-EXECUCAO.md da nova versão.
Preserve minhas escolhas, tarefas em andamento, notas e evidências.
Consulte-me se houver conflito. Valide as cinco skills e resuma o que mudou.
```

### Nova conversa

Se o agente já conhece o projeto, peça a tarefa diretamente. Se faltar contexto, substitua o trecho entre colchetes.

```text
Este projeto já usa a Diana. Recupere a configuração e leia o guia da versão
instalada, sem reinstalar nem atualizar. Confira o estado da tarefa antes de agir.
Quero trabalhar em [issue ou descrição da tarefa].
```
