
import {readFileSync,writeFileSync,mkdirSync,readdirSync,lstatSync,realpathSync,renameSync,linkSync,openSync,closeSync,unlinkSync,existsSync,fsyncSync} from 'node:fs';
import {resolve,join,relative,basename,dirname,sep,isAbsolute} from 'node:path';
import {execFileSync} from 'node:child_process';
import {randomUUID} from 'node:crypto';
import {lerNota,identidadeAcordo,hash} from './nota.mjs';
const nope=(code,info)=>{let e=new Error(code);e.code=code;e.info=info;throw e;};
const same=(a,b)=>process.platform==='win32'?a.toLowerCase()===b.toLowerCase():a===b;
const safeEnv=Object.fromEntries(Object.entries(process.env).filter(([k])=>!/^GIT_/i.test(k)));
function git(root,args){
 try{return execFileSync('git',['--no-optional-locks','-C',root,'-c','core.fsmonitor=false',...args],{encoding:'utf8',env:{...safeEnv,GIT_OPTIONAL_LOCKS:'0',GIT_TERMINAL_PROMPT:'0'},stdio:['ignore','pipe','pipe'],timeout:10000,windowsHide:true,maxBuffer:32*1024*1024});}
 catch(e){if(e.code==='ENOBUFS')nope('repo_grande_para_piloto',args[0]);nope('git_indisponivel',String(e.stderr??e.message).trim().split('\n')[0].slice(0,230));}
}
function pathInside(parent,file){const p=relative(parent,file);return p!==''&&!isAbsolute(p)&&p.split(sep)[0]!=='..';}
function repoState(repo){
 const root=realpathSync(repo), top=realpathSync(git(root,['rev-parse','--show-toplevel']).trim());
 if(!same(root,top))nope('raiz_nao_e_checkout');
 if(git(root,['rev-parse','--is-bare-repository']).trim()!=='false')nope('checkout_invalido');
 const dotgit=realpathSync(git(root,['rev-parse','--absolute-git-dir']).trim());
 const head=git(root,['rev-parse','--verify','HEAD^{commit}']).trim();
 if(!/^(?:[a-f0-9]{40}|[a-f0-9]{64})$/.test(head))nope('base_invalida');
 const branch=git(root,['rev-parse','--abbrev-ref','HEAD']).trim();
 return {root,dotgit,head,branch,workspace:hash(JSON.stringify([root,dotgit]))};
}
function notePath(root,pointer){
 if(typeof pointer!=='string'||pointer.length>240||!/^([A-Za-z0-9_.-]+\/)*[A-Z][A-Z0-9]*-[0-9]+\.md$/.test(pointer))nope('ponteiro_invalido');
 const seg=pointer.split('/');
 if(seg.some(x=>x==='.'||x==='..'||x.toLowerCase()==='.git'||x.endsWith('.')||/^(con|aux|prn|nul|com[1-9]|lpt[1-9])(\.|$)/i.test(x)))nope('ponteiro_invalido');
 let p=root;
 for(const [i,s] of seg.entries()){
  if(process.platform==='win32'){
   const exact=readdirSync(p);
   if(!exact.includes(s)&&exact.some(x=>same(x,s)))nope('ponteiro_com_caixa_diferente',s);
  }
  p=join(p,s);let st;
  try {st=lstatSync(p);} catch(e){if(e.code==='ENOENT')nope('nota_ausente',pointer);throw e;}
  if(st.isSymbolicLink() || (i===seg.length-1?!st.isFile()||st.nlink!==1:!st.isDirectory()))nope('ponteiro_fora_ou_nao_regular',pointer);
  if(!pathInside(root,realpathSync(p)))nope('ponteiro_fora_ou_nao_regular',pointer);
 }
 return p;
}
function notTracked(root,pointer){
 const windows=process.platform==='win32';
 const index=git(root,['ls-files','-z','--',':(top,'+(windows?'icase,':'')+'literal)'+pointer]);
 if(index)nope('nota_rastreada',pointer);
 const tree=windows?git(root,['ls-tree','-r','--name-only','-z','HEAD']).split('\0').some(n=>same(n,pointer)):!!git(root,['ls-tree','-z','HEAD','--',pointer]);
 if(tree)nope('nota_rastreada',pointer);
}
function foraDeCercas(text){
 let fence=null;return (text??'').split('\n').filter(line=>{
  const m=/^ {0,3}([~\x60]{3,})(.*)$/.exec(line);
  if(!fence&&m&&/^([~]+|[\x60]+)$/.test(m[1])){fence=m[1];return false;}
  if(fence&&m&&m[1][0]===fence[0]&&m[1].length>=fence.length&&!m[2].trim()){fence=null;return false;}
  return !fence;
 }).join('\n');
}
function parseRaw(raw){return lerNota(raw.startsWith('\ufeff')?raw.slice(1):raw);}
function ler(ctx,pointer){
 const file=notePath(ctx.root,pointer);
 notTracked(ctx.root,pointer);
 if(lstatSync(file).size>20000)nope('nota_acima_do_limite');
 let raw,n;
 try{raw=new TextDecoder('utf-8',{fatal:true,ignoreBOM:true}).decode(readFileSync(file));n=parseRaw(raw);}
 catch(e){nope('nota_invalida',e.message);}
 if(n.dados.id+'.md'!==basename(pointer))nope('id_diferente_do_ponteiro');
 const modes=foraDeCercas(n.blocos.Acordo).split('\n').filter(x=>/^(?:- )?Modo:/iu.test(x.trim())).map(x=>x.trim().replace(/^- /,''));
 if(modes.length>1)nope('modo_de_entrega_duplicado');
 const explicit=modes[0]?.slice('Modo:'.length).trim();
 const modo=explicit===undefined?'padrao_projeto':explicit==='só local'?'so_local':explicit==='PR'?'pr':null;
 if(modo===null)nope('modo_de_entrega_invalido');
 const lines=foraDeCercas(n.blocos.Acordo).split('\n').map(x=>x.trim().replace(/^[-*][ \t]+/,''));
 const marker=/^(P[1-9]\d*)(?=[ .:\-–—→])/;
 if(lines.some(x=>/^P\s*\d/i.test(x)&&!marker.test(x)))nope('formato_de_criterio_invalido');
 const ids=lines.flatMap(x=>marker.exec(x)?.[1]??[]);
 if(!ids.length||ids.length!==new Set(ids).size)nope('criterios_p_ausentes_ou_repetidos');
 for(const field of ['acordo-aprovado','design-para'])if(!Object.hasOwn(n.dados,field))nope('campo_ausente',field);
 const acordo=n.deps.length?hash(JSON.stringify([identidadeAcordo(n),n.deps])):identidadeAcordo(n);
 return {raw,n,file,pointer,ids,modo,acordo};
}
function emPlanejamento(l){
 const d=l.n.dados;
 if(d['pendencia-produto']!=='nao'||!['rascunho','ativa'].includes(d.status)||!['plan','design'].includes(d.estagio))
  nope('nota_com_pendencia_ou_estado_invalido',d.id);
}
function validarGrafo(notas){
 const pilha=new Set(),prontas=new Set();
 function visitar(id){
  if(prontas.has(id))return;
  if(pilha.has(id))nope('dependencia_ciclica',id);
  const nota=notas.get(id);
  if(!nota)nope('dependencia_fora_do_epico',id);
  pilha.add(id);
  for(const dep of nota.n.deps)visitar(dep);
  pilha.delete(id);prontas.add(id);
 }
 for(const id of notas.keys())visitar(id);
}
function resumo(l){
 const d=l.n.dados;
 return '\n\n'+d.id+' ('+d.tipo+') — depende de: '+(l.n.deps.join(', ')||'nenhuma')+
  '\nObjetivo: '+l.n.blocos.Objetivo+'\nAcordo:\n'+l.n.blocos.Acordo;
}
// O aceite único cobre a divisão exibida, sem depender dos registros de execução.
function divisao(mae,obter){
 const d=mae.n.dados;
 if(d.tamanho!=='epico'||mae.n.deps.length||d.estagio!=='plan')nope('mae_invalida',d.id);
 emPlanejamento(mae);
 const linhas=(mae.n.blocos.Filhas??'').split('\n').filter(x=>x.trim());
 if(!linhas.length)nope('filhas_ausentes');
 const filhas=new Map();
 for(const linha of linhas){
  const id=/^- ([A-Z][A-Z0-9]*-[0-9]+)$/.exec(linha.trim())?.[1];
  if(!id||filhas.has(id)||id===d.id)nope('lista_de_filhas_invalida');
  const filha=obter(id),f=filha.n.dados;
  if(f.pai!==d.id||f.tamanho!=='task'||f.projeto!==d.projeto)nope('vinculo_invalido',id);
  if(mae.modo==='so_local'&&filha.modo==='pr')nope('modo_conflita_com_mae',id);
  if(filha.modo==='padrao_projeto')filha.modo=mae.modo;
  filhas.set(id,filha);
 }
 validarGrafo(filhas);
 mae.acordo=hash(JSON.stringify(['epico',mae.acordo,...Array.from(filhas.values(),f=>f.acordo)]));
 return filhas;
}
function provaDependencia(ctx,l,dep){
 const d=dep.n.dados,id=d.id;
 if(d.status!=='concluida'||d['pendencia-produto']!=='nao')nope('dependencia_pendente',id);
 const commits=foraDeCercas(dep.n.blocos.Entrega).split('\n').filter(x=>x.startsWith('Commit:'));
 const sha=commits.length===1&&/^Commit: ([a-f0-9]{40}|[a-f0-9]{64})$/.exec(commits[0])?.[1];
 if(!sha||sha.length!==ctx.head.length)nope('entrega_sem_commit',id);
 try{
  git(ctx.root,['merge-base','--is-ancestor',sha,ctx.head]);
 }catch(e){
  if(e.code!=='git_indisponivel')throw e;
  nope('dependencia_fora_da_base_ou_inacessivel',id);
 }
 const linhas=foraDeCercas(l.n.blocos.Evidencias).split('\n').filter(x=>x.startsWith(id+' @ '));
 const prefixo=id+' @ '+ctx.head+': ';
 if(linhas.length!==1||!linhas[0].startsWith(prefixo)||!linhas[0].slice(prefixo.length).trim())
  nope('dependencia_sem_prova_na_base',id);
 return [id,dep.acordo,dep.n.blocos.Entrega,dep.n.blocos.Evidencias??''];
}
function loaded(ctx,pointer,fase='execucao'){
 const l=ler(ctx,pointer),d=l.n.dados;
 emPlanejamento(l);
 l.resumo='';
 const notas=new Map([[d.id,l]]);
 function obter(id){
  if(!notas.has(id)){
   const ref=pointer.slice(0,pointer.lastIndexOf('/')+1)+id+'.md';
   const outra=ler(ctx,ref);
   if(outra.n.dados.projeto!==d.projeto)nope('projeto_divergente',id);
   notas.set(id,outra);
  }
  return notas.get(id);
 }
 if(d.tamanho==='epico'){
  if(fase!=='plan')nope('epico_sem_build');
  const filhas=divisao(l,obter);
  for(const f of filhas.values()){
   if(f.n.dados['pendencia-produto']!=='nao')nope('filha_com_pendencia',f.n.dados.id);
   l.resumo+=resumo(f);
  }
 }else if(d.pai){
  if(fase==='plan')nope('aceite_na_mae',d.pai);
  l.mae=obter(d.pai);
  const filhas=divisao(l.mae,obter);
  if(!filhas.has(d.id))nope('filha_nao_aprovada',d.id);
  noPendingWrite(ctx,l.mae);
  checkApproval(ctx,l.mae);
  l.acordo=hash(JSON.stringify([l.mae.acordo,l.acordo]));
 }else if(l.n.deps.length){
  l.resumo='\n\nDepende de: '+l.n.deps.join(', ');
  for(const nota of notas.values()){
   for(const id of nota.n.deps){
    const dep=obter(id);
    if(dep.n.dados.tamanho!=='task'||dep.n.dados.pai)nope('dependencia_incompativel',id);
   }
  }
  validarGrafo(notas);
 }
 if(fase==='execucao'&&l.n.deps.length){
  l.provas=l.n.deps.map(id=>{
   const dep=obter(id);
   if(!d.pai){noPendingWrite(ctx,dep);checkApproval(ctx,dep);}
   return provaDependencia(ctx,l,dep);
  });
 }
 notas.delete(d.id);
 l.contexto=notas;
 return l;
}
function conferirContexto(ctx,l){
 for(const outra of l.contexto.values()){
  const f=notePath(ctx.root,outra.pointer);
  if(l.provas&&!l.mae&&l.n.deps.includes(outra.n.dados.id)){noPendingWrite(ctx,outra);checkApproval(ctx,outra);}
  if(lstatSync(f).size>20000||!readFileSync(f).equals(Buffer.from(outra.raw)))nope('contexto_mudou',outra.pointer);
 }
 if(l.mae){noPendingWrite(ctx,l.mae);checkApproval(ctx,l.mae);}
}

