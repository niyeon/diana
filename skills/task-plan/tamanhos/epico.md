# Épico
O acordo comum foi confirmado, mas o trabalho pede fatias que se podem verificar separadamente. Uma fatia entrega um resultado completo, não só uma camada. Refatoração ampla pode usar expandir, migrar em lotes e contrair, com prova a cada etapa.

Ao dimensionar, rascunhe a divisão a partir do acordo: resultado, critérios próprios, dependências reais e ordem. Inclua a **Revisão do Épico** como última etapa na nota mãe, indique quem a executa e de quais entregas depende. Apresente a divisão para validar; não repita a aprovação do escopo. Se dividir mudar o resultado ou alguma exclusão, retorne ao ponto afetado do Plan. Aguarde a validação antes de encaminhar qualquer filha.

Ao registrar, mantenha mãe e filhas na mesma base de planejamento. A mãe contém acordo comum confirmado, ligações para as filhas e critérios integrados para a Revisão do Épico. Registre a revisão na mãe, separada das fatias de implementação. Cada filha de implementação contém critérios próprios, dependências e um ponteiro estável para a mãe; o acordo comum continua vinculante e não é copiado. Se o acordo da mãe não estiver acessível ou a fatia divergir dele, pare.

Mantenha referências estáveis entre as notas na origem combinada. Vincule o aceite ao acordo comum e à divisão apresentada. Se algo mudar, siga as dependências reais. Reavalie apenas as fatias afetadas, sem invalidar uma irmã independente por mudança em outra.

Quando uma filha deixar um compromisso para outra, registre na mãe a origem, a filha de destino e o que ela deverá comprovar. Referencie a evidência original, mesmo que a nota de destino ainda não exista. Se a prova já for obrigatória na filha atual, ela continua bloqueante até ser obtida ou até que o Plan confirme a mudança do acordo com a pessoa.

Para iniciar o Design, indique a primeira filha aprovada e sem dependências pendentes. Design é da filha e lê o acordo comum pelo ponteiro, não da mãe. A nota da filha é a fonte para Design e Build.

A Revisão do Épico começa quando as entregas necessárias estiverem na base combinada. Confira nessa base os critérios integrados do acordo: reaproveite provas das filhas que ainda valem e rode as provas que dependem das entregas juntas. Ajuste a profundidade ao risco da integração, não à quantidade de tasks. Registre a base e sua versão, as evidências e a conclusão na mãe; só a encerre com os critérios integrados comprovados. A revisão não exige Build nem PR próprio; encaminhe correções separadamente.
