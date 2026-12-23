import assert from 'node:assert/strict';
import { existsSync, readdirSync, readFileSync, statSync } from 'node:fs';
import { dirname, join, relative, resolve, sep } from 'node:path';
import { fileURLToPath } from 'node:url';
import test from 'node:test';

const root = fileURLToPath(new URL('../', import.meta.url));
const skills = join(root, 'skills');
const expected = ['task-build', 'task-design', 'task-plan', 'task-ship', 'task-verify'];

function* markdown(dir) {
  for (const entry of readdirSync(dir, { withFileTypes: true })) {
    const path = join(dir, entry.name);
    if (entry.isDirectory()) yield* markdown(path);
    if (entry.isFile() && entry.name.endsWith('.md')) yield path;
  }
}

test('o pacote tem exatamente as cinco skills, sem copias antigas na raiz', () => {
  assert.deepEqual(readdirSync(skills).sort(), expected);
  for (const skill of expected) {
    const text = readFileSync(join(skills, skill, 'SKILL.md'), 'utf8');
    assert.match(text, new RegExp('^---\\r?\\nname: ' + skill + '\\r?\\n'));
  }
  assert.deepEqual(readdirSync(root).filter(name => name.startsWith('task-')), []);
});

test('as cinco skills permitem seleção pelo modelo e limitam a leitura à própria pasta', () => {
  for (const name of expected) {
    const header = readFileSync(join(skills, name, 'SKILL.md'), 'utf8').split(/^---\r?$/m)[1];
    assert.doesNotMatch(header, /^disable-model-invocation:\s*true/m, name);
    const reads = header.match(/^allowed-tools:.*$/gm) ?? [];
    const hasSupport = ['task-plan', 'task-design', 'task-build'].includes(name);
    assert.deepEqual(reads, hasSupport ? ['allowed-tools: Read(~/.claude/skills/' + name + '/**)'] : [], name);
  }
});

test('cada Markdown de skill cabe em 20 KiB', () => {
  for (const file of markdown(skills)) {
    assert.ok(statSync(file).size <= 20 * 1024, relative(root, file));
  }
});

test('links Markdown locais das skills e dos guias apontam para o pacote', () => {
  const files = [...markdown(skills), join(root, 'README.md'), join(root, 'GUIA-DE-EXECUCAO.md')];
  for (const file of files) {
    for (const [, href] of readFileSync(file, 'utf8').matchAll(/\]\(<?([^\s)>]+)>?(?:\s+"[^"]*")?\)/g)) {
      const path = decodeURIComponent(href.split('#')[0]);
      if (!path || /^(?:[a-z][a-z\d+.-]*:|\/\/)/i.test(path)) continue;
      const target = resolve(dirname(file), path);
      const rel = relative(root, target);
      assert.ok(rel !== '..' && !rel.startsWith('..' + sep) && existsSync(target),
        relative(root, file) + ': ' + href);
    }
  }
});

test('o guia referencia o exemplo opcional e a sessão inicial não é reconfigurada', () => {
  const sample = 'modelos.exemplo.json';
  const config = JSON.parse(readFileSync(join(root, sample), 'utf8'));
  assert.ok(readFileSync(join(root, 'GUIA-DE-EXECUCAO.md'), 'utf8').includes('](' + sample + ')'));
  assert.deepEqual(Object.keys(config).sort(), ['build','contraponto','ship','verify','versao_padrao']);
  for (const role of [config.build, config.verify, config.ship]) {
    assert.ok(role.familia && role.esforco);
  }
});

test('o exemplo escolhe o contraponto pelo provedor da etapa', () => {
  const { contraponto } = JSON.parse(readFileSync(join(root, 'modelos.exemplo.json'), 'utf8'));
  assert.deepEqual(contraponto, {
    por_provedor_da_etapa: {
      OpenAI: { familia: 'Opus', esforco: 'alto' },
      Anthropic: { familia: 'Astra', esforco: 'alto' }
    }
  });
  assert.ok(readFileSync(join(root, 'GUIA-DE-EXECUCAO.md'), 'utf8').includes('por_provedor_da_etapa'));
});

test('o pacote portátil resolve suas referências sem exigir o executor do piloto', () => {
  assert.equal(existsSync(join(root, 'integrador')), false);
  for (const file of markdown(skills)) {
    assert.doesNotMatch(readFileSync(file, 'utf8'), /instalar\.mjs/, relative(root, file));
  }
  for (const file of [...markdown(skills), join(root, 'GUIA-DE-EXECUCAO.md')]) {
    const text = readFileSync(file, 'utf8');
    assert.doesNotMatch(text, /design-para|acordo-aprovado|\.diana\/notes\/|integrador\/diana\.mjs/i, relative(root, file));
  }
});
