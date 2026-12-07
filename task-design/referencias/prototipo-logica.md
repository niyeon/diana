# Protótipo de lógica

Responde "essa regra, esse modelo de estados ou essa forma de dados aguenta os casos reais?". Gera **um arquivo HTML único**, que qualquer pessoa abre com dois cliques e opera com botões.

## Passos

1. **Escreva a pergunta** no topo da página, visível, e não só num comentário.
2. **Isole a lógica num módulo puro** dentro de um `<script>`, sem DOM e sem `document`. A página chama o módulo, e nada vai no sentido contrário. Escolha a forma que responde à pergunta:
   - reducer `(estado, acao) => estado`, para eventos discretos;
   - máquina de estados, quando "quais ações são permitidas agora" faz parte da pergunta;
   - funções puras sobre um tipo simples, quando não há estado atual.
3. **Monte a página** em linguagem do domínio, não do código:
   1. o título e a pergunta numa linha;
   2. o **estado atual** num painel legível, com campos rotulados em vez de JSON cru. Ele se atualiza a cada clique e destaca o que mudou;
   3. **botões livres**, um por ação, sempre disponíveis;
   4. **roteiros guiados**, um por aba, com a descrição do cenário e os botões na ordem. Cada roteiro começa de um estado inicial conhecido. Inclua o caminho feliz, um caso de borda difícil e a tentativa de algo que deveria ser proibido.
4. Use HTML, CSS e JS inline, sem framework e sem servidor. O visual é limpo e sem animação.
5. Entregue o arquivo. Os momentos úteis são "espera, isso não deveria ser possível" e "eu achava que X seria diferente". São erros na ideia, encontrados antes do código.

## Depois da resposta

- Registre na nota a pergunta, os cenários testados e a resposta.
- O módulo puro validado pode ser levado ao código real no Build, com testes. A página HTML fica na branch `prototype/<ID>`.
