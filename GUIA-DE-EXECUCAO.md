# Como conduzir um projeto com a Diana

Leia este guia ao configurar o projeto ou retomar sem contexto. Para começar, aponte o executor para esta pasta e disponibilize as cinco pastas de `skills/` com seus arquivos de apoio. Abra o SKILL.md inteiro da etapa e as referências aplicáveis. Se uma sessão nova não descobrir as skills, passe o caminho do pacote. O fluxo pode ser conduzido por uma pessoa, um bot ou um orquestrador.

As cinco etapas podem ser chamadas pelo nome ou pelo modelo. Ao delegar, indique a etapa e onde parar. A escolha automática não autoriza editar o produto sem aceite e Design nem publicar sem liberação.

No Claude Code, Plan, Design e Build permitem a leitura dos arquivos da própria pasta global em `~/.claude/skills/` durante a invocação. Se o executor abrir o SKILL.md diretamente pelo caminho, confira também o acesso aos arquivos de apoio. A leitura direta não ativa essa permissão.

## Escolher a versão

Na primeira configuração ou ao atualizar, consulte as [releases oficiais](https://github.com/niyeon/diana/releases). Use a estável mais recente, salvo escolha explícita de outra revisão. Uma tag isolada, uma prévia ou a ponta da branch main não comprovam uma release estável. Se não puder confirmar a versão pedida, pare antes de alterar o ambiente e informe o que falta.

Use o guia e as cinco skills da mesma revisão. Depois de configurar ou atualizar, confira os arquivos de apoio e abra cada SKILL.md no ambiente de uso. Se houver delegação, teste a descoberta ou o caminho explícito em uma sessão nova. Informe a revisão ativa, o que validou e eventuais limitações.

## Instalação global

Confira a versão com `node --version`. É necessário Node.js 24 ou superior para instalar e conferir as cópias.

O [instalador opcional](README.md#instalação-global-opcional) usa as pastas padrão do usuário atual. Se o projeto já fornece as mesmas skills, confira qual revisão o executor abre antes de adicionar outra cópia. Para perfis personalizados ou tarefas fixadas, pode continuar usando o pacote diretamente. O guia permanece na raiz dele.

O comando verifica todos os destinos escolhidos antes de criar pastas. Copia apenas skills ausentes, preserva outras skills e compara caminhos e bytes com a origem. Diferenças, links dentro das skills e vínculos nas pastas de destino interrompem a instalação. Confira a procedência do pacote separadamente.

Use o mesmo seletor para instalar e conferir. A conferência é somente leitura.

| Executor | Instalar | Conferir |
| --- | --- | --- |
| Claude Code | `node instalar.mjs --claude` | `node instalar.mjs --verify --claude` |
| Codex | `node instalar.mjs --codex` | `node instalar.mjs --verify --codex` |
| Ambos | `node instalar.mjs --both` | `node instalar.mjs --verify --both` |

Sem seletor, `--verify` confere só os destinos onde detecta ao menos uma pasta da Diana. Pode passar com um executor inteiro ausente. Se nenhum for encontrado, falha. O código de saída é zero no sucesso e um em erro ou cancelamento.

**Se a instalação parar no meio**, confira com o mesmo pacote e seletor. Uma cópia pode estar completa e a outra parcial. Se só faltarem pastas inteiras, repita a instalação. Se houver arquivos ausentes, divergentes ou excedentes dentro de uma skill, preserve a pasta afetada fora dos diretórios de descoberta e repita a instalação. Identifique o alvo de qualquer link antes de mexer nele. Confira de novo ao terminar.

Valide em sessão nova se o executor lista as cinco skills e abre os arquivos de apoio. A comparação de arquivos sozinha não demonstra descoberta pelo aplicativo.

## Primeira conversa

Consulte as instruções do repositório, a memória do projeto e a configuração existente do executor. Confira as ferramentas disponíveis, a base de desenvolvimento e como o projeto entrega mudanças. A branch padrão do remoto pode ser diferente da base de trabalho. Não crie arquivos de configuração por rotina.

Apresente o que descobriu e proponha os padrões abaixo apenas para o que falta decidir. Agrupe as escolhas em uma pergunta curta. Por exemplo:

> Partimos de develop. Você quer manter Plan e Design nesta conversa e usar uma worktree por tarefa, com sessões separadas para Build, Verify e Ship? Proponho guardar as notas em ~/Diana/estante, entregar por PR sem merge e manter a worktree até você autorizar a limpeza. Quer ajustar algum ponto ou escolher modelos para as delegações?

Adapte a proposta ao ambiente. Confirme antes de adotar os padrões. Guarde as escolhas no lugar que o projeto já usa, como a memória do bot ou instruções locais autorizadas. Se não houver memória persistente, combine onde guardar um resumo curto. Só volte a perguntar diante de lacuna relevante, mudança ou conflito. Uma investigação simples pode terminar no chat sem configurar a implementação.

## Atualizar uma instalação

Identifique a revisão ativa e compare as mudanças no [changelog](CHANGELOG.md) e no guia da versão de destino com as instruções do projeto. Se a revisão já for a mesma e os arquivos conferirem, valide a instalação sem reinstalar.

Preserve preferências, personalizações, notas, evidências e cópias em uso. Se houver conflito ou uma versão fixada incompatível com o pedido, esclareça antes de substituir. Mantenha a revisão anterior disponível para tarefas em andamento. Não troque a versão de uma tarefa em curso sem combinar a transição.

Para trocar as cópias globais, aguarde o fim das sessões que as usam. Confira com o pacote antigo e o seletor correspondente. Resolva divergências antes de prosseguir. Mova as cinco pastas de cada destino escolhido para um backup separado por executor, fora das pastas de descoberta. Instale e confira com o novo pacote.

Atualize as referências do executor para o pacote conferido. Informe o que mudou e o que ficou pendente. A atualização por si só não inicia uma tarefa de produto.

## Retomar em uma nova conversa

Recupere as instruções e a configuração existentes. Use a revisão já adotada para a tarefa. Se faltar o caminho do pacote ou da nota, consulte o perfil do projeto e pergunte apenas pelo que não conseguir localizar. Não reinstale nem repita a configuração inicial por falta de histórico do chat.

Para uma tarefa nova, comece pelo Plan. Para uma tarefa em andamento, confira na nota vigente onde parou, a base, o estado real dos arquivos e os limites autorizados. Siga a etapa correspondente, sem repetir entregas confirmadas.

## Papéis e modelos

Plan e Design continuam na sessão aberta pela pessoa, com o modelo que ela escolheu. Não relance a conversa nem troque esse modelo ao ler uma configuração. Se não houver sessão interativa, use o condutor já escolhido pelo executor ou combine a escolha.

O [exemplo de modelos](modelos.exemplo.json) é opcional. É uma referência para o executor interpretar, não um arquivo carregado automaticamente. Respeite a configuração já adotada. Sem preferência definida, proponha uma distribuição entre as opções disponíveis. Uma escolha de modelo não autoriza uso de contas nem envio de dados.

- Configure Build, Verify e Ship por papel. Os contrapontos de Plan, Design e Verify são independentes e só entram quando a skill pedir. Prefira contexto novo e, quando permitido, outro modelo ou provedor. Reaproveite uma leitura válida.
- Antes de delegar, consulte o catálogo autorizado do executor. Dentro da família escolhida, use a versão estável mais recente disponível e compatível com o esforço indicado. Não deduza versões pelo nome nem escolha uma prévia automaticamente. Para fixar a versão, acrescente `"versao": "identificador-exato"` ao papel. Uma escolha explícita da pessoa prevalece para o escopo indicado.
- Se modelo, versão, esforço ou catálogo não puderem ser confirmados, informe a limitação. Siga uma alternativa previamente autorizada ou pergunte antes de substituir. Não recomece uma sessão em andamento por causa de uma atualização. Registre a seleção efetiva na execução do bot ou na nota quando houver delegação.
- Sem delegação, combine a condução manual. Separe implementação e revisão com nova leitura das evidências. Informe quando não houve revisão independente. Preserve as exigências de revisão do projeto.

### Como escolher o contraponto

Quando Plan, Design ou Verify pedir contraponto, respeite primeiro a escolha explícita para essa etapa. Se o projeto adotou o exemplo, consulte `por_provedor_da_etapa` pelo provedor do modelo que conduz a etapa naquele momento. O nome do aplicativo e o modelo do orquestrador não determinam essa escolha.

- Se um modelo da OpenAI conduz, prefira Opus em esforço alto.
- Se um modelo da Anthropic conduz, prefira Astra em esforço alto.

Por exemplo, uma conversa com Codex pode delegar Verify ao Opus. Nesse caso, o contraponto do Verify é Astra, mesmo que o Plan tenha usado Opus como contraponto.

Se o provedor não estiver identificado ou mapeado, use uma alternativa já autorizada ou pergunte. Para outro provedor, prefira uma família de provedor diferente quando permitido. A troca de contraponto não muda o modelo principal.

## Onde fica cada coisa

| Conteúdo | Destino sugerido |
|---|---|
| Spec da task, do acordo à entrega | Uma nota por ID em `<workspace>/<projeto>/tasks/` |
| Acordo comum, divisão e Revisão do Épico | Nota mãe em `<workspace>/<projeto>/epicos/` |
| Logs extensos, imagens e provas recuperáveis | `<workspace>/<projeto>/evidencias/<ID>/`, referenciados na nota |
| Pesquisa solicitada para guardar | `<workspace>/<projeto>/pesquisas/` |
| Especificação funcional, regras de produto e operação duradouras | Fonte oficial existente, por padrão `docs/` no repositório |
| Convenções para agentes e comandos básicos | Instruções do projeto e README, conforme a convenção local |

Exemplo de organização para o projeto estante: mantenha o código em `Projetos/estante/`, a nota em `Projetos/_workspace/estante/tasks/EST-12.md` e a cópia temporária em `Projetos/_worktrees/estante/EST-12/`. Resolva os caminhos relativos a partir da raiz combinada, mesmo depois de mudar de pasta.

Escolha um workspace persistente, acessível às sessões autorizadas e fora do repositório e das worktrees descartáveis. Crie só o que usar. Se já houver um sistema de tarefas, combine qual é a origem canônica e referencie-a. Não mantenha duas specs concorrentes. Se a origem estiver inacessível, pare a passagem e resolva o acesso. Não escolha uma cópia pela data ou pelo ID.

Se o comportamento muda uma instrução permanente, identifique a fonte no Plan, atualize-a junto com a implementação e confira no Verify. Não leve logs, caminhos privados ou histórico da task para a documentação. Se nada duradouro mudou, dispense o documento. Não guarde segredos nem dados reais nas evidências.

## Da nota à entrega

Antes de cada escrita externa autorizada, inclusive fora do Ship, registre na nota a ação, o destino e o conteúdo ou revisão. Confira o registro na origem antes de agir e anote o resultado. Se faltar a resposta, consulte o destino antes de repetir. Se a consulta for inconclusiva, pare. Use o mesmo registro no Ship.

Ao delegar, informe a revisão do pacote Diana e como conferir os arquivos usados. Se a instalação permitir alterações locais e houver dúvida sobre a versão, compare o conteúdo com a revisão indicada.

1. **Plan e Design.** Registre a base observada e o aceite da revisão exata do acordo. Use uma referência recuperável à confirmação e ao texto aprovado, como uma revisão imutável ou um registro do executor com o conteúdo aceito. Na operação manual, guarde a confirmação com o texto aprovado em um histórico recuperável, separado da parte editável da nota. Referencie-o no registro. Compare com o texto vigente na retomada. Um status escrito pelo agente não comprova aceite.
2. **Preparar a execução.** Depois do Design, crie uma worktree isolada por task implementável na base confirmada. Cada filha usa sua própria worktree. Em épico local, combine quem reúne os rascunhos, como e em qual base. No Design da filha dependente, comprove o resultado necessário na base combinada. Antes de editar no Build, confira se ele está presente e provado na cópia preparada. Se o ambiente exigir outra estratégia, combine uma cópia isolada ou uma execução manual que preserve o trabalho existente. Confira a identidade do repositório, a branch, o commit completo e a árvore real antes de editar.
3. **Trocar de sessão.** Abra sessões distintas de Build, Verify e Ship na mesma worktree da task. Passe o caminho da skill, a origem e a revisão da nota, a base, a cópia, os limites e as referências de provas e candidato quando existirem. Confira o retorno contra a skill. Se as provas ou ressalvas da nota contradisserem o veredito, pare e devolva ao Verify o ponto em dúvida. Se a nota tiver campos de status e etapa, atualize-os ao registrar a passagem. HEAD sozinho não identifica arquivos modificados ou novos. Use o commit de uma árvore limpa ou uma identificação reproduzível do conjunto de arquivos e conteúdos.
4. **Retomar.** Em interrupção ou devolução, registre na mesma nota a origem, o motivo, a evidência, o estado dos arquivos e o que falta resolver. Preserve a versão de partida. Retome no Build quando a correção couber na direção vigente. Se a direção mudou, volte ao Design. Se o acordo mudou, volte ao Plan. Após alterar o candidato, passe pelo Verify antes de entregar. Pode retomar a sessão do Verify se ela permaneceu independente de quem implementou ou corrigiu. Caso contrário, use outra sessão independente. Reavalie o candidato e as provas afetadas. Não reinicie uma rodada sem fato novo.
5. **Entregar.** Proponha PR com CI e merge humano quando o projeto permitir. Respeite paradas no Verify, aprovações humanas e modo só local. Para aprovação visual, mostre capturas do candidato verificado e todas as diferenças conhecidas em relação à referência. Uma sessão encerrada não encerra a tarefa. Mantenha a worktree enquanto houver correção, CI, revisão ou retomada pendente. Para removê-la, siga a autorização combinada e confira antes se há trabalho exclusivo e se a nota e as provas sobreviverão. Nunca faça limpeza só por idade.

Ferramentas podem automatizar essas conferências. Sem elas, mostre as observações que sustentam a decisão. Se não houver como confirmar um requisito obrigatório, pare e indique o que falta. Guarda manual não garante exclusão de escritas simultâneas. Combine um único responsável pela escrita de cada nota e confira a revisão antes de salvar.
