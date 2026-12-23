import { lstatSync, mkdirSync, readdirSync, readFileSync, writeFileSync } from 'node:fs';
import { homedir } from 'node:os';
import { dirname, isAbsolute, join, resolve } from 'node:path';
import { createInterface } from 'node:readline';
import { fileURLToPath } from 'node:url';

const source = fileURLToPath(new URL('./skills', import.meta.url));
const names = ['task-build', 'task-design', 'task-plan', 'task-ship', 'task-verify'];
const flags = ['--claude', '--codex', '--both'];
const usage = 'node instalar.mjs [--claude | --codex | --both] [--verify]';

async function options(args) {
  if (!args.length) {
    console.log('Instalação global da Diana\n1. Claude Code\n2. Codex\n3. Ambos\nEscolha 1, 2 ou 3 (Enter cancela)');
    const input = createInterface({ input: process.stdin, terminal: false });
    for await (const line of input) {
      const index = ['1', '2', '3'].indexOf(line.trim());
      if (index >= 0) return { target: flags[index], verify: false };
      break;
    }
    throw new Error('Instalação cancelada.');
  }
  const verify = args.includes('--verify');
  const targets = args.filter(a => a !== '--verify');
  if (targets.length > 1 || (targets.length && !flags.includes(targets[0])) ||
      new Set(args).size !== args.length) throw new Error(usage);
  return { target: targets[0], verify };
}

// Nunca siga um vínculo nem trate uma pasta alheia como parte da Diana.
function inspect(path) {
  const s = lstatSync(path, { throwIfNoEntry: false });
  if (s?.isSymbolicLink() || (s?.isFile() && s.nlink > 1)) throw new Error('Link recusado em ' + path);
  return s;
}

function directory(path) {
  const s = inspect(path);
  if (s && !s.isDirectory()) throw new Error('Esperava uma pasta em ' + path);
  return Boolean(s);
}

function tree(root, rel = '', entries = new Map()) {
  for (const name of readdirSync(join(root, rel)).sort()) {
    const key = join(rel, name);
    const path = join(root, key);
    const s = inspect(path);
    if (s?.isDirectory()) {
      entries.set(key, null);
      tree(root, key, entries);
    } else if (s?.isFile()) entries.set(key, readFileSync(path));
    else throw new Error('Entrada inválida em ' + path);
  }
  return entries;
}

function compare(path, expected, errors) {
  const actual = tree(path);
  for (const [key, bytes] of expected) {
    const found = actual.get(key);
    if (found === undefined) errors.push('ausente — ' + join(path, key));
    else if (bytes === null ? found !== null : !found?.equals(bytes)) {
      errors.push('divergente — ' + join(path, key));
    }
  }
  for (const key of actual.keys()) {
    if (!expected.has(key)) errors.push('excedente — ' + join(path, key));
  }
}

async function main(args) {
  if (Number(process.versions.node.split('.')[0]) < 24) {
    throw new Error('A Diana requer Node.js 24 ou superior. Versão encontrada: ' + process.version);
  }
  if (args.length === 1 && args[0] === '--help') return console.log(usage);
  const { target, verify } = await options(args);
  const home = homedir();
  if (!isAbsolute(home) || dirname(resolve(home)) === resolve(home) || !directory(home)) throw new Error('Pasta pessoal inválida.');
  const destinations = [];
  for (const [flag, base] of [['--claude', '.claude'], ['--codex', '.agents']]) {
    if (target && target !== '--both' && target !== flag) continue;
    const parent = resolve(home, base);
    const dest = join(parent, 'skills');
    const exists = directory(parent) && directory(dest);
    if (target || (exists && readdirSync(dest).some(n => names.includes(n.toLowerCase())))) destinations.push(dest);
  }
  if (!destinations.length) throw new Error('Nenhuma instalação global da Diana encontrada.');

  if (!directory(source)) throw new Error('Pasta de origem ausente.');
  const guide = join(dirname(source), 'GUIA-DE-EXECUCAO.md');
  const info = inspect(guide);
  if (!info?.isFile() || !info.size) throw new Error('Guia ausente ou inválido — ' + guide);
  const skills = new Map();
  if (readdirSync(source).sort().join('/') !== names.join('/')) throw new Error('Conjunto de skills inválido.');
  let count = 0;
  for (const name of names) {
    const path = join(source, name);
    if (!directory(path)) throw new Error('Origem ausente — ' + path);
    const files = tree(path);
    if (!files.get('SKILL.md')?.toString().split(/\r?\n/).includes('name: ' + name)) throw new Error('SKILL.md inválido em ' + path);
    for (const [key, bytes] of files) {
      if (!bytes || !key.endsWith('.md')) continue;
      for (const [, link] of bytes.toString().matchAll(/\]\(([^)#]+\.md)(?:#[^)]*)?\)/g)) {
        if (link.includes('://')) continue;
        const ref = join(dirname(key), link);
        if (!files.get(ref)?.length) throw new Error('Referência ausente ou vazia — ' + join(path, ref));
      }
    }
    skills.set(name, files);
    count += [...files.values()].filter(Boolean).length;
  }

  function check(allowNew) {
    const errors = [];
    const pending = [];
    for (const dest of destinations) {
      if (directory(dest)) {
        for (const entry of readdirSync(dest)) {
          if (names.includes(entry.toLowerCase()) && !names.includes(entry)) {
            errors.push('grafia divergente — ' + join(dest, entry));
          }
        }
      }
      for (const [name, files] of skills) {
        const path = join(dest, name);
        if (directory(path)) compare(path, files, errors);
        else if (allowNew) pending.push({ dest, path, files });
        else errors.push('ausente — ' + path);
      }
    }
    if (errors.length) throw new Error(errors.join('\n'));
    return pending;
  }

  const pending = check(!verify);
  if (pending.length) {
    try {
      for (const { dest, path, files } of pending) {
        for (const dir of [dirname(dest), dest]) {
          if (!directory(dir)) mkdirSync(dir);
        }
        mkdirSync(path);
        console.log('Criada — ' + path);
        for (const [key, bytes] of files) {
          const file = join(path, key);
          if (bytes === null) mkdirSync(file);
          else writeFileSync(file, bytes, { flag: 'wx' });
        }
      }
      check(false);
    } catch (err) {
      throw new Error('Instalação incompleta. Confira as pastas criadas com node instalar.mjs --verify ' + target + '.\n' + err.message);
    }
  }
  for (const dest of destinations) console.log(dest + ' — ' + count + '/' + count + ' arquivos idênticos');
  console.log('Guia da revisão — ' + guide);
}

main(process.argv.slice(2)).catch(err => {
  console.error(err.message);
  process.exitCode = 1;
});
