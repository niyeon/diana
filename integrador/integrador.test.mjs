
import test from 'node:test';import assert from 'node:assert/strict';
import {execFileSync,spawnSync} from 'node:child_process';
import {mkdirSync,mkdtempSync,writeFileSync,readFileSync,existsSync,readdirSync,copyFileSync,renameSync} from 'node:fs';
import {join,dirname} from 'node:path';import {fileURLToPath} from 'node:url';
import {proposta,gravarAceite,gravarDesign,conferirBuild,reciboGit,publicarNotaSemSobrepor} from './integrador.mjs';
const helper=fileURLToPath(new URL('./diana.mjs',import.meta.url));
const ptr='.diana/notes/LAB-01.md';
function git(d,...args){return execFileSync('git',['-C',d,...args],{encoding:'utf8',windowsHide:true}).trim();}
function caseRepo(){
 const d=mkdtempSync(join(process.cwd(),'cenario-'));
 git(d,'init','-b','main');git(d,'config','user.name','Diana Teste');git(d,'config','user.email','lab@example.invalid');git(d,'config','core.autocrlf','false');
 writeFileSync(join(d,'app.mjs'),"console.log('0 entradas');\n");git(d,'add','app.mjs');git(d,'commit','-m','fixture');
 const base=git(d,'rev-parse','HEAD'),note=join(d,ptr);mkdirSync(dirname(note),{recursive:true});
 const raw='---\ndiana: 2\npendencia-produto: nao\nid: LAB-01\nprojeto: estante\nbase: '+base+'\ntipo: fix\ntamanho: task\nstatus: rascunho\nestagio: plan\ndepende-de:\npai:\nacordo-aprovado:\ndesign-para:\n---\n\n# Ajustar saída\n\n## Objetivo\nListagem vazia mostra 0 itens na CLI.\n\n## Acordo\nP1: Mostrar 0 itens sem resultados.\nP2: Preservar saída da listagem cheia.\nModo: só local\n\n## Evidencias\nRoteiro observado na CLI do fixture.\n\n## Design\nDireção: corrigir somente o texto vazio.\nPreservações: P2\nProva: P1 pesquisar vazio e conferir 0 itens; P2 pesquisar cheio e conferir o texto anterior.\n\n## Registro\n';
 writeFileSync(note,raw);return {d,base,note,raw};
}
const put=(x,f)=>writeFileSync(x.note,f(readFileSync(x.note,'utf8')));
function approve(x){const a=proposta(x.d,ptr);return gravarAceite(x.d,ptr,a,a.confirme);}
function ready(x){approve(x);return gravarDesign(x.d,ptr);}
const stop=(fn,code)=>assert.throws(fn,e=>e.code===code,code);
const guard=x=>conferirBuild(x.d,ptr);
const ledger=x=>{const dir=join(x.d,'.git','diana-piloto-v2');return join(dir,readdirSync(dir).find(s=>s.endsWith('.json')));};
test('caminho real de proposta, aceite confirmado, Design e Build somente leitura',()=>{
 const x=caseRepo(),src=readFileSync(join(x.d,'app.mjs'));const proposal=proposta(x.d,ptr);
 assert.match(proposal.acordo,/P1: Mostrar 0 itens/);assert.equal(reciboGit(x.d,ptr).base,x.base);
 const a=gravarAceite(x.d,ptr,proposal,proposal.confirme);assert.equal(a.pronta,false);
 stop(()=>guard(x),'design_nao_pronto');
 const v=gravarDesign(x.d,ptr);assert.equal(v.pronta,true);
 const before=readFileSync(x.note,'utf8');
 assert.equal(guard(x).design,v.design);assert.equal(readFileSync(x.note,'utf8'),before);
 assert.deepEqual(readFileSync(join(x.d,'app.mjs')),src);
 const cli=spawnSync(process.execPath,[helper,'conferir-build',ptr],{cwd:x.d,encoding:'utf8'});
 assert.equal(cli.status,0,cli.stderr);assert.equal(JSON.parse(cli.stdout).pronta,true);
});
test('sem aceite não grava prontidão',()=>{const x=caseRepo();stop(()=>gravarDesign(x.d,ptr),'recibo_ausente');assert.equal(readFileSync(x.note,'utf8'),x.raw);});
test('confirmação negada ou proposta alterada na espera não escreve',()=>{
 const x=caseRepo(),p=proposta(x.d,ptr);stop(()=>gravarAceite(x.d,ptr,p,'NAO'),'confirmacao_nao_corresponde');
 put(x,t=>t.replace('Preservar saída','Alterar saída'));
 const updated=readFileSync(x.note,'utf8');stop(()=>gravarAceite(x.d,ptr,p,p.confirme),'confirmacao_nao_corresponde');assert.equal(readFileSync(x.note,'utf8'),updated);
});
test('CLI nunca aceita sem terminal interativo',()=>{
 const x=caseRepo();const run=spawnSync(process.execPath,[helper,'aprovar',ptr],{cwd:x.d,encoding:'utf8',input:'ACEITO qualquer\n'});assert.equal(run.status,1);assert.match(run.stderr,/aceite_exige_terminal_interativo/);assert.equal(readFileSync(x.note,'utf8'),x.raw);
});
for(const [title,from,to] of [['alterar Objetivo','Listagem vazia mostra 0 itens na CLI.','Listagem vazia mostra outro valor.'],['alterar Acordo','P2: Preservar saída','P2: Alterar saída']]){
 test(title+' bloqueia sem reemitir aceite',()=>{const x=caseRepo();ready(x);put(x,t=>t.replace(from,to));let d=readFileSync(x.note,'utf8');stop(()=>guard(x),'acordo_mudou_ou_sem_aceite');stop(()=>gravarDesign(x.d,ptr),'acordo_mudou_ou_sem_aceite');assert.equal(readFileSync(x.note,'utf8'),d);});
}
test('Registro operacional não renova nem invalida aceite',()=>{const x=caseRepo();const v=ready(x);put(x,t=>t+'Plan anotou o evento.\n');assert.equal(guard(x).design,v.design);});
test('novo commit na base para; novo Design na base vigente mantém aceite',()=>{
 const x=caseRepo(),v=ready(x);git(x.d,'commit','--allow-empty','-m','base mudou');const h=git(x.d,'rev-parse','HEAD');stop(()=>guard(x),'base_divergente');
 put(x,t=>t.replace('base: '+x.base,'base: '+h));stop(()=>guard(x),'design_desatualizado_ou_incompleto');
 const now=gravarDesign(x.d,ptr);assert.equal(now.acordo,v.acordo);assert.notEqual(now.design,v.design);
});
test('mesmo commit noutra branch para até nova prontidão',()=>{const x=caseRepo();ready(x);git(x.d,'switch','-c','nova-base');stop(()=>guard(x),'design_desatualizado_ou_incompleto');});
test('escrita interrompida deixa Design novo e marcador antigo legível, não libera',()=>{
 const x=caseRepo(),v=ready(x);put(x,t=>t.replace('corrigir somente o texto vazio','reusar o formatador existente'));
 assert.ok(readFileSync(x.note,'utf8').includes(v.design));stop(()=>guard(x),'design_desatualizado_ou_incompleto');
});
test('nota com marcadores gravados mas recibo ausente falha fechado',()=>{const x=caseRepo();ready(x);renameSync(ledger(x),ledger(x)+'.perdido');stop(()=>guard(x),'recibo_ausente');});
test('bloqueio de gravação pendente impede liberar mesmo com recibo antigo legível',()=>{
 const x=caseRepo();ready(x);writeFileSync(ledger(x)+'.lock','fixture');stop(()=>guard(x),'integrador_ocupado_ou_escrita_interrompida');stop(()=>gravarDesign(x.d,ptr),'integrador_ocupado_ou_escrita_interrompida');
});
test('nota pronta copiada para outra worktree não carrega aceite nem prontidão',()=>{
 const x=caseRepo();ready(x);const other=mkdtempSync(join(process.cwd(),'outra-'));git(x.d,'worktree','add','--detach',other,'HEAD');
 mkdirSync(dirname(join(other,ptr)),{recursive:true});copyFileSync(x.note,join(other,ptr));stop(()=>conferirBuild(other,ptr),'recibo_ausente');
});
test('caminho errado não escolhe nota boa e caminho fora da raiz não passa',()=>{
 const x=caseRepo();ready(x);stop(()=>conferirBuild(x.d,'.diana/notes/LAB-02.md'),'nota_ausente');
 stop(()=>conferirBuild(x.d,'../LAB-01.md'),'ponteiro_invalido');
 stop(()=>conferirBuild(x.d,'C:/LAB-01.md'),'ponteiro_invalido');
});
test('alterações já presentes na árvore, inclusive staged e arquivo novo, ficam intactas e impedem liberar',()=>{
 const x=caseRepo();ready(x);const file=join(x.d,'app.mjs');writeFileSync(file,'// pessoa editou\n');git(x.d,'add','app.mjs');writeFileSync(join(x.d,'novo.txt'),'não mover');stop(()=>guard(x),'checkout_com_alteracoes');assert.equal(readFileSync(file,'utf8'),'// pessoa editou\n');assert.equal(readFileSync(join(x.d,'novo.txt'),'utf8'),'não mover');
});
test('assume-unchanged não mascara alteração rastreada',()=>{const x=caseRepo();ready(x);git(x.d,'update-index','--assume-unchanged','app.mjs');writeFileSync(join(x.d,'app.mjs'),'mudou invisível');stop(()=>guard(x),'checkout_com_arquivos_git_ocultos');});
test('épico vazio, dependência ausente e pendência impedem proposta',()=>{
 for(const [change,reason] of [[t=>t.replace('tamanho: task','tamanho: epico'),'filhas_ausentes'],[t=>t.replace('depende-de:','depende-de: LAB-02'),'nota_ausente'],[t=>t.replace('pendencia-produto: nao','pendencia-produto: sim'),'nota_com_pendencia_ou_estado_invalido']]){const x=caseRepo();put(x,change);stop(()=>proposta(x.d,ptr),reason);}
});
test('critério não observado/no campo de prova não se infere da preservação mencionada',()=>{const x=caseRepo();approve(x);put(x,t=>t.replace('; P2 pesquisar cheio e conferir o texto anterior.','.'));stop(()=>gravarDesign(x.d,ptr),'criterio_sem_roteiro');});
test('modo de entrega: padrão do projeto sem campo, PR explícito e só local liberam Build',()=>{
 for(const [linha,modo] of [['','padrao_projeto'],['Modo: PR','pr'],['Modo: só local','so_local']]){
  const x=caseRepo();put(x,t=>t.replace('Modo: só local',linha));
  assert.equal(ready(x).modo,modo);assert.equal(guard(x).modo,modo);
 }
});
test('modo de entrega duplicado ou desconhecido bloqueia',()=>{
 for(const [linha,reason] of [['Modo: PR\nModo: só local','modo_de_entrega_duplicado'],['Modo: direto na main','modo_de_entrega_invalido']]){
  const x=caseRepo();put(x,t=>t.replace('Modo: só local',linha));stop(()=>proposta(x.d,ptr),reason);
 }
});
test('modo de entrega dentro de um exemplo não é uma diretiva',()=>{
 const x=caseRepo();put(x,t=>t.replace('Modo: só local','~~~\nModo: só local\n~~~'));
 assert.equal(ready(x).modo,'padrao_projeto');
});
test('modo de entrega mudado após o aceite invalida a prontidão',()=>{
 for(const [antes,depois] of [['Modo: só local','Modo: PR'],['Modo: PR','Modo: só local'],['Modo: só local','']]){
  const x=caseRepo();put(x,t=>t.replace('Modo: só local',antes));ready(x);
  put(x,t=>t.replace(antes,depois));stop(()=>guard(x),'acordo_mudou_ou_sem_aceite');
 }
});
test('nota rastreada é arquivo do produto e não é modificada pelo piloto',()=>{const x=caseRepo();git(x.d,'add',ptr);stop(()=>proposta(x.d,ptr),'nota_rastreada');assert.equal(readFileSync(x.note,'utf8'),x.raw);});

