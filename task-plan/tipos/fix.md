# Tipo: fix

Comportamento errado que já existe. O Plan prova que o bug existe, qual é o sintoma exato e qual é a causa. O Design decide a correção.

## Definição de pronto

- O sintoma exato do usuário reproduz antes da correção (vermelho) e não reproduz depois (verde).
- Formato das frases:
  - `Quando <condição que dispara o bug>, entao <comportamento correto>.`
  - `O comando <comando de reprodução> passa de vermelho para verde.`
- Acrescente ao menos uma frase de não regressão do comportamento vizinho.
- Das 5 categorias, use as que o bug toca. Bug de concorrência usa `repeticao`; bug de permissão usa `acesso indevido`. As outras ficam `nao se aplica - <motivo>`.
- O Contrato tem só o que a correção muda no que outra parte enxerga, como um código de erro novo. A correção não muda nada visível além do sintoma? Escreva `C1. Nada muda alem do comportamento das frases.`

## Investigação (passo 3)

1. **Monte o ciclo de feedback antes de qualquer hipótese.** O ciclo é um comando que:
   - [ ] você já rodou ao menos uma vez, com o comando e a saída à mostra;
   - [ ] reproduz o **sintoma exato** que o usuário descreveu, não um erro parecido;
   - [ ] dá o mesmo resultado a cada execução; para bug intermitente, a taxa de reprodução é alta e conhecida;
   - [ ] roda em segundos;
   - [ ] roda sem humano.

   As opções, nesta ordem: teste que falha; script HTTP contra o servidor local; chamada de CLI com entrada fixa; script de navegador; reprodução de payload capturado; harness mínimo; bissecção com `git bisect run`, quando o bug surgiu entre dois estados conhecidos.

   Sem ciclo, sem hipótese. Não conseguiu montar o ciclo: pare e liste o que tentou. Peça ao usuário acesso ao ambiente que reproduz, um artefato capturado (log, HAR) ou permissão para instrumentar.
2. **Minimize.** Reduza a reprodução ao menor cenário que ainda falha. Corte um elemento por vez e rode o ciclo de novo.
3. **Encontre a causa.** Liste as hipóteses e elimine cada uma com evidência de execução: log, instrumentação ou teste. Comece pela hipótese que elimina mais espaço do problema. Em regressão, use o histórico ("por que é assim") para achar a mudança que introduziu o bug.
4. **Registre na nota:** o comando de reprodução, a saída antes, a causa confirmada com a evidência e as hipóteses descartadas.

Os artefatos de investigação ficam numa pasta descartável da task, definida no contexto do projeto, e não entram no commit. O Design decide se o teste de reprodução vira o primeiro teste do Build.

**Segredos:** antes de mostrar a saída de um comando, troque segredos e dados de cliente por `<REDACTED>`.

## Exceção: fix focado

A entrevista pode ter uma rodada só quando **todas** as condições valem:

- a evidência de execução mostra a causa num subsistema só;
- a correção não muda assinatura, schema, permissão, segurança, concorrência nem contrato de API;
- existe um ciclo de feedback barato que cobre a falha;
- não há design concorrente nem evidência contraditória.

Registre na nota a evidência de cada condição. Uma condição falhou depois: volte ao fluxo completo. O tamanho do patch, sozinho, nunca justifica a exceção.

## Causa não encontrada

Mude o tipo para `investigacao`. O resultado do Plan passa a ser o que foi descoberto e o próximo passo de investigação.
