# Comprovar no app real

## Ambiente

- **Padrão: um ambiente local isolado,** iniciado por esta verificação, com banco de teste populado (seed) e conta de teste. A skill `verify` do projeto define como subir, conferir a saúde, operar e desligar.
- **Ambiente compartilhado com dados reais de clientes:** nunca opere, a menos que o contexto do projeto autorize de forma explícita e defina limites.
- **Senha e código de autenticação do usuário:** nunca digite. Use só as credenciais de conta de teste definidas na configuração local do projeto.
- **LGPD:** uma tela mostra dado pessoal? Não copie para a nota, o PR ou o commit. Descreva de forma genérica, como "lista com 12 dispositivos".
- Desligue tudo o que você subiu. A evidência fica, e o ambiente vai embora.

## Padrão de prova

- Percorra o **caminho real do usuário**, não um atalho interno nem um endpoint de teste.
- Capture a **ação e o estado resultante**, não só a tela final.
- Confira o **efeito colateral** junto com o visível: registro gravado, chamada feita, mensagem enviada.
- Prefira o texto da página, o status das chamadas de rede e o console à captura de tela. Use captura só quando a evidência é visual.
- O status de rede prova regra de backend, como 403 para perfil sem acesso.
- **A comprovação falhou?** Antes de culpar o código, confira o método de observação: instância certa, branch certa, seed certo.
- **Modo de teste ou "dry-run":** confirme pelo que acontece, como arquivos e rede, não pelo nome.

## Sem skill `verify` no projeto

- API: tente comprovar por HTTP contra o backend local com banco de teste, se o contexto do projeto disser como subir.
- Tela ou caminho não alcançável: marque `nao comprovado - sem skill verify` e gere o **roteiro manual** para o PR. O roteiro tem o perfil, os passos, o resultado esperado por critério e quais passos gravam dado.

## Criar a skill `verify` do projeto

Isso se faz uma vez por projeto. Gere `.claude/skills/verify/SKILL.md` no repositório do projeto, ou no pacote tocado, num monorepo. Escreva para um agente que nunca viu o app.

1. **Investigue o repositório, não o usuário:** a superfície (web, API, CLI), como sobe localmente, como um agente opera (Playwright, HTTP, PTY), que evidência dá para capturar e se duas instâncias rodam lado a lado.
2. Escreva as seções obrigatórias, com comandos reais do projeto:
   - **Launch:** o comando que sobe do zero, com migração e seed, e como saber que está pronto para uso;
   - **Doctor:** uma checagem só de leitura, como processo de pé, versão certa e porta nossa;
   - **Drive:** como operar, com seletores estáveis, como rótulo acessível e atributo de teste, nunca coordenada;
   - **Evidence:** o que capturar e onde guardar;
   - **Cleanup:** como desligar o que foi iniciado. Nunca mate processo pelo nome.
3. **Mapa de funcionalidades:** crie `.claude/skills/verify/features/README.md` e um arquivo por funcionalidade principal, começando com 3 a 5. Cada arquivo diz o que é, como o usuário chega, como operar, que estado final prova que funciona e as armadilhas. Nunca enfraqueça um roteiro para ele passar.
4. **Prove a skill:** rode uma vez de ponta a ponta, com launch, doctor, uma funcionalidade, evidência e cleanup. Confirme que a evidência sobreviveu ao cleanup.

## Números

A task produz ou melhora um número? Responda com evidência antes de reportar:

1. **Qual é o gargalo?** Por que não é o dobro?
2. **Estava ajustado como em produção?** Build de produção, mesmas configurações e mesmos dados.
3. **Passa de algum limite físico?** Se passa, mediu outra coisa, como cache, no-op ou bug.
4. **Teve erro?** Conte as falhas. Uma resposta rápida pode ser uma rejeição.
5. **Reproduz?** Ao menos 5 execuções por lado, alternadas. Reporte a mediana e a faixa.
6. **Importa?** Meça também o caminho de ponta a ponta que o usuário espera.
7. **O trabalho aconteceu?** A requisição chegou, o dado foi gravado, o resultado foi usado.

Sem resposta para 4 e 7, ou sem o gargalo nomeado: o veredito é `inconclusivo`.
