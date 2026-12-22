# Diana v2.0.0-rc.1

Cinco skills para levar uma demanda do acordo à entrega: **Plan → Design → Build → Verify → Ship**. O integrador confere a entrada do Build para uma task avulsa ou filha de épico, incluindo suas dependências, independentemente de a entrega ser local ou por PR. Ele não publica nada: Ship segue o padrão de entrega do projeto ou a exceção registrada no Plan.

## Primeiro fix no Windows (Codex Local)

Requisitos: Node.js 22+, Git e um checkout local em NTFS (ou outro filesystem que permita hard links entre a nota e os metadados Git). Use um **clone descartável limpo**, com um commit inicial, não uma worktree vinculada. Extraia o pacote **fora** desse clone.

```powershell
$Pacote = 'C:\testes\Diana-v2.0.0-rc.1'
$Repo = 'C:\testes\meu-projeto-piloto'
node "$Pacote\instalar.mjs" $Repo
Set-Location $Repo
$Diana = "$Pacote\integrador\diana.mjs"
$Nota = '.diana/notes/PIL-01.md'
```

O instalador copia as cinco skills para `.agents/skills/` só nessa cópia e as mantém, junto com `.diana/notes/`, fora do diff pelo exclude local do Git. Não substitui skills ou notas existentes, não modifica arquivos versionados e não instala nada globalmente. Abra um chat novo do Codex **nessa pasta**, depois de instalar.

1. **Plan.** Peça a `task-plan` para reproduzir um fix pequeno com dados fictícios e preparar `.diana/notes/PIL-01.md` a partir do [modelo](integrador/MODELO-PIL-01.md). Mostre o modelo ao agente. Declare `Modo: só local`, use a base Git completa, numere os critérios (`P1:`, `P2:`) e deixe `acordo-aprovado` e `design-para` em branco. Use `PIL-01` ou outro ID com um só hífen, igual ao nome do arquivo. Não peça ao agente para registrar um “aprovado” na nota.
2. **Aceite.** No PowerShell do checkout, rode `node $Diana aprovar $Nota`. Leia o combinado e digite o `ACEITO` mostrado. `aceite_registrado` com `pronta: false` é esperado: o acordo está aceito, mas falta o Design. Este é o único aceite humano; não precisa repetir em chat.
3. **Design.** No chat do Plan, diga que o aceite foi registrado e peça `task-design`. Na mesma nota, preserve o acordo e preencha `Direção:`, `Preservações:` e `Prova:`, com roteiro por critério. Depois rode `node $Diana design $Nota`. Siga só se retornar `design_registrado` com `pronta: true`.
4. **Build.** Abra outro chat **na mesma cópia**, passe o caminho da nota e o caminho do integrador. Antes de editar, o agente roda `node $Diana conferir-build $Nota` e para se não obtiver `pronta: true`. Peça provas antes/depois do fix e registro do candidato exato na nota.
5. **Verify e Ship.** Podem seguir no chat do Build. Chame `task-verify` na mesma nota. Se liberar o candidato, chame `task-ship`. Neste piloto, a entrega termina no rascunho local. Não faz push, PR remoto, merge nem CI remoto.

Não apague a nota enquanto a tarefa precisar de retomada, prova ou entrega. Ela é uma nota de trabalho, não documentação do projeto. O pacote não a arquiva nem a remove automaticamente.

## Skills e orquestração

As skills dizem o que cada passo precisa receber, provar, registrar e quando parar. A pessoa ou o bot do projeto escolhe sessões, modelos, worktrees ou cópias de branch, caminhos de trabalho e etapas a chamar. O projeto também escolhe o template do PR. Nenhum bot é exigido para o piloto, e a última palavra sobre merge continua humana.

Mais detalhes no [Guia de execução](GUIA-DE-EXECUCAO.md).

## Manutenção e versões

Este é um projeto mantido pelo autor. Você pode usar e adaptar uma cópia conforme a [licença MIT](LICENSE). Ao mudar uma skill, compare o comportamento anterior com o novo nos cenários afetados, incluindo quando ela deve parar. Prefira uma regra em um só lugar e referências que o agente abra apenas quando precisar.

Rode os testes na raiz:

```sh
node --test integrador/integrador.test.mjs tests/instalacao.test.mjs tests/pacote.test.mjs
```

O histórico de mudanças está no [changelog](CHANGELOG.md). No GitHub, as notas automáticas da Release complementam esse resumo com a lista de PRs. As atribuições e licenças de terceiros ficam junto às skills.