test('nota que existe em HEAD mas foi retirada do índice ainda é rastreada',()=>{
 const x=caseRepo();git(x.d,'add',ptr);git(x.d,'commit','-m','nota entrou no histórico');git(x.d,'rm','--cached','--',ptr);
 stop(()=>proposta(x.d,ptr),'nota_rastreada');
});
test('Direção vazia e Prova só com IDs não simulam prontidão',()=>{
 for(const mask of [s=>s.replace('Direção: corrigir somente o texto vazio.','Direção:'),s=>s.replace('P1 pesquisar vazio e conferir 0 itens; P2 pesquisar cheio e conferir o texto anterior.','P1 P2')]){
  const x=caseRepo();approve(x);put(x,mask);stop(()=>gravarDesign(x.d,ptr),'design_ou_prova_incompleto');
 }
});
test('se os campos derivariam uma nota acima do limite, não escreve nada',()=>{
 const x=caseRepo();put(x,s=>s+'a'.repeat(20000-Buffer.byteLength(s)));const before=readFileSync(x.note);
 const q=proposta(x.d,ptr);
 stop(()=>gravarAceite(x.d,ptr,q,q.confirme),'gravacao_invalidaria_nota');
 assert.deepEqual(readFileSync(x.note),before);
});
test('UTF-8 BOM no Windows é aceito e preservado',()=>{
 const x=caseRepo();put(x,s=>'\ufeff'+s);assert.equal(ready(x).pronta,true);
 assert.deepEqual([...readFileSync(x.note).subarray(0,3)],[239,187,191]);
});
test('publicar nota detecta edição interveniente e restaura exatamente o conteúdo recente',()=>{
 const x=caseRepo();put(x,s=>s+'edição nova\n');const recent=readFileSync(x.note,'utf8');
 const recover=join(x.d,'.git','rec');mkdirSync(recover);
 stop(()=>publicarNotaSemSobrepor(x.note,x.raw,x.raw+'conteúdo calculado\n',recover),'nota_mudou_antes_de_publicar');
 assert.equal(readFileSync(x.note,'utf8'),recent);assert.equal(readdirSync(recover).length,0);
});
test('gravar com sucesso preserva cópia de recuperação no metadata Git e não move produto',()=>{
 const x=caseRepo();approve(x);const where=dirname(ledger(x));const rec=readdirSync(where).find(f=>f.startsWith('recuperacao-'));
 assert.ok(rec);assert.equal(readFileSync(join(where,rec),'utf8'),x.raw);assert.equal(readFileSync(join(x.d,'app.mjs'),'utf8'),"console.log('0 entradas');\n");
});

