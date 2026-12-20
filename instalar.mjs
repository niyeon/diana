import * as fs from 'node:fs';
import { execFileSync } from 'node:child_process';
import { dirname, isAbsolute, join, relative, resolve, sep } from 'node:path';
import { fileURLToPath } from 'node:url';

const nomes = ['task-plan', 'task-design', 'task-build', 'task-verify', 'task-ship'];
const fonte = fileURLToPath(new URL('./skills/', import.meta.url));
const ambiente = Object.fromEntries(Object.entries(process.env).filter(([k]) => !/^GIT_/i.test(k)));
const falhar = (motivo) => { throw new Error(motivo); };
const stat = (pasta) => fs.lstatSync(pasta, { throwIfNoEntry: false });
const mesmaPasta = (a, b) => process.platform === 'win32' ? a.toLowerCase() === b.toLowerCase() : a === b;

function git(raiz, ...args) {
  return execFileSync('git', ['--no-optional-locks', '-C', raiz, '-c', 'core.fsmonitor=false', ...args], {
    encoding: 'utf8', env: { ...ambiente, GIT_TERMINAL_PROMPT: '0' },
    stdio: ['ignore', 'pipe', 'pipe'], windowsHide: true, timeout: 10_000,
  }).trim();
}
function dentro(raiz, destino) {
  const rel = relative(raiz, destino);
  return rel !== '' && !isAbsolute(rel) && rel.split(sep)[0] !== '..';
}
function conferirDiretorio(raiz, pasta) {
  const atual = stat(pasta);
  if (atual && (!atual.isDirectory() || atual.isSymbolicLink() || !dentro(raiz, fs.realpathSync(pasta)))) {
    falhar('Diretorio invalido ou fora do checkout: ' + pasta);
  }
  return atual;
}
function lerArquivoRegular(arquivo) {
  const dados = stat(arquivo);
  if (dados && (!dados.isFile() || dados.isSymbolicLink() || dados.nlink !== 1)) {
    falhar('Arquivo invalido: ' + arquivo);
  }
  return dados ? fs.readFileSync(arquivo) : undefined;
}
function listarArquivos(pasta, relativo = '') {
  const resultados = [];
  for (const item of fs.readdirSync(join(pasta, relativo), { withFileTypes: true })) {
    const nome = join(relativo, item.name);
    if (item.isDirectory()) resultados.push(...listarArquivos(pasta, nome));
    else if (item.isFile()) resultados.push(nome);
    else falhar('Item inesperado no pacote: ' + nome);
  }
  return resultados;
}

