# Diana

Cinco skills para conduzir uma demanda de desenvolvimento desde o entendimento do problema até a entrega revisável.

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
