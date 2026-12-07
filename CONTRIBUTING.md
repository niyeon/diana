# Contribuir com a Diana

## Principios

1. **Evidencia decide; referencia informa.** A mudanca nasce de uma licao real (issue de uma task, numero do `scripts/metricas.py`), nao so de uma referencia ter a ideia. Antes de mudar, veja como as referencias ("Creditos e licencas" do README) tratam o tema. A comparacao e o porque da mudanca vao no corpo do PR.
2. **Divergencia registrada.** Quando a Diana escolhe diferente da fonte, o motivo fica na secao `## Divergencias` do `NOTICE.md` da skill, para a discussao nao voltar. Regra de `task-comum` vai no NOTICE do estagio que a adaptou.
3. **Subtrair antes de somar.** Cada linha de uma skill disputa a atencao do agente com as outras. Texto que ninguem tira vira sedimento: fica porque acrescentar parece seguro e tirar parece arriscado.
   - **Erro mecanico** (formato, campo, contagem, secao que falta) vira checagem (script, teste, lint). A checagem entra e o texto que ela substitui sai no mesmo PR. Regra nova de formato da nota entra em `task-comum/nota.py`, lido pelo conferidor e pelo `scripts/metricas.py`.
   - **Julgamento** (aprovar, decidir, escolher a forma) fica em texto, no lugar mais curto e unico. Regra de mais de um estagio fica em `task-comum/regras.md`; a skill cita, nao repete.
   - Todo PR que acrescenta texto mostra o que tirou, ou onde procurou sem achar: regra duplicada, passo que nenhum caso usa, frase que a checagem ja cobre.
   - Nenhum texto de skill passa de 20 KB (`scripts/conferir_tamanho.py`, no CI): SKILL.md, regras, referencias e templates. Passou: corte ou divida, nao aumente o limite.
4. **Estrutural, nao costura.** Corrija na causa, nao onde o sintoma apareceu. Regra que nao serve e reescrita, nao remendada com excecao por cima.
5. **Uma mudanca por PR.** Adaptou algo de uma fonte: o `NOTICE.md` muda no mesmo PR. O merge e do mantenedor.

## Antes do PR

```text
python -m unittest discover scripts/tests
```

O CI (`.github/workflows/testes.yml`) roda os mesmos testes e o limite de tamanho em Linux e Windows em todo PR.

- **Checagem nova:** prove que ela pega o erro. Rode uma vez com o codigo quebrado de proposito e veja o teste falhar.
- **Texto de skill:** escreva segundo o `ESTILO.md` e simule. Rode a skill antiga e a nova sobre a mesma nota ficticia, cada uma num agente novo, e compare as decisoes. Se a mudanca so simplifica o texto, as decisoes tem que ser iguais.
- **Revisao:** um agente de contexto limpo revisa o diff com as fontes (issue, nota, referencias). Ele nao recebe a conclusao de quem escreveu.

## Depois do merge

Compare o relatorio mensal do `scripts/metricas.py` de antes e de depois do merge. Piorou: a mudanca sai. Ficou igual: fica so se tirou texto ou se e guarda de seguranca ou de risco.

## Fontes

- Matt Pocock, `writing-for-agents`: sedimento, espalhamento (sprawl) e fonte unica da verdade. <https://github.com/mattpocock/skills> (`skills/productivity/writing-for-agents/SKILL.md`).
- pstack, principios `encode-lessons-in-structure` ("If the fix is structural, only use the structural fix. The instruction is the symptom."), `subtract-before-you-add` e `fix-root-causes`. <https://github.com/michael-denyer/pstack-claude> (`plugins/pstack/skills/principle-<nome>/SKILL.md`).
- pstack, `no-prose`: texto de agente so fica se provar valor, por ablacao cega. A simulacao da Diana e inspirada nela, sem cegamento nem replicas. So no original: <https://github.com/cursor/plugins> (`pstack/skills/no-prose/SKILL.md`).
