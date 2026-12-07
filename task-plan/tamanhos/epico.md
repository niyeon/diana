# Tamanho: épico

O caminho está claro, mas o trabalho não cabe numa task. O épico é uma **nota-mãe**, com a spec do todo, e uma **nota-filha** por fatia.

## Passos

1. Escreva a spec do todo na nota-mãe: passo 7 do `SKILL.md`, com `tamanho: epico`.
2. **Refatoração prévia:** uma mudança de estrutura facilita o resto? Ela é a primeira fatia. "Torne a mudança fácil, depois faça a mudança fácil."
3. **Divida em fatias verticais:**
   - Cada fatia atravessa todas as camadas necessárias: banco, API, tela e testes. A divisão nunca é por camada, como "primeiro o back, depois o front".
   - Cada fatia pode ser demonstrada ou verificada sozinha.
   - Cada fatia cabe numa sessão do agente.
   - Cada fatia declara de quais fatias depende e o esforço estimado: P, M ou G.
4. **Exceção, refatoração ampla:** uma mudança mecânica que quebra muitos pontos de uma vez segue esta sequência. Exemplos: renomear coluna, trocar tipo compartilhado.
   1. **Expandir:** acrescente a forma nova ao lado da antiga. Nada quebra.
   2. **Migrar em lotes:** um lote por pacote ou pasta. Cada lote depende do expandir.
   3. **Contrair:** remova a forma antiga. Depende de todos os lotes.
5. **Mostre a divisão ao usuário como mapa em ondas:**
   - **Ondas:** a onda 1 tem as fatias sem dependência. Uma fatia entra na onda seguinte à mais tardia das fatias de que precisa. Fatias da mesma onda podem rodar em paralelo.
   - **Por fatia:** título; esforço; de que depende e por quê; por que existe, ou seja, o que falta sem ela; o que entrega de ponta a ponta.
   - **Caminho crítico:** a cadeia de dependências com o maior esforço somado, com P=1, M=2 e G=3. Atraso nela atrasa o épico.
   - **Formato:** o do contexto do projeto, como página ou diagrama. Sem ele, uma lista agrupada por onda.

   Pergunte: a granularidade está certa? As dependências estão certas? Alguma fatia deve ser unida ou dividida? Dá para tirar alguma fatia do caminho crítico? Repita até o usuário aprovar.
6. **Crie as notas-filhas** a partir de `templates/spec.md`, na ordem das dependências. As que não dependem de nada vêm primeiro.
   - `tamanho: task`, `pai: [[<nota-mae>]]`, `depende-de: [[<notas>]]`, vazio se não houver.
   - O `Objetivo` é o que a fatia entrega. A fatia tem critérios de aceite próprios.
   - Faça link para as decisões da nota-mãe, sem copiá-las.
   - Na linha `plan` do `Registro de etapas`, os passos pulados são os da mãe: `skips: ver nota-mae`.
7. Na nota-mãe, liste as filhas por onda, com o que cada uma entrega, e marque o caminho crítico.

## Fronteira

Uma fatia está livre para começar quando todas as notas de `depende-de` estão `concluida`.

Cada fatia passa pelo `/task-design` sozinha. Faça o Design de uma fatia por vez.
