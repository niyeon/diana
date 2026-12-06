# Contribuir com a Diana

## Principio: erro mecanico vira checagem, nao texto

Cada linha de uma skill disputa a atencao do agente com as outras. Texto longo dilui a atencao, e regra que ninguem tira vira sedimento: fica porque acrescentar parece seguro e tirar parece arriscado.

1. **Erro mecanico** (formato, campo, contagem, secao que falta): a correcao e uma checagem (script, teste, lint). Quando a checagem entra, o texto que ela substitui sai da skill no mesmo PR.
2. **Julgamento** (aprovar, decidir, escolher a forma): fica em texto, no lugar mais curto e unico. Regra que vale para mais de um estagio fica em `task-comum/regras.md`; a skill cita, nao repete.
3. **Todo PR que acrescenta texto** procura o que tirar: regra duplicada, passo que nenhum caso usa, frase que a checagem ja cobre.
4. **Nenhum texto de skill passa de 20 KB** (`scripts/conferir_tamanho.py`, no CI): SKILL.md, regras, referencias e templates. Passou: corte ou divida, nao aumente o limite.

A checagem que existe hoje: `task-comum/conferir_nota.py`, que todo estagio roda antes de sincronizar o vault ("Conferir a nota" em `task-comum/regras.md`). Regra nova de formato da nota entra em `task-comum/nota.py` (leitura comum ao conferidor e ao `scripts/metricas.py`), com teste em `scripts/tests/`.

## Antes do PR

```text
python -m unittest discover scripts/tests
```

O CI (`.github/workflows/testes.yml`) roda os mesmos testes e o limite de tamanho em Linux e Windows em todo PR. Teste novo prova que pega o erro: rode uma vez com o codigo quebrado de proposito e veja o teste falhar.

## Fontes

- Matt Pocock, `writing-for-agents`: sedimento, espalhamento (sprawl) e fonte unica da verdade. <https://github.com/mattpocock/skills> (`skills/productivity/writing-for-agents/SKILL.md`).
- pstack, `principle-encode-lessons-in-structure`: "If the fix is structural, only use the structural fix. The instruction is the symptom." <https://github.com/michael-denyer/pstack-claude> (`plugins/pstack/skills/principle-encode-lessons-in-structure/SKILL.md`).
