import {readFileSync,realpathSync,statSync} from 'node:fs';
import {join,dirname} from 'node:path';
import {createHash} from 'node:crypto';
export const hash = s=>createHash('sha256').update(s,'utf8').digest('hex');
export const digestRe=/^[0-9a-f]{64}$/;
export const idRe=/^[A-Z][A-Z0-9]*-[0-9]+$/;
const campos=new Set(['diana','pendencia-produto','id','projeto','base','tipo','tamanho','status','estagio','depende-de','pai','acordo-aprovado','design-para']);
const enumOK=(v,l)=>l.split(' ').includes(v);
export function lerNota(text){
 if(Buffer.byteLength(text)>20000)throw Error('nota_acima_do_limite');
 const norm=text.replace(/\r\n/g,'\n');
 const m=/^---\n([\s\S]+?)\n---\n/.exec(norm);
 if(!m)throw Error('frontmatter_v2_ausente');
 const dados=Object.create(null);
 for(const l of m[1].split('\n')){
  const p=/^([a-z][a-z-]*):(?: (.*))?$/.exec(l);
  if(!p||!campos.has(p[1])||Object.hasOwn(dados,p[1]))throw Error('campo_invalido_ou_duplicado');
  dados[p[1]]=p[2]??'';
 }
 if(dados.diana!=='2'||!enumOK(dados['pendencia-produto'],'sim nao')||!idRe.test(dados.id??'')||!/^[a-z][a-z0-9-]*$/.test(dados.projeto??'')||!/^[0-9a-f]{7,40}$/.test(dados.base??'')||
    !enumOK(dados.tipo,'fix feature refatoracao')||!enumOK(dados.tamanho,'task epico')||
    !enumOK(dados.status,'rascunho ativa aguardando bloqueada pausada em-revisao concluida')||
    !enumOK(dados.estagio,'plan design build verify ship close')) throw Error('identidade_ou_estado_invalido');
 for(const k of ['acordo-aprovado','design-para'])if(dados[k]&&!digestRe.test(dados[k]))throw Error('digest_invalido');
 const deps=dados['depende-de']?dados['depende-de'].split(',').map(x=>x.trim()):[];
 if(deps.some(x=>!idRe.test(x)||x===dados.id)||new Set(deps).size!==deps.length)throw Error('dependencias_invalidas');
 if(dados.pai&&(!idRe.test(dados.pai)||dados.pai===dados.id||dados.tamanho!=='task'))throw Error('pai_invalido');
 const secoes=Object.create(null);
 let sec=null,fence=null;
 for(const l of norm.slice(m[0].length).split('\n')){
  const f=/^ {0,3}([~\x60]{3,})(.*)$/.exec(l);
  if(f&&/^([~]+|[\x60]+)$/.test(f[1])){
   if(!fence){fence=f[1];if(sec)secoes[sec].push(l);continue;}
   if(f[1][0]===fence[0]&&f[1].length>=fence.length&&!f[2].trim()){fence=null;if(sec)secoes[sec].push(l);continue;}
  }
  const h=!fence&&/^## ([^\n]+?)\s*$/.exec(l);
  if(h){sec=h[1];if(Object.hasOwn(secoes,sec))throw Error('secao_duplicada');secoes[sec]=[];}
  else if(sec)secoes[sec].push(l);
 }
 if(fence)throw Error('bloco_nao_fechado');
 for(const k of ['Objetivo','Acordo'])if(!secoes[k]?.join('\n').trim())throw Error('secao_ausente:'+k);
 const blocos=Object.fromEntries(Object.entries(secoes).map(([k,a])=>[k,a.join('\n').trim()]));
 return {dados,deps,blocos};
}
// Captures agreement not mutable logs. Metadata here identifies the intended project and scope relationship.
export function identidadeAcordo(n,pai=''){
 const d=n.dados;
 return hash(JSON.stringify([d.id,d.projeto,d.tipo,d.pai??'',pai,n.blocos.Objetivo,n.blocos.Acordo]));
}
export function identidadeDesign(n,acordo){return hash(JSON.stringify([acordo,n.dados.base,n.deps,n.blocos.Design??'',n.blocos.Evidencias??'']));}
export function arquivoDaNota(raiz,pointer){
 if(typeof pointer!=='string'||!/^[A-Z][A-Z0-9]*-[0-9]+\.md$/.test(pointer))throw Error('ponteiro_invalido');
 const pasta=realpathSync(raiz), arquivo=realpathSync(join(pasta,pointer));
 if(dirname(arquivo)!==pasta||!statSync(arquivo).isFile()||statSync(arquivo).size>20000)throw Error('nota_fora_da_raiz_ou_grande');
 const bruto=readFileSync(arquivo,'utf8');
 const nota=lerNota(bruto);
 if(nota.dados.id+'.md'!==pointer)throw Error('id_diferente_do_ponteiro');
 return {nota,bruto};
}