test('editor recria a nota depois da conferência final, publicação exclusiva não sobrescreve',()=>{
 const x=caseRepo(),rec=join(x.d,'.git','rec-race');mkdirSync(rec);
 const program=[
   'const fs=require("node:fs"), md=require("node:module"), real=fs.linkSync;',
   'let injected=false;',
   'fs.linkSync=(from,to)=>{if(!injected&&String(from).includes("nota-nova-")&&String(to)===JSON.parse(process.argv[1]).note){injected=true;fs.writeFileSync(to,"edicao concorrente preservada\\n",{flag:"wx"});}return real(from,to);};',
   'md.syncBuiltinESMExports();const x=JSON.parse(process.argv[1]);',
   '(async()=>{const m=await import(require("node:url").pathToFileURL(x.core));',
   'try{m.publicarNotaSemSobrepor(x.note,x.raw,x.raw+"mudanca do integrador\\n",x.rec);process.exitCode=5;}catch(e){console.log(e.code);}})();'
 ].join('\n');
 const sub=spawnSync(process.execPath,['-e',program,JSON.stringify({core:fileURLToPath(new URL('./integrador.mjs',import.meta.url)),note:x.note,raw:x.raw,rec})],{encoding:'utf8',timeout:12000});
 assert.equal(sub.status,0,sub.stderr);assert.match(sub.stdout,/nota_recriada_durante_gravacao/);
 assert.equal(readFileSync(x.note,'utf8'),'edicao concorrente preservada\n');
 const backup=readdirSync(rec).find(k=>k.startsWith('recuperacao-'));assert.ok(backup);
 assert.equal(readFileSync(join(rec,backup),'utf8'),x.raw);
});

