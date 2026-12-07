# Briefs dos revisores e do verificador

Todos recebem o diff, a lista de commits e ponteiros, como a nota da task e os documentos de padrão. Ninguém roda git de novo nem lê o repositório inteiro: só o arquivo extra que a lente exigir. Estilo e formatação são do lint, e ninguém os reporta.

## Pirâmide de lentes

Percorra de cima para baixo. Se o topo falha, o detalhe de baixo é desperdício.

| Nível | Lentes |
|---|---|
| **Alto** (`[Alto]`) | funcionalidade; design (camada certa, sem caminho paralelo, abstração na medida); correção (nulo, limite, await, borda, erro de rede ou de banco); contrato entre arquivos e entre back e front; cobertura de teste; lentes do projeto |
| **Médio** (`[Medio]`) | legibilidade (nome que engana, função longa ou aninhada demais, "esperteza"); documentação: código que parece bug mas é intencional pede primeiro a reescrita do código, com nome, extração, tipo ou teste. Comentário só se o caso está na lista fechada de `task-build/referencias/limpeza.md`. Contrato novo de API pública sem documentação |

## Revisor de Spec

> Compare o diff com a nota da task: `Definicao de pronto`, `Contrato`, `Decisoes`, `Fora do escopo` e `Design`. Reporte: (a) frase ausente ou parcial; (b) comportamento no diff que não foi pedido, ou seja, escopo a mais; (c) frase que parece implementada mas está errada; (d) **item do Contrato violado**: rota, formato, status, campo gravado, permissão ou log diferente do que está escrito; (e) frase sem teste com o mesmo título e sem desvio registrado; (f) item da etapa do changelog ausente ou errado. Cite a frase ou o item `Cn` em cada achado. Até 6 candidatos, mesmo incertos, com nível [Alto] ou [Medio]. Até 400 palavras.

## Revisor de Padrões

> Compare o diff com os padrões **documentados** do repositório (<lista de arquivos: CLAUDE.md, CONTRIBUTING, guias>) e com as **lentes do projeto** (<lista do contexto do projeto>). Reporte: (a) violação de padrão documentado, citando o arquivo e a regra; (b) lente do projeto não atendida, como ação de negócio sem log de auditoria. Não reporte omissão já registrada como consciente; (c) cobertura de teste: comportamento novo sem teste onde o projeto tem base de teste; (d) cheiros da lista base abaixo, **sempre como julgamento**, nunca como violação. Padrão documentado do repositório vence a lista base. Até 6 candidatos, com nível. Até 400 palavras.
>
> Lista base de cheiros, como julgamento: nome que não revela o que faz; código duplicado no diff; método que usa mais dados de outro objeto que do próprio; mesmos campos viajando juntos, um tipo querendo nascer; primitivo no lugar de conceito do domínio; mesmo switch ou if repetido; uma mudança lógica espalhada em muitos arquivos; abstração ou parâmetro para necessidade que a spec não tem; cadeia longa `a.b().c().d()`; função que só repassa; arquivo que passa de 1.000 linhas por causa do diff; `if` avulso inserido em fluxo que não é da task.

## Atacante do diff

> Quebre esta mudança. Intenção: <resumo da Definição de pronto>. Prove cada achado com uma execução contra o código real: teste que falha, script de reprodução ou saída de comando que mostra o comportamento errado. Trabalhe numa cópia isolada ("Cópia isolada" no passo 3 do `SKILL.md`). Reporte cada achado com título, comando exato, saída obtida e saída que a intenção exige. Deixe de fora tudo o que você não executou: estilo, nomes, estrutura e riscos que dependem de mudança futura. Nenhum achado é um resultado válido.

## Raio de impacto

> O que esta mudança pode quebrar **fora do diff**? Não liste chamadores, porque o grep faz isso. Procure onde o grep não alcança: JSON que outra parte lê, coluna ou índice do banco, contrato com o front, formato de mensagem, feature flag, código a três passos de distância, versão da biblioteca. Encontre **o fato que torna a mudança segura** e prove-o executando código real, numa cópia isolada ("Cópia isolada" no passo 3 do `SKILL.md`). Diga até onde chegou: (1) afirmado, (2) linha apontada, (3) caminho de falha percorrido, (4) executado, (5) reproduzido no app. Reporte os riscos confirmados, com como quebra, `arquivo:linha`, chance, custo e como checar, e os riscos descartados, com o porquê.

## Verificador

Um verificador por candidato sobrevivente.

> Candidato: <achado, revisor de origem, nível>. Decida com prova. `CONFIRMADO`: mostre o `arquivo:linha` ou a execução que prova. `REFUTADO`: mostre a prova de que não procede, como decisão registrada, código que trata o caso ou teste que cobre. Sem prova para nenhum dos dois: `PLAUSIVEL`. Se executar código, trabalhe numa cópia isolada ("Cópia isolada" no passo 3 do `SKILL.md`). Não conserte nada.
