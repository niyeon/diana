
import {createInterface} from 'node:readline/promises';
import {proposta,gravarAceite,gravarDesign,conferirBuild,reciboGit} from './integrador.mjs';
const cmds={proposta,design:gravarDesign,'conferir-build':conferirBuild,'recibo-git':reciboGit};
try{
 const [cmd,note,opt,repo,...extra]=process.argv.slice(2);
 if(!note||extra.length||((opt!==undefined)&&(opt!=='--repo'||!repo))||(!Object.hasOwn(cmds,cmd)&&cmd!=='aprovar'))throw Error('uso: node diana.mjs proposta|aprovar|design|conferir-build|recibo-git caminho/NOTA-01.md [--repo raiz]');
 let r;
 if(cmd==='aprovar'){
  if(!process.stdin.isTTY||!process.stdout.isTTY)throw Error('aceite_exige_terminal_interativo_do_operador');
  const p=proposta(repo??process.cwd(),note);
  console.log('Nota: '+p.nota+'\nProjeto: '+p.projeto+'\nBase: '+p.base+'\n\nObjetivo:\n'+p.objetivo+'\n\nAcordo:\n'+p.acordo);
  const i=createInterface({input:process.stdin,output:process.stdout});
  try{
   const typed=await i.question('\nSe você aprova este acordo, digite '+p.confirme+' : ');
   r=gravarAceite(repo??process.cwd(),note,p,typed.trim());
  }finally{i.close();}
 }else r=cmds[cmd](repo??process.cwd(),note);
 console.log(JSON.stringify(r,null,2));
}catch(e){
 const motivo=['EACCES','EPERM','ENOENT','EBUSY','EIO'].includes(e.code)?'leitura_ou_gravacao_falhou':e.code??e.message;
 console.error(JSON.stringify({ok:false,pronta:false,motivo,detalhe:e.info??undefined}));
 process.exitCode=1;
}
