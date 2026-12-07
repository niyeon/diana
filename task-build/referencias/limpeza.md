# Limpeza do diff

Escopo: o diff da task contra a branch base, com as mudanças não commitadas. A limpeza mexe só no diff. Comentário antigo fora do diff fica como está.

A limpeza tem duas passagens, nesta ordem: **(a) limpeza geral** e **(b) comentários e supressões**. As duas seguem as "Regras" do fim.

## (a) Limpeza geral

Procure e corrija:

- **Defesa fora do normal:** `try/catch`, verificação de nulo ou validação em caminho interno que já recebe dado validado. A validação fica na fronteira: entrada da API, leitura de arquivo, resposta externa.
- **Cast para contornar tipo**, como `as any` ou `as unknown as X`, sem validação antes.
- **Aninhamento** que um retorno antecipado resolve.
- **Código morto** criado pela task: função, variável, import ou parâmetro sem uso.
- **Log de debug** e `console.log` deixados pela task.
- **Padrão diferente do arquivo:** nomes, formatação ou estrutura que não seguem o resto do arquivo.

## (b) Comentários e supressões

Rode num subagente de contexto limpo (passo 5 do `SKILL.md`). Quem escreveu o comentário tende a defendê-lo.

Por quê: um comentário de regra de negócio é o mesmo fato escrito em dois lugares, no código e na nota da task, no glossário ou no Contrato. Dois lugares acabam dizendo coisas diferentes. Ninguém mantém o comentário, e o agente que lê o código acredita nele. O porquê que precisa durar fica no título do teste, no glossário e nas decisões do vault. O porquê da mudança fica no corpo do commit e no PR. O rodapé `Task: <ID>` liga o commit à task e ao PR.

### Lista fechada do que fica

Só fica o comentário que cabe num destes casos:

1. licença;
2. restrição de dependência externa que não controlamos, como fornecedor, plataforma, protocolo ou firmware, com link quando houver;
3. documentação de contrato de API pública;
4. link para issue que explica uma restrição que o código não consegue expressar;
5. comentário que o contexto do projeto exige, por convenção documentada do repositório.

Todo o resto sai: narração, comentário que repete o código, regra de negócio, justificativa de contorno, código comentado, banner e separador. **Na dúvida, sai.**

### Surpresa no nosso próprio código

O comentário que explica um comportamento surpreendente do nosso código sai. No lugar dele, o código deixa a regra óbvia, por nome, extração de função, tipo ou teste com o nome da regra.

- A reescrita fica dentro do diff e não muda comportamento.
- A reescrita não cabe na task? Registre uma pendência na nota, como candidato a débito, e tire o comentário mesmo assim.
- O motivo da regra fica no título do teste. Motivo que cumpre as três condições de decisão de arquitetura e não está no vault entra nos candidatos a Atenção, como proposta de decisão.

### Supressão de lint ou de tipo

Supressão de lint ou de tipo, como `eslint-disable`, `@ts-ignore`, `# noqa` e `# type: ignore`, entra na lista de remoção. Leia a regra suprimida:

- regra só de estilo: a supressão fica;
- regra que protege a correção do código: remova a supressão e corrija o código;
- a correção sai do escopo da task: a supressão fica, e o caso entra nos candidatos a Atenção.

### "Não remover", "IMPORTANTE" e similares

A afirmação só vale depois de conferida. Confira a restrição: leia o código em volta, siga o símbolo citado e leia o histórico, pelo commit e pelo PR.

- Restrição confirmada: o comentário fica. A proposta de transformar a restrição num teste, num tipo ou numa checagem automática entra nos candidatos a Atenção. O dono decide no PR.
- Restrição não confirmada: o comentário sai.

### Relatório do subagente

O subagente só remove comentário e supressão e faz a reescrita que deixa a regra óbvia. Ele devolve:

- os arquivos tocados e a quantidade de comentários removidos;
- as reescritas feitas, com o símbolo e a regra;
- as pendências criadas, como candidatos a débito;
- as supressões removidas e as mantidas, com a regra de cada uma;
- as restrições conferidas, confirmadas ou não, com a prova.

## Regras

- O comportamento não muda.
- As edições são pequenas e focadas. A única reescrita permitida é a que troca um comentário por código que deixa a regra óbvia.
- Depois de limpar, confira como no passo 5.3 do `SKILL.md`.
