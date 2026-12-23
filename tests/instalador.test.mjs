import test from 'node:test';
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { cpSync, renameSync, existsSync, linkSync, mkdirSync, mkdtempSync, readFileSync, readdirSync,
  rmSync, statSync, symlinkSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = fileURLToPath(new URL('../', import.meta.url));
const source = join(root, 'skills');
const names = readdirSync(source);
const paths = readdirSync(source, { recursive: true }).sort();

function lab(t) {
  const home = mkdtempSync(join(tmpdir(), 'Diana teste á '));
  t.after(() => rmSync(home, { recursive: true, force: true }));
  function run(args, code = 0, input = '', preload = [], pkg = root) {
    const result = spawnSync(process.execPath, [...preload, join(pkg, 'instalar.mjs'), ...args.split(' ').filter(Boolean)], {
      cwd: home, env: { ...process.env, HOME: home, USERPROFILE: home }, encoding: 'utf8', input, timeout: 10000,
    });
    assert.equal(result.status, code, result.error?.message || result.stderr + result.stdout);
    return result.stdout + result.stderr;
  }
  return { home, run, claude: join(home, '.claude', 'skills'), codex: join(home, '.agents', 'skills') };
}

function check(dest) {
  assert.deepEqual(readdirSync(dest, { recursive: true }).sort(), paths);
  for (const path of paths) {
    const src = join(source, path);
    if (statSync(src).isDirectory()) continue;
    const target = join(dest, path);
    assert.equal(statSync(target).nlink, 1);
    assert.deepEqual(readFileSync(target), readFileSync(src));
  }
}

for (const [flag, choice] of [['--claude', '1'], ['--codex', '2'], ['--both', '3']]) {
  for (const menu of [false, true]) test((menu ? 'menu ' : 'CLI ') + flag, t => {
    const { run, claude, codex } = lab(t);
    run(menu ? '' : flag, 0, choice + '\n');
    if (choice !== '2') check(claude); else assert.ok(!existsSync(claude));
    if (choice !== '1') check(codex); else assert.ok(!existsSync(codex));
    run('--verify');
    run(flag + ' --verify');
  });
}

test('cancelamento, EOF, argumentos desconhecidos e verificação sem instalação não escrevem', t => {
  const { run, home } = lab(t);
  run('', 1);
  run('', 1, '9\n');
  run('--project', 1);
  run('--claude --both', 1);
  run('--verify', 1);
  run('--help');
  assert.deepEqual(readdirSync(home), []);
});

test('repetir preserva arquivos existentes, inclusive terceiros', t => {
  const { run, claude } = lab(t);
  mkdirSync(join(claude, 'outra'), { recursive: true });
  const other = join(claude, 'outra', 'SKILL.md');
  writeFileSync(other, 'externa');
  run('--both');
  const file = join(claude, names[0], 'SKILL.md');
  const before = statSync(file);
  run('--both');
  assert.equal(statSync(file).mtimeMs, before.mtimeMs);
  assert.equal(readFileSync(other, 'utf8'), 'externa');
});

test('conflito no segundo destino impede mudanças no primeiro', t => {
  const { run, claude, codex } = lab(t);
  run('--codex');
  const file = join(codex, names[0], 'SKILL.md');
  const data = readFileSync(file);
  data[0] ^= 1;
  writeFileSync(file, data);
  assert.match(run('--both', 1), /divergente/i);
  assert.ok(!existsSync(claude));
  assert.deepEqual(readFileSync(file), data);
});

test('diagnósticos distintos e cópias independentes', t => {
  const { run, claude, codex } = lab(t);
  run('--both');
  const file = join(claude, names[0], 'SKILL.md');
  writeFileSync(file, '');
  rmSync(join(claude, names[1], 'NOTICE.md'));
  writeFileSync(join(claude, names[2], 'extra'), '');
  const report = run('--verify', 1);
  for (const msg of ['divergente', 'ausente', 'excedente']) assert.ok(report.includes(msg), report);
  assert.equal(statSync(file).size, 0);
  check(codex);
});

test('instalação parcial não passa na conferência', t => {
  const { run, claude } = lab(t);
  run('--claude');
  rmSync(join(claude, names[0]), { recursive: true });
  assert.match(run('--verify', 1), /ausente/);
  run('--claude');
  check(claude);
});

test('arquivo compartilhado por hard link não é substituído', t => {
  const { home, run, codex } = lab(t);
  run('--codex');
  const path = join(codex, names[0], 'SKILL.md');
  try {
    linkSync(path, join(home, 'original'));
  } catch (e) {
    if (!process.env.CI && e.code === 'EPERM') return t.skip('sem permissão para criar hard link');
    throw e;
  }
  assert.match(run('--codex', 1), /link/i);
  assert.equal(statSync(path).nlink, 2);
});

test('não atravessa link ou junction no destino', t => {
  const { home, run, claude } = lab(t);
  const target = join(home, 'original');
  mkdirSync(target);
  mkdirSync(claude, { recursive: true });
  try {
    symlinkSync(target, join(home, '.agents'), process.platform === 'win32' ? 'junction' : 'dir');
  } catch (e) {
    if (!process.env.CI && e.code === 'EPERM') return t.skip('sem permissão para criar link');
    throw e;
  }
  assert.match(run('--both', 1), /link/i);
  assert.deepEqual(readdirSync(target), []);
  assert.deepEqual(readdirSync(claude), []);
});

test('um processo encerrado no meio da cópia não passa na conferência', t => {
  const { run, home } = lab(t);
  writeFileSync(join(home, 'interromper.cjs'), `
    const fs = require('node:fs');
    const write = fs.writeFileSync;
    let count = 0;
    fs.writeFileSync = (...args) => {
      if (++count === 2) process.exit(42);
      return write(...args);
    };
    require('node:module').syncBuiltinESMExports();
  `);
  run('--both', 42, '', ['--require', './interromper.cjs']);
  assert.match(run('--verify --both', 1), /ausente/);
  assert.match(run('--both', 1), /ausente/);
});

test('uma cópia corrompida durante a gravação impede o sucesso', t => {
  const { run, home } = lab(t);
  writeFileSync(join(home, 'corromper.cjs'), `
    const fs = require('node:fs');
    const write = fs.writeFileSync;
    fs.writeFileSync = (path, data, options) =>
      write(path, path.endsWith('SKILL.md') ? 'corrompido' : data, options);
    require('node:module').syncBuiltinESMExports();
  `);
  assert.match(run('--codex', 1, '', ['--require', './corromper.cjs']), /divergente/);
});

test('dois links físicos informados pelo sistema bloqueiam o destino', t => {
  const { run, home, claude } = lab(t);
  run('--codex');
  writeFileSync(join(home, 'dois-links.cjs'), `
    const fs = require('node:fs');
    const stat = fs.lstatSync;
    fs.lstatSync = (path, options) => {
      const s = stat(path, options);
      if (s && path.includes('.agents') && path.endsWith('SKILL.md')) s.nlink = 2;
      return s;
    };
    require('node:module').syncBuiltinESMExports();
  `);
  assert.match(run('--both', 1, '', ['--require', './dois-links.cjs']), /Link recusado/);
  assert.ok(!existsSync(claude));
});

test('conferência explícita exige todos os destinos pedidos', t => {
  const { run, codex } = lab(t);
  run('--claude');
  assert.match(run('--both --verify', 1), /ausente/);
  assert.ok(!existsSync(codex));
});

test('exige grafia exata das pastas das skills', t => {
  const { run, codex, claude } = lab(t);
  run('--codex');
  renameSync(join(codex, 'task-plan'), join(codex, 'temp'));
  renameSync(join(codex, 'temp'), join(codex, 'TASK-PLAN'));
  assert.match(run('--verify --codex', 1), /TASK-PLAN/);
  assert.match(run('--both', 1), /TASK-PLAN/);
  assert.ok(!existsSync(claude));
});

test('falha antes da primeira pasta do Codex orienta a conferir ambos', t => {
  const { run, home } = lab(t);
  writeFileSync(join(home, 'falhar.cjs'), `
    const fs = require('node:fs');
    const make = fs.mkdirSync;
    fs.mkdirSync = (path, ...args) => {
      if (path.endsWith('.agents')) throw Error('destino indisponível');
      return make(path, ...args);
    };
    require('node:module').syncBuiltinESMExports();
  `);
  assert.match(run('--both', 1, '', ['--require', './falhar.cjs']), /--verify --both/);
  run('--verify --both', 1);
});

test('recusa Node.js anterior ao 24 antes de criar pastas', t => {
  const { run, home, codex, claude } = lab(t);
  writeFileSync(join(home, 'node-antigo.cjs'),
    "Object.defineProperty(process.versions, 'node', { value: '23.11.1' });");
  assert.match(run('--both', 1, '', ['--require', './node-antigo.cjs']), /Node\.js 24/);
  assert.ok(!existsSync(claude) && !existsSync(codex));
});

test('recusa pacote sem guia ou referência antes de escrever', t => {
  const { run, home, claude, codex } = lab(t);
  for (const file of ['instalar.mjs', 'skills']) cpSync(join(root, file), join(home, file), { recursive: true });
  const check = () => run('--both', 1, '', [], home);
  assert.match(check(), /GUIA-DE-EXECUCAO/);
  const guide = 'GUIA-DE-EXECUCAO.md';
  cpSync(join(root, guide), join(home, guide));
  rmSync(join(home, 'skills/task-design/referencias/design-duas-vezes.md'));
  assert.match(check(), /design-duas-vezes/);
  assert.ok(!existsSync(claude) && !existsSync(codex));
});
