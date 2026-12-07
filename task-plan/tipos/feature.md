# Tipo: feature

Comportamento novo. Vale também para `docs` e `infra`, até existir arquivo próprio.

## Definição de pronto

- Preencha as 5 categorias do ponto de vista de quem usa: `Quando <ator> <faz ação> <em condição>, entao <resultado observável>.`
- Escreva uma frase por comportamento. Toda frase é verificável no aplicativo real ou na API. Evite frase que depende de detalhe interno.
- `acesso indevido` é obrigatória quando a feature lê ou grava dado com dono, como outro cliente, outra entidade ou outro local.
- `repeticao` é obrigatória quando a feature grava algo: clique duplo, duas requisições simultâneas.
- O Contrato fixa o que a tela, a API e o banco expõem: rotas, campos, status, permissões e logs.

## Investigação (passo 3)

1. Encontre o **precedente**: uma funcionalidade parecida que já existe no projeto. Ela indica o padrão de código e de teste.
2. Identifique onde a feature encosta: telas, rotas, services, coleções ou tabelas.
3. Liste os termos novos do domínio que a feature cria.

## Entrevista (passo 5)

Garanta que a fronteira cobre:

- quem usa e o que muda para essa pessoa;
- o comportamento nos casos de borda, como lista vazia, erro de rede, permissão negada e dado inválido;
- os termos do domínio novos ou alterados;
- o que fica **fora da v1**.

Pergunta de forma ou de comportamento que só se resolve vendo, como "como deve parecer": registre em `Perguntas em aberto`. O Design resolve com protótipo descartável.

## Tamanho

A feature tem mais de um comportamento que pode ser entregue sozinho? Considere `epico` e divida em fatias verticais.
