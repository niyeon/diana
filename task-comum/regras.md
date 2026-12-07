# Regras comuns do fluxo

Estas regras valem para os estágios que rodam sem o humano: Build, Verify, Ship e Close. "Conferir a nota" e "Nomes e caminhos na nota" valem também para Plan e Design. Cada regra fica só aqui: as skills citam este arquivo e acrescentam só o que é próprio do estágio. Esta pasta não é skill. Ela não tem `SKILL.md` e vai junto na instalação.

## Quando parar

Nesses estágios, o agente não pergunta: decide, registra o motivo e segue. Ele para **somente** nos casos abaixo. Na linha de resultado, o nome do caso é escrito como na tabela.

**Casos comuns:**

| Caso | Nome | Quando |
|---|---|---|
| 0 | `entrada` | a conferência de entrada do passo 0 reprova: nenhuma nota candidata, nota ambígua, estágio anterior não concluído, dependência não concluída, branch errada ou mudança fora de commit |
| 1 | `o que` | cumprir uma frase da `Definicao de pronto` exige mudar **um item do Contrato, o escopo ou o produto** |
| 2 | `sem volta` | o próximo passo não tem volta: alterar dado real, escrever em branch protegida, force push, apagar dados |
| 3 | `seguranca ou permissao` | há dúvida de segurança ou de permissão (autenticação, autorização, acesso a dado) que nenhuma decisão registrada resolve, ou o ambiente negou uma permissão |
| 4 | `tentativas` | o problema persiste depois do limite de "Limites de tentativas" |

**Casos próprios do estágio:**

| Caso | Nome | Estágio | Quando |
|---|---|---|---|
| 5 | `segredo` | Ship | o diff contém segredo ou dado pessoal |
| 6 | `conflito na base` | Ship | integrar a base ou publicar direto gera conflito na lógica da task. Conflito mecânico não conta |
| 7 | `autenticacao` | Ship e Close | falta autenticação para push, PR, consulta do PR ou publicação, ou a ferramenta de publicação recusa |
| 8 | `vault com erro` | Close | a verificação automática do vault continua com erro causado pelo fechamento, depois do limite de tentativas. O erro está numa nota que o Close editou, ou é um link quebrado por uma decisão apagada |

**Permissão negada pelo ambiente.** Sem humano na sessão, ninguém aprova uma permissão. Comando, pasta ou rede negados pelo ambiente param na hora, no caso 3, com o comando negado no motivo. Isso não conta como tentativa de correção, e o agente não tenta de novo.

**Todo o resto:** escolha a opção mais conservadora, registre o motivo e siga. O que precisa do olho do humano, mas não justifica parar, vai para a Atenção do PR.

## Limites de tentativas

A unidade é a **tentativa de correção**: uma correção completa e conferida. A conferência está em "Correção por subagente", no passo 4 do Build e no passo 6 do Close. Cada linha da tabela conta separado. Passou do limite e o problema continua: caso 4. A exceção é a linha do Close, que leva ao caso 8.

| Estágio | Tentativa de correção | Limite |
|---|---|---|
| Build | nova passagem do subagente depois de uma reprovação do líder (passo 4) | 2 |
| Build | correção de bloqueio de ambiente: credencial, dependência, serviço local | 2 |
| Verify | correção por subagente dos bloqueantes | 2 |
| Ship | correção por subagente depois de integrar a base | 1 |
| Ship | correção por subagente de CI vermelho causado pelo diff, de pedido de mudança no PR ou de changelog ausente | 3 |
| Close | correção das próprias edições depois de erro da verificação do vault causado pelo fechamento | 2 |

**Modelo:** a segunda tentativa de correção usa o modelo forte da tabela de modelo do Build (passo 2).

Duas situações não são linhas da tabela:

- **Erro dentro do subagente:** o subagente tenta o mesmo erro no máximo 2 vezes e devolve o relatório. Isso faz parte da tentativa do líder, não é tentativa própria.
- **CI vermelho não causado pelo diff,** como instabilidade, infraestrutura ou falha que já existe na base: rode de novo o que falhou **uma vez**, sem commit novo. No GitHub Actions, use `gh run rerun <run-id> --failed`. O run-id está no `link` de `gh pr checks <pr> --json name,state,link`, e o acompanhamento é com `gh run watch <run-id> --exit-status`. Sem como rodar de novo, ou se persistir, o fato vai para a Atenção do PR. Isso não é tentativa de correção e não para.

## Saída de toda parada

Toda parada termina com uma linha de resultado. Nenhuma parada fica sem ela.

