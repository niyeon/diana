# TDD: o ciclo

O título de cada teste é a **frase da `Definicao de pronto`**, igual: `quando ..., entao ...`.

Para **cada teste** do plano de testes da etapa, nesta ordem:

1. **Escreva um teste, só um.** Ele descreve o comportamento do critério de pronto. O valor esperado vem da spec ou de um exemplo conhecido, nunca do código.
2. **Rode e veja falhar pelo motivo certo.** Leia a mensagem de falha. Ela precisa mostrar o sintoma esperado, como "esperado alerta, recebido sem alerta". Falha por erro de importação, de sintaxe ou de função inexistente **não conta**: ajuste até a falha ser o sintoma. Guarde a saída para o relatório.
3. **Escreva o mínimo de código** para esse teste passar. Refatorar e "aproveitar para melhorar" ficam para depois.
4. **Rode e veja passar.** Guarde a saída.
5. Rode a suíte do módulo. Tudo verde: próximo teste.

Ao fim da etapa, confira que os testes da etapa e dos módulos tocados estão verdes, e o type check também, se houver. Depois faça o commit local. A suíte completa roda uma vez, no passo 5 do `SKILL.md`. A exceção é o fix: o teste de reprodução tem commit próprio antes da correção, vermelho ou marcado como falha esperada ("Por tipo" no `SKILL.md`).

## Teste que nasce verde

Um teste que já passa no passo 2, como o de não regressão, ainda não provou nada. Prove o vermelho por **mutação temporária**:

1. Copie cada arquivo que vai mutar para uma pasta temporária fora do repositório.
2. Quebre, no código de produção, o comportamento que o teste protege, com um valor errado ou um efeito pulado.
3. Rode o teste e veja o vermelho pelo motivo certo. Guarde a saída e o `diff -u` da cópia para o arquivo mutado.
4. Desfaça copiando o arquivo de volta. Desfaça sempre pela cópia, nunca com `git checkout`, `git restore`, `git stash` ou `git reset`: a etapa tem mudanças sem commit, e o git as desfaz ou esconde junto com a mutação.
5. Confira byte a byte que o arquivo é igual à cópia, por exemplo com `cmp`.
6. No relatório, escreva `mutacao: <diff guardado no passo 3> | vermelho: <trecho>`.

Comportamento sem código do projeto para quebrar, da etapa ou antigo, como o comportamento padrão do framework sem nenhuma linha do projeto: escreva `mutacao impossivel: <motivo>`. Isso vai para os candidatos a Atenção.

## O que é um bom teste

- Passa pela **interface pública**, o mesmo seam que o chamador usa. Nunca por função privada ou detalhe interno.
- Quebra quando o comportamento quebra e continua passando quando só o interno muda.
- Lê como uma especificação: o nome diz qual capacidade existe, como "gera alerta quando a leitura é igual ao limite".
- Tem uma ideia só, com **uma asserção por verbo do `entao`**. Em "registra o erro e segue com os outros", o registro do erro também é conferido.
- **Etapa que troca ou remove uma validação:** liste os casos que a antiga barrava, como vazio, só espaços, nulo e formato. Mostre o teste que cobre cada um na nova.

## Anti-padrões proibidos

- **Todos os testes primeiro, todo o código depois.** O ritmo é um teste, um código, e repete.
- **Teste preso à implementação:** mock de colaborador interno, teste de método privado, verificação por canal lateral, como consultar o banco em vez de usar a interface.
- **Teste tautológico:** o esperado é calculado do mesmo jeito que o código, como `expect(soma(a, b)).toBe(a + b)`. Ele passa por construção.
- **Mudar o teste para casar com o código errado.** Teste do plano errado: pare a etapa e reporte ao líder.
- **Enfraquecer asserção** ou marcar teste como `skip`, `only` ou `todo` para a suíte ficar verde.

## Mock

Use mock só na **fronteira do sistema**:

- envio de e-mail, SMS e mensageria;
- API de terceiros;
- relógio e aleatoriedade, para o teste ser determinístico.

**Banco:** use o banco de teste do projeto, conforme o guia de testes do projeto. O projeto tem banco de teste? Então o banco não leva mock.

O próprio código, como services, utils e módulos internos, nunca leva mock.

## Bug real fora do escopo: falha esperada

Um teste, novo ou existente, falha por um **bug real que não é desta task**:

1. Deixe o bug sem correção, porque o escopo cresceria. Deixe o teste sem alteração e sem pulo.
2. Marque o teste como **falha esperada** no recurso do framework, como `test.fails` no Vitest ou `xfail` no pytest. Ponha um comentário que aponta a linha nos débitos do projeto.
3. Acrescente a linha na lista de débitos do projeto, na seção de bugs conhecidos se houver. A linha se entende sozinha: o que falha, onde, por que importa, e o ID da task. O Close troca o ID pelo link de origem.

A falha esperada passa enquanto o bug existe e **quebra quando alguém o corrige**. Quem corrigir troca por teste normal e apaga a linha do débito.

Bug dentro do escopo da task: corrija na task.

## Teste impraticável

O teste planejado exige infraestrutura cara, mock frágil, estado que só existe em produção ou fixture enorme? Não force. **Melhor nenhum teste novo do que um teste ruim.** Use a verificação executável mais próxima, como script, comando de reprodução ou automação de navegador, e registre como desvio, com o motivo.