function instalar(caminho) {
  if (Number(process.versions.node.split('.')[0]) < 22) falhar('Use Node.js 22 ou superior.');
  const raiz = fs.realpathSync(resolve(caminho));
  if (!mesmaPasta(raiz, fs.realpathSync(git(raiz, 'rev-parse', '--show-toplevel')))) {
    falhar('Indique a raiz exata do checkout descartavel.');
  }
  const gitDir = join(raiz, '.git');
  // Excludes de worktrees vinculadas podem ser compartilhados: esta instalacao e local.
  const metadados = stat(gitDir);
  if (!metadados?.isDirectory() || metadados.isSymbolicLink() || !dentro(raiz, fs.realpathSync(gitDir)) ||
      !mesmaPasta(fs.realpathSync(gitDir), fs.realpathSync(git(raiz, 'rev-parse', '--absolute-git-dir')))) {
    falhar('Use um clone normal; o instalador nao altera metadados compartilhados de worktree.');
  }
  git(raiz, 'rev-parse', '--verify', 'HEAD^{commit}');
  const agentes = join(raiz, '.agents');
  const skills = join(agentes, 'skills');
  const diana = join(raiz, '.diana');
  const notas = join(diana, 'notes');
  const info = join(gitDir, 'info');
  const exclude = join(info, 'exclude');
  for (const pasta of [agentes, skills, diana, info]) conferirDiretorio(raiz, pasta);
  if (stat(notas)) falhar('Ja existe .diana/notes; preserve suas notas e use outra copia.');
  const planos = nomes.map((nome) => {
    const destino = join(skills, nome);
    if (stat(destino)) falhar('Ja existe .agents/skills/' + nome + '; nada foi substituido.');
    const origem = join(fonte, nome);
    const arquivos = listarArquivos(origem);
    if (!arquivos.includes('SKILL.md')) falhar('Skill incompleta no pacote: ' + nome);
    return { origem, destino, arquivos };
  });
  if (git(raiz, 'status', '--porcelain=v1', '--untracked-files=all')) {
    falhar('Checkout com alteracoes. Use outra copia limpa, sem reset ou stash.');
  }

  const dirsCriados = [];
  const arquivosCriados = [];
  const pastaNova = (pasta) => {
    if (conferirDiretorio(raiz, pasta)) return;
    fs.mkdirSync(pasta);
    dirsCriados.push(pasta);
  };
  const lock = join(info, 'diana-v2-install.lock');
  let lockFd;
  let antes;
  let depois;
  let gravado = false;
  try {
    pastaNova(info);
    lockFd = fs.openSync(lock, 'wx');
    antes = lerArquivoRegular(exclude);
    const regras = ['# Diana v2: somente para este checkout', '/.diana/notes/', ...nomes.map(n => '/.agents/skills/' + n + '/')];
    depois = Buffer.concat([antes ?? Buffer.alloc(0), Buffer.from('\n' + regras.join('\n') + '\n')]);
    fs.writeFileSync(exclude, depois, { flag: antes ? 'r+' : 'wx' });
    gravado = true;
    pastaNova(agentes);
    pastaNova(skills);
    pastaNova(diana);
    pastaNova(notas);
    for (const { origem, destino, arquivos } of planos) {
      fs.mkdirSync(destino);
      dirsCriados.push(destino);
      for (const item of arquivos) {
        const alvo = join(destino, item);
        const cadeia = [];
        for (let pai = dirname(alvo); pai !== destino; pai = dirname(pai)) cadeia.unshift(pai);
        cadeia.forEach(pastaNova);
        fs.copyFileSync(join(origem, item), alvo, fs.constants.COPYFILE_EXCL);
        arquivosCriados.push(alvo);
      }
    }
    for (const caminho of ['.diana/notes/PIL-01.md', ...nomes.map(n => '.agents/skills/' + n + '/SKILL.md')]) {
      git(raiz, 'check-ignore', '--', caminho);
    }
    if (git(raiz, 'status', '--porcelain=v1', '--untracked-files=all')) {
      falhar('A instalacao nao ficou fora do diff. Confira as regras locais de ignore.');
    }
  } catch (erro) {
    const falhas = [];
    for (const alvo of arquivosCriados.reverse()) {
      try { fs.unlinkSync(alvo); } catch { falhas.push(alvo); }
    }
    if (gravado) {
      try {
        if (!lerArquivoRegular(exclude)?.equals(depois)) falhar('O exclude foi alterado durante a instalacao.');
        if (antes) fs.writeFileSync(exclude, antes);
        else fs.unlinkSync(exclude);
      } catch { falhas.push(exclude); }
    }
    if (lockFd !== undefined) {
      fs.closeSync(lockFd);
      fs.unlinkSync(lock);
      lockFd = undefined;
    }
    for (const alvo of dirsCriados.reverse()) {
      try { fs.rmdirSync(alvo); } catch { falhas.push(alvo); }
    }
    if (falhas.length) falhar(erro.message + '\nConfira sobras sem apagar trabalho existente: ' + falhas.join(', '));
    throw erro;
  } finally {
    if (lockFd !== undefined) {
      fs.closeSync(lockFd);
      fs.unlinkSync(lock);
    }
  }
  console.log(JSON.stringify({ ok: true, checkout: raiz, skills: nomes, notaExemplo: '.diana/notes/PIL-01.md' }, null, 2));
}

try {
  if (process.argv.length !== 3) falhar('Uso: node instalar.mjs <raiz-do-checkout>');
  instalar(process.argv[2]);
} catch (erro) {
  console.error(erro.message);
  process.exitCode = 1;
}