1. **Nota escolhida:** marque `status: bloqueada` e `atualizado`. Registre o caso e o motivo na seção do estágio (`Execucao`, `Verificacao`, `Entrega` ou `Resultado`), numa linha `Parada: caso <n> - <motivo>`.
2. **`estagio` fica como está:** ele diz o último estágio concluído. Quem diz qual estágio parou é a linha `Parada`, junto com `status: bloqueada` e a linha de resultado.
3. **Sem linha no `Registro de etapas`:** a linha do estágio só nasce quando ele conclui.
4. **Parada depois do passo 0:** registre na seção do estágio o que já foi feito. No Build, são as etapas conferidas, com o commit. A retomada parte daí.
5. **Sincronize o vault,** exceto no caso 8: nota com erro não é sincronizada.
6. **A última linha da resposta é:**

```text
RESULTADO: <build|verify|ship|close> bloqueada - caso <n> (<nome>): <motivo em uma linha>
```

**Caso 0 por estágio anterior não concluído:** deixe a nota como está. Ela pode estar no meio de outro estágio.

**Build, Verify e Ship sem nota escolhida,** quando o passo 0 roda sem argumento e não acha nenhuma candidata ou acha mais de uma: deixe todas as notas como estão. Liste as candidatas no motivo, ou diga que não há nenhuma: `RESULTADO: build bloqueada - caso 0 (entrada): nota ambigua: <nota 1>, <nota 2>`.

O estágio que conclui encerra com `RESULTADO: <estagio> concluido - <resumo>`, no formato do passo final da skill.

**Close:** sem argumento, ele varre todas as notas `em-revisao` e fecha as que estão prontas. Zero ou várias notas é o normal, não é caso 0. Uma parada vale só para a task em que ocorreu, e o Close segue com as outras. PR ainda aberto não é parada: a task fica "ainda em revisão". A linha final é uma destas:

```text
RESULTADO: close concluido - nenhuma task em revisao
RESULTADO: close concluido - fechadas <N>, em revisao <N>, pausadas <N>
RESULTADO: close bloqueada - fechadas <N>, em revisao <N>, pausadas <N>, paradas <N>: <ID> caso <n> (<nome>); <ID> caso <n> (<nome>)
```

## Reentrada depois de `bloqueada`

| Caso | Quem resolve | Quem roda de novo |
|---|---|---|
| 0, nota ambígua ou ausente | o humano indica a nota | o orquestrador roda o mesmo estágio, com a nota como argumento |
| 0, estágio anterior não concluído | ninguém: a nota não foi alterada | o orquestrador roda o estágio anterior. Se ele é Plan ou Design, chama o humano. O Close só roda depois do merge |
| 0, os demais (dependência, branch, mudança fora de commit) | o humano resolve e marca `status: ativa`. Na mudança fora de commit, faz commit ou descarta | o orquestrador roda o mesmo estágio |
| 1 (`o que`) | o humano roda o Plan e o Design de novo (abaixo) | o orquestrador roda o Build, na mesma branch ("Regras da retomada") |
| 2 a 7 | o humano resolve o ambiente, a permissão ou o conflito e marca `status: ativa`. No Close, marca `status: em-revisao` | o orquestrador roda o mesmo estágio que parou |
| 8 (Close) | o humano corrige o vault e marca `status: em-revisao` (abaixo) | o orquestrador ou a rotina agendada roda o Close |

- **Caso 1:** o humano roda `/task-plan <nota>` com o orquestrador. O Plan retoma a **mesma** nota e atualiza o Contrato, a `Definicao de pronto` e o que mais for preciso. Depois o humano roda `/task-design <nota>`, que revisa o Design e pede a aprovação de novo.
- **Caso 8:** o Close já desfez o fechamento, no passo 6 do `/task-close`. A nota voltou à pasta e ao estado de antes, com `status: bloqueada`.

**Regras da retomada:**

- O estágio que parou encontra a nota com o `estagio` do estágio anterior e `status: ativa`. É a entrada normal do passo 0.
- **Verify e Ship sem mudança de código** (casos 2 a 8): leem a própria seção (`Verificacao` ou `Entrega`, com a linha `Parada`) para saber o que já foi feito.
- **Verify e Ship com código novo,** depois do caso 1 ou com commit da task posterior à própria seção: rodam inteiros, do zero. Renomeie a seção antiga para `### Verificacao anterior (<AAAA-MM-DD>)` ou `### Entrega anterior (<AAAA-MM-DD>)`. Ela é histórico, não trabalho feito.
- O estágio reescreve a própria linha do `Registro de etapas` quando conclui.
- **Build retomado:**
  - A branch continua a mesma.
  - Depois do caso 1, o Build refaz cada etapa marcada como alterada no Design (`[alterada em AAAA-MM-DD]`) e todas as que vêm depois dela. As anteriores ficam.
  - Os commits novos vão por cima, sem reescrever o histórico, e a `Execucao` é reescrita para essas etapas.
  - Ao terminar de refazer, o Build remove as marcas `[alterada em ...]` da lista de Etapas. O registro fica na `Execucao`, e uma parada posterior não refaz as mesmas etapas.
  - Nos demais casos, sem etapa marcada, o Build parte da primeira etapa sem commit conferido na `Execucao`.

