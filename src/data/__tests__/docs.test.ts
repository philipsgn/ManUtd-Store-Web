import { existsSync, readFileSync, statSync } from 'node:fs';
import { resolve } from 'node:path';
import { describe, expect, it } from 'vitest';

const rootDir = resolve(__dirname, '..', '..', '..');

const REQUIRED_DOCS = [
  'AGENTS.md',
  'README.md',
  'ASSETS_TODO.md',
  'ASSETS_LICENSES.md',
  'docs/PROJECT_GOALS.md',
  'docs/TECH_ARCHITECTURE.md',
  'docs/RULES.md',
  'docs/WORKFLOW.md',
  'docs/PLAN.md',
  'docs/PHASES.md',
  'docs/BLENDER_PIPELINE.md',
  'blender/SPEC.md',
  'blender/BUILD_LOG.md',
  '.agents/skills/phase-execution/SKILL.md',
  '.agents/skills/doc-sync/SKILL.md',
  '.agents/skills/blender-modeling/SKILL.md',
];

const SKILLS = [
  '.agents/skills/phase-execution/SKILL.md',
  '.agents/skills/doc-sync/SKILL.md',
  '.agents/skills/blender-modeling/SKILL.md',
];

describe('Old Trafford 3D Tour — Project Documentation & Agent Governance', () => {
  it('ensures all 16 required documentation and skill files exist and are non-empty', () => {
    for (const relPath of REQUIRED_DOCS) {
      const absPath = resolve(rootDir, relPath);
      expect(existsSync(absPath), `Missing file: ${relPath}`).toBe(true);
      const content = readFileSync(absPath, 'utf-8').trim();
      expect(content.length, `Empty file: ${relPath}`).toBeGreaterThan(0);
    }
  });

  it('enforces Antigravity AGENTS.md size limit (< 24,000 bytes), doc links, and Read-First + Doc-Sync gates', () => {
    const agentsPath = resolve(rootDir, 'AGENTS.md');
    const byteSize = statSync(agentsPath).size;
    const content = readFileSync(agentsPath, 'utf-8');

    expect(byteSize).toBeLessThan(24_000);
    expect(content.startsWith('---')).toBe(false);

    for (const docPath of [
      'docs/PROJECT_GOALS.md',
      'docs/TECH_ARCHITECTURE.md',
      'docs/RULES.md',
      'docs/WORKFLOW.md',
      'docs/PLAN.md',
      'docs/PHASES.md',
      'docs/BLENDER_PIPELINE.md',
      'blender/SPEC.md',
      'blender/BUILD_LOG.md',
      'ASSETS_TODO.md',
      'ASSETS_LICENSES.md',
    ]) {
      expect(content).toContain(docPath);
    }

    expect(content).toMatch(/ĐỌC TRƯỚC KHI LÀM|PHẢI đọc/i);
    expect(content).toMatch(/CẬP NHẬT TÀI LIỆU LIÊN TỤC/i);
  });

  it('validates YAML frontmatter (name and description) on workspace SKILL.md files', () => {
    for (const relPath of SKILLS) {
      const content = readFileSync(resolve(rootDir, relPath), 'utf-8');
      const match = content.match(/^---\r?\n([\s\S]*?)\r?\n---/);
      expect(match, `Missing YAML frontmatter in ${relPath}`).not.toBeNull();
      const frontmatter = match?.[1] ?? '';
      expect(frontmatter).toMatch(/^name:\s*\S+/m);
      expect(frontmatter).toMatch(/^description:\s*\S+/m);
    }
  });

  it('ensures docs/PHASES.md tracks all 6 phases and includes an update log', () => {
    const phasesContent = readFileSync(resolve(rootDir, 'docs/PHASES.md'), 'utf-8');
    for (let i = 1; i <= 6; i += 1) {
      expect(phasesContent).toContain(`Giai đoạn ${i}`);
    }
    expect(phasesContent).toContain('## Nhật ký cập nhật');
  });
});
