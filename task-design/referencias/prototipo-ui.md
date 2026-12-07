# Protótipo de UI

Responde "como deve parecer?". Gera **3 variantes estruturalmente diferentes**, no máximo 5, para o usuário comparar no navegador.

## Onde montar

- **Preferido: dentro da página real.** As variantes ficam na rota que já existe, com os dados, o cabeçalho e o menu reais, trocadas por `?variant=A|B|C`. Uma variante isolada numa página vazia parece sempre boa e esconde problemas.
- Algo novo que vai morar dentro de uma página existente, como uma nova seção, um novo card ou um novo passo de fluxo: monte dentro dessa página.
- **Último caso: uma rota nova**, com `prototype` no nome, seguindo a convenção de rotas do projeto.

## Passos

1. Escreva a pergunta e o plano numa linha, no topo do arquivo. Exemplo: "3 variantes do painel do sensor via `?variant=`, na rota `/sensores/:id`".
2. Gere as variantes. Elas precisam diferir em **layout, hierarquia da informação ou ação principal**, não só em cor ou texto. Use a biblioteca de componentes do projeto. Duas saíram parecidas? Refaça uma com uma restrição explícita, como "sem grade de cards".
3. Ligue as variantes a um seletor único. Os dados continuam sendo buscados acima do seletor. Só a renderização muda.
4. Ponha uma barra flutuante no rodapé, com seta anterior, nome da variante e seta seguinte. As setas do teclado também trocam a variante, exceto com foco num campo de texto. A barra atualiza o `?variant=` na URL e não aparece no build de produção.
5. O protótipo é só de leitura. Uma variante que precise gravar usa stub.
6. Entregue a URL e as chaves das variantes. O retorno mais útil costuma ser "o cabeçalho da B com a lateral da C".

## Depois da escolha

- Registre na nota a variante escolhida e o motivo.
- Todas as variantes e o seletor ficam na branch `prototype/<ID>`. A main não recebe nada do protótipo.
- O Build reescreve a variante escolhida com testes e tratamento de erro. O código do protótipo nunca é promovido direto.