## Correção por subagente

Um problema de **como** não volta ao estágio anterior. São o bloqueante do Verify, o vermelho depois de integrar a base, o CI vermelho pelo diff e o pedido de mudança no PR aberto. O estágio que achou o problema corrige ali mesmo:

1. Dispare um **subagente novo** com o brief do Build no **modo correção** (`../task-build/templates/brief-subagente.md`). O subagente anterior não continua.
2. Confira a correção como no passo 4 do Build. Confira que os testes do plano estão intactos. Rode de novo testes, lint e build e compare com a linha de base. Registre o teste de regressão do relatório na seção `Desvios` do Design, com o título do modo correção do brief.
3. **Ataque à correção:** rode o Atacante do diff sobre o diff da correção, com o brief de `../task-verify/referencias/revisores.md`, numa cópia isolada ("Cópia isolada" do `/task-verify`, passo 3). No Ship, isso vem antes do push. Achado provado por execução: nova tentativa de correção.
4. Cada commit da correção tem o rodapé `Task: <ID>` ("Conferencia do rodape" de `../task-ship/referencias/commits.md`).
5. Confira de novo só o que motivou a correção.

Cada correção conta uma tentativa na tabela de limites.

## Conferir a nota

O formato da nota é conferido por script, não por lista de conferência. Todo estágio que conclui, Plan e Design inclusive, roda o script depois de escrever a própria linha no `Registro de etapas` e antes de sincronizar o vault:

```bash
python <pasta das skills>/task-comum/conferir_nota.py <nota> --so <estagio>
```

`python` é o comando de Python 3 do sistema. No Windows, pode ser `py`. Com `--so`, o script confere só o que o estágio escreveu, e o que outro estágio escreveu fica como está.

1. `conferir_nota: ok`: siga.
2. Com problemas: corrija e rode de novo. O problema continua depois de duas correções? Não é parada. O destino depende do estágio:
   - Plan e Design: mostre ao usuário e resolvam juntos;
   - Build: vai para os candidatos a Atenção, com os problemas;
   - Verify: vira item da Atenção, dentro do limite de 5, e o excedente vai para a nota;
   - Ship e Close: vai para o relatório final do estágio.
3. Script com erro ou sem Python 3: acrescente `conferir_nota indisponivel (<motivo>)` aos skips da linha do estágio e siga.

Na parada, o script não roda, porque o estágio não escreveu a própria linha.

## Nomes e caminhos na nota

O caminho de arquivo do repositório e o `arquivo:linha` envelhecem quando o código muda. Na nota:

- **Texto que se relê para entender a task:** de `Objetivo` a `Perguntas em aberto`, o `Design`, o resumo do diff e o `Resultado`. Cite cada peça pelo nome real, como componente, service, rota, model, coleção ou módulo. Uma peça nova é citada pelo módulo ou pela camada em que entra. Quem lê acha a peça por busca no código. Esse texto não leva caminho nem `arquivo:linha`. A exceção é o comando de reprodução do fix.
- **Registro de um momento:** as evidências e a resposta da investigação, a `Execucao`, os `Desvios`, a `Verificacao` e a `Entrega`. Aqui caminho e `arquivo:linha` valem. Uma seção que cita `arquivo:linha` sem commit registrado diz uma vez em que código leu: `Lido em: <hash curto>`, ou `mudancas fora de commit` sem PR. Task em dois repositórios: `<repositorio>/arquivo:linha`, com um hash por repositório.

## Sem subagente

Quando não é possível disparar subagente, quem dispararia faz o trabalho, numa passagem separada:

- releia do zero só o brief e as fontes que ele aponta, sem usar conclusão de passagem anterior;
- confira como se o trabalho fosse de outro: rode de novo testes, lint e build e compare com o plano;
- a reprovação vira uma nova passagem, com o brief original e a lista objetiva do que falhou;
- registre o desvio "sem subagente" na nota.

Vale para Build, Verify e Ship. Cada skill acrescenta só o que é próprio dela.
