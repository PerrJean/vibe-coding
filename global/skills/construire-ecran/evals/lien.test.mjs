// Les outils appelés par un lien : la skill est reliée à ~/.claude/skills par une jonction (Windows) ou un lien
// symbolique. Node donne alors à import.meta.url le chemin réel et à argv[1] celui du lien : l'outil doit parler.
// Constat du projet A, 2026-12-08 : budget.mjs muet, code 0. Lancer : node --test evals/
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { mkdtempSync, rmdirSync, symlinkSync, unlinkSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';

const SKILL = fileURLToPath(new URL('..', import.meta.url));

function parLeLien(outil, args) {
  const dossier = mkdtempSync(join(tmpdir(), 'lien-skill-'));
  const lien = join(dossier, 'skill');
  try {
    symlinkSync(SKILL, lien, 'junction');
    return spawnSync(process.execPath, [join(lien, 'outils', outil), ...args], { cwd: dossier, encoding: 'utf8' });
  } finally {
    // Le lien seul, jamais ce qu'il désigne : la skill elle-même.
    try { unlinkSync(lien); } catch { /* lien absent */ }
    rmdirSync(dossier);
  }
}

test('plancher.mjs par un lien : il affiche les tailles', () => {
  const r = parLeLien('plancher.mjs', []);
  assert.equal(r.status, 0, r.stderr);
  assert.match(r.stdout, /tailles détaillées/);
});

test('budget.mjs par un lien : il parle, et sans ecrans.json rend le code 2', () => {
  const r = parLeLien('budget.mjs', ['--plancher']);
  assert.match(r.stdout + r.stderr, /ecrans\.json/);
  assert.equal(r.status, 2);
});