function cleanliness(ctx,pointer){
 const hidden=git(ctx.root,['ls-files','-v','-z','--','.',':(top,exclude,literal)'+pointer]).split('\0').filter(x=>/^[a-zS] /.test(x));
 if(hidden.length)nope('checkout_com_arquivos_git_ocultos',hidden.slice(0,5));
 const raw=git(ctx.root,['status','--porcelain=v1','-z','--untracked-files=all','--ignore-submodules=none','--','.',':(top,exclude,literal)'+pointer]);
 if(raw)nope('checkout_com_alteracoes',raw.split('\0').filter(Boolean).slice(0,5));
}
function base(ctx,l){if(l.n.dados.base!==ctx.head)nope('base_divergente',{nota:l.n.dados.base,real:ctx.head});}
function receiptLocation(ctx,l,create){
 const dir=join(ctx.dotgit,'diana-piloto-v2');
 if(create){try{mkdirSync(dir,{mode:0o700});}catch(e){if(e.code!=='EEXIST')throw e;}}
 if(existsSync(dir)){
  const s=lstatSync(dir);if(!s.isDirectory()||s.isSymbolicLink()||!pathInside(ctx.dotgit,realpathSync(dir)))nope('origem_de_recibo_invalida');
 }
 return join(dir,hash(l.pointer)+'.json');
}
function noPendingWrite(ctx,l){
 const lock=receiptLocation(ctx,l,false)+'.lock';
 try{lstatSync(lock);nope('integrador_ocupado_ou_escrita_interrompida');}catch(e){if(e.code!=='ENOENT')throw e;}
}
function receipt(ctx,l){
 const p=receiptLocation(ctx,l,false);
 try{
  const s=lstatSync(p);if(!s.isFile()||s.isSymbolicLink()||s.nlink!==1||s.size>10000)nope('recibo_invalido');
  const r=JSON.parse(readFileSync(p,'utf8'));
  if(r.v!==1||r.workspace!==ctx.workspace||r.pointer!==l.pointer||r.id!==l.n.dados.id)nope('recibo_de_outra_copia');
  return r;
 }catch(e){if(e.code==='ENOENT')nope('recibo_ausente');if(e instanceof SyntaxError)nope('recibo_invalido');throw e;}
}
function checkApproval(ctx,l){
 const r=receipt(ctx,l);
 if(!r.approval||r.approval.agreement!==l.acordo||l.n.dados['acordo-aprovado']!==l.acordo)nope('acordo_mudou_ou_sem_aceite');
 return r;
}
function tech(ctx,l){
 const b=l.n.blocos;
 if(!b.Evidencias?.trim())nope('evidencias_ausentes');
 const design=foraDeCercas(b.Design);
 const m=/^(?:- )?Direção:[ \t]*(\S[^\r\n]*)$/m.exec(design);
 const p=/^(?:- )?Prova:[ \t]*([^\r\n]*)(?:\n([\s\S]*))?$/m.exec(design);
 const prova=p?[p[1],p[2]??''].join('\n').replace(/\n(?:- )?(?:Preservações|Direção|Risco|Alternativa):[\s\S]*/iu,'').trim():'';
 const detalhe=prova.replace(/\bP[1-9]\d*\b/g,'').replace(/[^\p{L}\p{N}]+/gu,'');
 if(!m||detalhe.length<6||/caminho técnico e padrão a reaproveitar|caminho que o Build deve seguir|ação\/roteiro na interface|ação na interface e observação esperada/i.test(design.trim()))nope('design_ou_prova_incompleto');
 for(const id of l.ids)if(!new RegExp('\\b'+id+'\\b').test(prova))nope('criterio_sem_roteiro',id);
 return hash(JSON.stringify([l.acordo,ctx.workspace,ctx.head,ctx.branch,l.provas??l.n.deps,b.Design,b.Evidencias]));
}
function patchFront(raw,keys){
 const bom=raw.startsWith('\ufeff')?'\ufeff':'';
 if(bom)raw=raw.slice(1);
 const m=/^---\r?\n([\s\S]+?)\r?\n---\r?\n/.exec(raw);
 let fm=m[1];
 for(const [k,v] of Object.entries(keys)){
  const re=new RegExp('^'+k+':[^\\r\\n]*','m');if(!re.test(fm))nope('campo_ausente',k);
  fm=fm.replace(re,()=>k+': '+v);
 }
 return bom+raw.slice(0,m.index)+m[0].replace(m[1],()=>fm)+raw.slice(m.index+m[0].length);
}
function atomic(file,content){
 const tmp=file+'.'+randomUUID()+'.tmp';
 let fd;
 try{fd=openSync(tmp,'wx',0o600);writeFileSync(fd,content,'utf8');fsyncSync(fd);closeSync(fd);fd=undefined;renameSync(tmp,file);}
 finally{if(fd!==undefined)closeSync(fd);try{unlinkSync(tmp);}catch(e){if(e.code!=='ENOENT')throw e;}}
}
// No-clobber publication of the note. Recovery copies are deliberately kept
// within worktree Git metadata, including after a successful operation.
export function publicarNotaSemSobrepor(file,expected,content,safeDir){
 const key=randomUUID(),staged=join(safeDir,'nota-nova-'+key+'.tmp'),backup=join(safeDir,'recuperacao-'+key+'.md');
 let moved=false;
 try {
  atomic(staged,content);
  // Confirm support from this source volume to the note directory before
  // moving the existing note. exFAT, permissions and cross-device fail here.
  const probe=join(dirname(file),'.diana-prova-link-'+key);
  try{linkSync(staged,probe);}catch(e){nope('publicacao_sem_sobreposicao_indisponivel',e.code);}
  unlinkSync(probe);
  // Moving first makes it possible to compare the actual file we took out of
  // the way, not just a prior read made before a concurrent edit.
  renameSync(file,backup);moved=true;
  const st=lstatSync(backup);
  if(!st.isFile()||st.isSymbolicLink()||st.nlink!==1||readFileSync(backup).compare(Buffer.from(expected,'utf8'))!==0)
   nope('nota_mudou_antes_de_publicar',basename(backup));
  // linkSync fails, never overwrites, if an editor recreated the path.
  try{linkSync(staged,file);}catch(e){
   if(e.code==='EEXIST')nope('nota_recriada_durante_gravacao',basename(backup));
   nope('publicacao_sem_sobreposicao_indisponivel',basename(backup));
  }
 }catch(e){
  if(moved){
   // If the name is already occupied by another edit, preserve both versions.
   try{linkSync(backup,file);unlinkSync(backup);}
   catch(recovery){if(recovery.code!=='EEXIST')nope('nota_requer_recuperacao',basename(backup));}
  }
  throw e;
 }finally{try{unlinkSync(staged);}catch(e){if(e.code!=='ENOENT')throw e;}}
}
function locked(ctx,l,fn){
 const target=receiptLocation(ctx,l,true), lock=target+'.lock';
 let fd;
 try{fd=openSync(lock,'wx',0o600);}catch(e){if(e.code==='EEXIST')nope('integrador_ocupado_ou_escrita_interrompida');throw e;}
 try{return fn(target);}finally{closeSync(fd);unlinkSync(lock);}
}
function sameSnapshot(ctx,l,raw=l.raw){
 conferirContexto(ctx,l);
 cleanliness(ctx,l.pointer);
 const next=repoState(ctx.root);
 if(next.workspace!==ctx.workspace||next.head!==ctx.head||next.branch!==ctx.branch)nope('checkout_mudou_durante_operacao');
 const f=notePath(next.root,l.pointer);
 if(lstatSync(f).size>20000||!readFileSync(f).equals(Buffer.from(raw,'utf8')))nope('nota_mudou_durante_operacao');
}
function commit(ctx,l,writeTo,newRaw,r){
 // Write receipt last: a partially written note must not confer readiness.
 try{parseRaw(newRaw);}catch(e){nope('gravacao_invalidaria_nota',e.message);}
 sameSnapshot(ctx,l);
 publicarNotaSemSobrepor(l.file,l.raw,newRaw,dirname(writeTo));
 sameSnapshot(ctx,l,newRaw);
 atomic(writeTo,JSON.stringify(r,null,2)+'\n');
 sameSnapshot(ctx,l,newRaw);
 const saved=receipt(ctx,l);
 if(JSON.stringify(saved)!==JSON.stringify(r))nope('recibo_diverge_apos_gravar');
}
export function proposta(repo,pointer){
 const c=repoState(repo),l=loaded(c,pointer,'plan');base(c,l);cleanliness(c,pointer);
 if(l.n.dados.estagio!=='plan')nope('acordo_somente_no_plan');
 return {ok:true,nota:pointer,base:c.head,projeto:l.n.dados.projeto,objetivo:l.n.blocos.Objetivo,acordo:l.n.blocos.Acordo+l.resumo,vinculo:l.acordo,confirme:'ACEITO '+l.acordo.slice(0,12)};
}
export function gravarAceite(repo,pointer,shown,confirmation){
 const c=repoState(repo),l=loaded(c,pointer,'plan');base(c,l);cleanliness(c,pointer);
 if(l.n.dados.estagio!=='plan')nope('acordo_somente_no_plan');
 if(l.acordo!==shown.vinculo||c.head!==shown.base||confirmation!=='ACEITO '+l.acordo.slice(0,12))nope('confirmacao_nao_corresponde');
 return locked(c,l,file=>{
  const r={v:1,workspace:c.workspace,pointer,id:l.n.dados.id,approval:{agreement:l.acordo,confirmedAt:new Date().toISOString(),headAtApproval:c.head},design:null};
  const next=patchFront(l.raw,{'acordo-aprovado':l.acordo,'design-para':''});
  commit(c,l,file,next,r);
  return {ok:true,nota:pointer,base:c.head,acordo:l.acordo,status:'aceite_registrado',pronta:false};
 });
}
export function gravarDesign(repo,pointer){
 const c=repoState(repo),l=loaded(c,pointer);base(c,l);cleanliness(c,pointer);
 const d=tech(c,l);
 locked(c,l,file=>{
  const old=l.mae?{v:1,workspace:c.workspace,pointer,id:l.n.dados.id,approval:{agreement:l.acordo,origem:l.mae.pointer}}:checkApproval(c,l);
  const r={...old,design:{marker:d,head:c.head,branch:c.branch,at:new Date().toISOString()}};
  const next=patchFront(l.raw,{'acordo-aprovado':l.acordo,status:'ativa',estagio:'design','design-para':d});
  commit(c,l,file,next,r);
 });
 return {...conferirBuild(repo,pointer),status:'design_registrado'};
}
export function conferirBuild(repo,pointer){
 const c=repoState(repo),l=loaded(c,pointer);base(c,l);cleanliness(c,pointer);
 noPendingWrite(c,l);
 const r=checkApproval(c,l);
 if(l.n.dados.status!=='ativa'||l.n.dados.estagio!=='design')nope('design_nao_pronto');
 const d=tech(c,l);
 if(r.design?.head!==c.head||r.design?.branch!==c.branch||r.design?.marker!==d||l.n.dados['design-para']!==d)nope('design_desatualizado_ou_incompleto');
 sameSnapshot(c,l);
 noPendingWrite(c,l);
 const atual=receipt(c,l);
 if(JSON.stringify(atual)!==JSON.stringify(r))nope('recibo_mudou_durante_conferencia');
 return {ok:true,pronta:true,nota:pointer,base:c.head,branch:c.branch,origem:'git rev-parse HEAD e checkout local conferidos',acordo:l.acordo,design:d,modo:l.modo};
}
export function reciboGit(repo,pointer){
 const c=repoState(repo),l=loaded(c,pointer);base(c,l);cleanliness(c,pointer);
 return {ok:true,nota:pointer,projeto:l.n.dados.projeto,base:c.head,branch:c.branch,fonte:'git rev-parse HEAD no checkout em uso'};
}
