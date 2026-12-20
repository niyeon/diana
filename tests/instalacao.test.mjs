import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { copyFileSync, existsSync, mkdirSync, mkdtempSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import test from 'node:test';
import { fileURLToPath } from 'node:url';
import { conferirBuild, gravarAceite, gravarDesign, proposta } from '../integrador/integrador.mjs';

const pacote = fileURLToPath(new URL('../', import.meta.url));
const installer = join(pacote, 'instalar.mjs');
const modelo = join(pacote, 'integrador', 'MODELO-PIL-01.md');
const ptr = '.diana/notes/PIL-01.md';
const nomes = ['task-plan', 'task-design', 'task-build', 'task-verify', 'task-ship'];

function cmd(raiz, bin, ...args) {
  return spawnSync(bin, args, { cwd: raiz, encoding: 'utf8', windowsHide: true, timeout: 20_000 });
}
function ok(r) {
  assert.equal(r.status, 0, r.stderr || r.error?.message);
  return r.stdout.trim();
}
function git(raiz, ...args) { return ok(cmd(raiz, 'git', '--no-optional-locks', ...args)); }
function init() {
  const raiz = mkdtempSync(join(process.cwd(), 'instalacao-'));
  git(raiz, 'init', '-b', 'main');
  git(raiz, 'config', 'user.name', 'Diana teste local');
  git(raiz, 'config', 'user.email', 'piloto@example.invalid');
  git(raiz, 'config', 'commit.gpgsign', 'false');
  git(raiz, 'config', 'core.autocrlf', 'false');
  git(raiz, 'config', 'core.hooksPath', join(raiz, '.git', 'hooks-inexistentes'));
  writeFileSync(join(raiz, 'app.mjs'), "const args=process.argv.slice(2); console.log(args.length ? args.length + ' itens' : '0 entradas');\n");
  git(raiz, 'add', 'app.mjs');
  git(raiz, 'commit', '-m', 'fixture');
  return raiz;
}

test('instalacao limpa preserva HEAD e exclude anterior; modelo chega ao Build com fixture sintetica', () => {
  const raiz = init();
  const base = git(raiz, 'rev-parse', 'HEAD');
  const exclude = join(raiz, '.git', 'info', 'exclude');
  const original = '# exclude anterior\n/meu-arquivo-local\n';
  writeFileSync(exclude, original);
  assert.deepEqual(JSON.parse(ok(cmd(raiz, process.execPath, installer, raiz))).skills, nomes);
  assert.equal(git(raiz, 'rev-parse', 'HEAD'), base);
  assert.equal(git(raiz, 'status', '--porcelain'), '');
  assert.ok(readFileSync(exclude, 'utf8').startsWith(original));
  for (const nome of nomes) {
    const relativo = join(nome, 'SKILL.md');
    assert.deepEqual(readFileSync(join(raiz, '.agents', 'skills', relativo)), readFileSync(join(pacote, 'skills', relativo)));
    git(raiz, 'check-ignore', '.agents/skills/' + nome + '/SKILL.md');
  }
  const nota = join(raiz, ptr);
  copyFileSync(modelo, nota);
  writeFileSync(nota, readFileSync(nota, 'utf8')
    .replace('SUBSTITUIR_PELO_HEAD_COMPLETO', base)
    .replace('Descreva o problema e o resultado observável desejado.', 'A CLI deve exibir 0 itens quando vazia.')
    .replace('Descreva o comportamento a corrigir.', 'Sem argumentos, exibe 0 itens.')
    .replace('Descreva o comportamento que deve permanecer.', 'Com dois argumentos, exibe 2 itens.')
    .replace(/Prova:[^\r\n]*/, 'Prova: P1 roda node app.mjs e espera 0 itens; P2 roda node app.mjs Duna Chegada e espera 2 itens.'));
  assert.equal(git(raiz, 'status', '--porcelain'), '');
  git(raiz, 'check-ignore', ptr);
  const p = proposta(raiz, ptr);
  assert.equal(p.base, base);
  assert.throws(() => conferirBuild(raiz, ptr), { code: 'recibo_ausente' });
  // Somente a fixture local criada pelo teste, nunca uma nota de operador real.
  const aceite = gravarAceite(raiz, ptr, p, p.confirme);
  assert.equal(aceite.status, 'aceite_registrado');
  assert.equal(aceite.pronta, false);
  const design = gravarDesign(raiz, ptr);
  assert.equal(design.status, 'design_registrado');
  assert.equal(design.pronta, true);
  assert.equal(conferirBuild(raiz, ptr).pronta, true);
  assert.equal(ok(cmd(raiz, process.execPath, 'app.mjs')), '0 entradas');
  assert.equal(ok(cmd(raiz, process.execPath, 'app.mjs', 'Duna', 'Chegada')), '2 itens');
  const app = join(raiz, 'app.mjs');
  writeFileSync(app, readFileSync(app, 'utf8').replace('0 entradas', '0 itens'));
  assert.equal(ok(cmd(raiz, process.execPath, 'app.mjs')), '0 itens');
  assert.equal(ok(cmd(raiz, process.execPath, 'app.mjs', 'Duna', 'Chegada')), '2 itens');
  assert.deepEqual(git(raiz, 'diff', '--name-only').split('\n'), ['app.mjs']);
});

test('recusa skill anterior e nao cria outras nem modifica exclude', () => {
  const raiz = init();
  const antiga = join(raiz, '.agents', 'skills', 'task-plan', 'SKILL.md');
  mkdirSync(dirname(antiga), { recursive: true });
  writeFileSync(antiga, '# v1 existente');
  const ignore = join(raiz, '.git', 'info', 'exclude');
  const antes = readFileSync(ignore);
  const r = cmd(raiz, process.execPath, installer, raiz);
  assert.equal(r.status, 1);
  assert.match(r.stderr, /Ja existe .agents\/skills\/task-plan/);
  assert.equal(readFileSync(antiga, 'utf8'), '# v1 existente');
  assert.deepEqual(readFileSync(ignore), antes);
  assert.equal(existsSync(join(raiz, '.agents', 'skills', 'task-design')), false);
});

test('recusa nota anterior sem alteracao nem install parcial', () => {
  const raiz = init();
  const nota = join(raiz, ptr);
  mkdirSync(dirname(nota), { recursive: true });
  writeFileSync(nota, 'nota de trabalho anterior');
  const r = cmd(raiz, process.execPath, installer, raiz);
  assert.equal(r.status, 1);
  assert.match(r.stderr, /Ja existe .diana\/notes/);
  assert.equal(readFileSync(nota, 'utf8'), 'nota de trabalho anterior');
  assert.equal(existsSync(join(raiz, '.agents')), false);
});

test('checkout sujo nao muda e raiz de subdiretorio nao instala', () => {
  const raiz = init();
  const x = join(raiz, 'outro');
  mkdirSync(x);
  writeFileSync(join(x, 'arquivo.txt'), 'nao mexa');
  const r = cmd(raiz, process.execPath, installer, raiz);
  assert.equal(r.status, 1);
  assert.match(r.stderr, /Checkout com alteracoes/);
  const outro = cmd(raiz, process.execPath, installer, x);
  assert.equal(outro.status, 1);
  assert.match(outro.stderr, /Indique a raiz exata/);
  assert.equal(readFileSync(join(x, 'arquivo.txt'), 'utf8'), 'nao mexa');
  assert.equal(existsSync(join(raiz, '.agents')), false);
});

test('worktree vinculada nao muda exclusoes compartilhadas', () => {
  const raiz = init();
  const destino = mkdtempSync(join(process.cwd(), 'worktree-'));
  const ignore = join(raiz, '.git', 'info', 'exclude');
  const antes = readFileSync(ignore);
  git(raiz, 'worktree', 'add', '--detach', destino, 'HEAD');
  const r = cmd(raiz, process.execPath, installer, destino);
  assert.equal(r.status, 1);
  assert.match(r.stderr, /Use um clone normal/);
  assert.deepEqual(readFileSync(ignore), antes);
  assert.equal(existsSync(join(destino, '.agents')), false);
});

test('negacao no gitignore nao deixa instalacao parcial', () => {
  const raiz = init();
  writeFileSync(join(raiz, '.gitignore'), '!/.agents/skills/task-verify/\n');
  git(raiz, 'add', '.gitignore');
  git(raiz, 'commit', '-m', 'regra existente de projeto');
  const ignore = join(raiz, '.git', 'info', 'exclude');
  const antes = readFileSync(ignore);
  const r = cmd(raiz, process.execPath, installer, raiz);
  assert.equal(r.status, 1);
  assert.deepEqual(readFileSync(ignore), antes);
  assert.equal(existsSync(join(raiz, '.agents')), false);
  assert.equal(existsSync(join(raiz, '.diana')), false);
});