test('ausência de suporte a hard link não move nem perde a nota original',()=>{
 const x=caseRepo(),rec=join(x.d,'.git','rec-no-link');mkdirSync(rec);
 const program=[
  'const fs=require("node:fs"), md=require("node:module");',
  'fs.linkSync=()=>{const e=new Error("sem link em fixture");e.code="EXDEV";throw e;};',
  'md.syncBuiltinESMExports();const x=JSON.parse(process.argv[1]);',
  '(async()=>{const m=await import(require("node:url").pathToFileURL(x.core));',
  'try{m.publicarNotaSemSobrepor(x.note,x.raw,x.raw+"novo",x.rec);process.exitCode=5;}catch(e){console.log(e.code);}})();'
 ].join('\n');
 const sub=spawnSync(process.execPath,['-e',program,JSON.stringify({core:fileURLToPath(new URL('./integrador.mjs',import.meta.url)),note:x.note,raw:x.raw,rec})],{encoding:'utf8',timeout:12000});
 assert.equal(sub.status,0,sub.stderr);assert.match(sub.stdout,/publicacao_sem_sobreposicao_indisponivel/);
 assert.equal(readFileSync(x.note,'utf8'),x.raw);assert.deepEqual(readdirSync(rec),[]);
});
test('caixa de diretório diversa não abre a mesma nota por um ponteiro alternativo no Windows', {skip:process.platform!=='win32'},()=>{
 const x=caseRepo();ready(x);
 stop(()=>conferirBuild(x.d,'.diana/Notes/LAB-01.md'),'ponteiro_com_caixa_diferente');
});
test('critério indentado não some da cobertura e marcador malformado não é ignorado',()=>{
 const x=caseRepo();put(x,t=>t.replace('\nP2: Preservar','\n  - P2: Preservar').replace('; P2 pesquisar cheio e conferir o texto anterior.','.'));approve(x);
 stop(()=>gravarDesign(x.d,ptr),'criterio_sem_roteiro');
 const y=caseRepo();put(y,t=>t.replace('P2: Preservar','p 2: Preservar'));stop(()=>proposta(y.d,ptr),'formato_de_criterio_invalido');
});

function epico(){
 const x=caseRepo();
 writeFileSync(join(x.d,'.git','info','exclude'),'/.diana/notes/\n',{flag:'a'});
 const pasta=dirname(x.note),mae='.diana/notes/EP-01.md',b='.diana/notes/LAB-02.md';
 const alterar=(ref,fn)=>put({note:join(x.d,ref)},fn);
 const filha=x.raw.replace('pai:','pai: EP-01').replace('Modo: só local','');
 writeFileSync(x.note,filha);
 writeFileSync(join(pasta,'LAB-02.md'),filha.replace('LAB-01','LAB-02').replace('depende-de:','depende-de: LAB-01'));
 writeFileSync(join(x.d,mae),x.raw.replace('LAB-01','EP-01').replace('tamanho: task','tamanho: epico')+'\n## Filhas\n- LAB-01\n- LAB-02\n');
 const aceitar=()=>{const p=proposta(x.d,mae);return gravarAceite(x.d,mae,p,p.confirme);};
 return {...x,mae,b,alterar,aceitar};
}
test('épico mostra a divisão antes do aceite e impede troca silenciosa',()=>{
 const x=epico(),p=proposta(x.d,x.mae);
 assert.match(p.acordo,/LAB-02 .*depende de: LAB-01/);
 stop(()=>proposta(x.d,ptr),'aceite_na_mae');
 stop(()=>gravarDesign(x.d,x.mae),'epico_sem_build');
 stop(()=>conferirBuild(x.d,x.mae),'epico_sem_build');
 put(x,s=>s.replace('0 itens','outro texto'));
 stop(()=>gravarAceite(x.d,x.mae,p,p.confirme),'confirmacao_nao_corresponde');
});
test('filhas rejeitam ciclo, projeto divergente, PR sobre modo local e vínculo unilateral',()=>{
 const x=epico();
 for(const [a,b,erro] of [['depende-de:','depende-de: LAB-02','dependencia_ciclica'],['projeto: estante','projeto: outra','projeto_divergente'],['## Acordo','## Acordo\nModo: PR','modo_conflita_com_mae'],['pai: EP-01','pai: EP-02','vinculo_invalido']]){
  const orig=readFileSync(x.note,'utf8');writeFileSync(x.note,orig.replace(a,b));
  stop(()=>proposta(x.d,x.mae),erro);writeFileSync(x.note,orig);
 }
 x.alterar(x.mae,s=>s.replace('- LAB-02',''));
 stop(()=>gravarDesign(x.d,x.b),'filha_nao_aprovada');
});
test('aceite único, modo herdado, prova na base da filha e invalidação na retomada',()=>{
 const x=epico();
 stop(()=>gravarDesign(x.d,ptr),'recibo_ausente');
 x.aceitar();
 assert.equal(gravarDesign(x.d,ptr).modo,'so_local');
 stop(()=>gravarDesign(x.d,x.b),'dependencia_pendente');
 put(x,s=>s.replace('status: ativa','status: concluida').replace('estagio: design','estagio: ship'));
 stop(()=>gravarDesign(x.d,x.b),'entrega_sem_commit');
 put(x,s=>s+'\n## Entrega\nCommit: '+x.base+'\n');
 git(x.d,'commit','--allow-empty','-m','nova base');
 const head=git(x.d,'rev-parse','HEAD');
 x.alterar(x.b,s=>s.replace(x.base,head));
 stop(()=>gravarDesign(x.d,x.b),'dependencia_sem_prova_na_base');
 x.alterar(x.b,s=>s.replace('## Evidencias','## Evidencias\nLAB-01 @ '+head+': conferir a listagem vazia na CLI'));
 assert.equal(gravarDesign(x.d,x.b).pronta,true);
 const conferir=()=>conferirBuild(x.d,x.b);
 assert.equal(conferir().modo,'so_local');
 x.alterar(x.mae,s=>s+'\n## Revisão do Épico\nAguardando integração.\n');
 assert.equal(conferir().pronta,true);
 x.alterar(x.b,s=>s.replace('0 itens','outra entrega'));
 stop(conferir,'acordo_mudou_ou_sem_aceite');
 x.alterar(x.b,s=>s.replace('outra entrega','0 itens'));
 put(x,s=>s.replace('Commit: '+x.base,'Commit: '+'a'.repeat(40)));
 stop(conferir,'dependencia_fora_da_base_ou_inacessivel');
 put(x,s=>s.replace('a'.repeat(40),x.base)+'evidência mudou\n');
 stop(conferir,'design_desatualizado_ou_incompleto');
 x.alterar(x.mae,s=>s.replace('0 itens','outro resultado'));
 stop(conferir,'acordo_mudou_ou_sem_aceite');
});
test('task avulsa com dependência exige aceite da origem e prova válida',()=>{
 const x=caseRepo();
 writeFileSync(join(x.d,'.git','info','exclude'),'/.diana/notes/\n',{flag:'a'});
 const dep='.diana/notes/LAB-02.md',file=join(x.d,dep);
 writeFileSync(file,x.raw.replace('LAB-01','LAB-02'));
 put(x,s=>s.replace('depende-de:','depende-de: LAB-02').replace('## Evidencias','## Evidencias\nLAB-02 @ '+x.base+': conferido na CLI'));
 approve(x);
 stop(()=>gravarDesign(x.d,ptr),'recibo_ausente');
 const p=proposta(x.d,dep);gravarAceite(x.d,dep,p,p.confirme);
 put({note:file},s=>s.replace('status: rascunho','status: concluida')+'\n## Entrega\nCommit: '+x.base+'\n');
 assert.equal(gravarDesign(x.d,ptr).pronta,true);
 put({note:file},s=>s.replace('0 itens','novo resultado'));
 stop(()=>guard(x),'acordo_mudou_ou_sem_aceite');
});
