const fs = require('fs');
const path = require('path');

const CANONICAL_SLOTS = ['splash', 'main', 'final'];
const CANONICAL_FILES = ['demo.gif', 'demo_splash.png', 'demo_main.png', 'demo_final.png'];
const DISCLOSURE_TIERS = ['public-safe', 'internal-team', 'local-ops'];

function defaultRoot(cwd) {
  return path.join(cwd, 'project_details', 'changelog');
}

function resolveChangelogRoot(cwd, opts = {}) {
  if (opts.explicit) return opts.explicit;
  if (process.env.CHANGELOG_DIR) return process.env.CHANGELOG_DIR;
  const persisted = path.join(defaultRoot(cwd), '.changelog-dir');
  if (fs.existsSync(persisted)) {
    const saved = fs.readFileSync(persisted, 'utf8').split(/\r?\n/)[0].trim();
    if (saved) return saved;
  }
  return defaultRoot(cwd);
}

function resolveDisclosureTier(cwd, opts = {}) {
  let tier = null;
  if (opts.explicit) tier = String(opts.explicit).trim();
  else if (process.env.CHANGELOG_DISCLOSURE) tier = String(process.env.CHANGELOG_DISCLOSURE).trim();
  else {
    const persisted = path.join(defaultRoot(cwd), '.changelog-disclosure');
    if (fs.existsSync(persisted)) {
      const saved = fs.readFileSync(persisted, 'utf8').split(/\r?\n/)[0].trim();
      if (saved) tier = saved;
    }
  }
  if (!tier) tier = 'public-safe';
  if (!DISCLOSURE_TIERS.includes(tier)) {
    throw new Error(`Invalid disclosure tier "${tier}". Must be one of: ${DISCLOSURE_TIERS.join(', ')}.`);
  }
  return tier;
}

function validateRoutes(manifest) {
  if (!manifest || !Array.isArray(manifest.routes) || manifest.routes.length === 0) {
    throw new Error('Route manifest must define a non-empty "routes" array.');
  }
  const slots = manifest.routes.map((r) => r.slot);
  for (const slot of CANONICAL_SLOTS) {
    if (!slots.includes(slot)) {
      throw new Error(`Route manifest missing canonical slot "${slot}". Required: ${CANONICAL_SLOTS.join(', ')}.`);
    }
  }
  for (const r of manifest.routes) {
    if (!r.url) throw new Error(`Route slot "${r.slot}" has no url.`);
    if (r.actions && !Array.isArray(r.actions)) {
      throw new Error(`Route slot "${r.slot}" actions must be an array.`);
    }
  }
  return true;
}

function assertAssets(files) {
  const missing = CANONICAL_FILES.filter((f) => !files.includes(f));
  if (missing.length > 0) {
    throw new Error('Capture produced no media for: ' + missing.join(', ') + '. Resolve the pipeline before releasing.');
  }
  return true;
}

const UNIVERSAL_LEAK_RULES = [
  { rule: 'os-home-path', regex: /(?:[A-Za-z]:\\Users\\[^\\\s`"')]+|\/(?:home|Users)\/[A-Za-z0-9._-]+)/ },
  { rule: 'credential-token', regex: /\b(?:ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|sk-[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{20,})\b/ },
  { rule: 'bearer-token', regex: /\bBearer\s+[A-Za-z0-9._-]{20,}/ },
];

const PUBLIC_ONLY_LEAK_RULES = [
  { rule: 'private-ipv4-10', regex: /\b10\.\d{1,3}\.\d{1,3}\.\d{1,3}\b/ },
  { rule: 'private-ipv4-192', regex: /\b192\.168\.\d{1,3}\.\d{1,3}\b/ },
  { rule: 'private-ipv4-172', regex: /\b172\.(?:1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3}\b/ },
  { rule: 'internal-domain', regex: /\b[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.(?:internal|corp|local)\b(?!\.md)/i },
];

function scanLeaks(markdown, disclosureTier = 'public-safe') {
  if (!DISCLOSURE_TIERS.includes(disclosureTier)) {
    throw new Error(`Invalid disclosure tier "${disclosureTier}". Must be one of: ${DISCLOSURE_TIERS.join(', ')}.`);
  }
  const rules = disclosureTier === 'public-safe'
    ? UNIVERSAL_LEAK_RULES.concat(PUBLIC_ONLY_LEAK_RULES)
    : UNIVERSAL_LEAK_RULES;

  const hits = [];
  const lines = String(markdown || '').split(/\r?\n/);
  for (let i = 0; i < lines.length; i++) {
    const line = lines[i];
    if (line.includes('example.com') || line.includes('C:\\Users\\<name>') || line.includes('/home/<name>') || line.includes('/Users/<name>')) {
      continue;
    }
    for (const { rule, regex } of rules) {
      const m = line.match(regex);
      if (m) {
        hits.push({ line: i + 1, rule, snippet: m[0] });
      }
    }
  }
  return hits;
}

function scanPublicSafeLeaks(markdown) {
  return scanLeaks(markdown, 'public-safe');
}

function validateDecisionDoc(markdown) {
  const text = String(markdown || '');
  if (!text.trim()) throw new Error('Decision document is empty.');
  if (/no architectural decisions in this release\.?/i.test(text)) {
    return true;
  }

  // Split into individual DEC entries (accepts ### DEC-001 or * **DEC-001**; allows starter template DEC-NNN)
  const matches = [...text.matchAll(/^(?:#{2,4}\s*|\*\s*\*\*)`?(DEC-(?:\d{3,}|NNN))`?/gm)];
  if (matches.length === 0) {
    throw new Error('Decision document must contain at least one DEC-NNN entry or "No architectural decisions in this release."');
  }

  const requiredFields = ['Status', 'Context', 'Chosen', 'Rejected', 'Consequences', 'Revisit Trigger'];
  for (let i = 0; i < matches.length; i++) {
    const id = matches[i][1];
    const start = matches[i].index;
    const end = i + 1 < matches.length ? matches[i + 1].index : text.length;
    const block = text.slice(start, end);
    const missing = requiredFields.filter((f) => !new RegExp(`\\*\\*${f}[^\\n]*:\\*\\*|\\*\\*${f}\\*\\*:`, 'i').test(block));
    if (missing.length > 0) {
      throw new Error(`Decision ${id} missing required field(s): ${missing.join(', ')}.`);
    }
  }
  return true;
}

function splitMarkdownSections(markdown) {
  const lines = String(markdown || '').split(/\r?\n/);
  const sections = [];
  let current = { heading: '', body: [] };
  for (const line of lines) {
    const h = line.match(/^##\s+(.+)$/);
    if (h) {
      sections.push({ heading: current.heading, body: current.body.join('\n') });
      current = { heading: h[1].trim(), body: [] };
    } else {
      current.body.push(line);
    }
  }
  sections.push({ heading: current.heading, body: current.body.join('\n') });
  return sections;
}

function validatePageMap(markdown, disclosureTier = 'public-safe') {
  const text = String(markdown || '');
  if (!text.trim()) throw new Error('Page map document is empty.');

  const sections = splitMarkdownSections(text);
  const findSection = (pattern) => sections.find((s) => pattern.test(s.heading));

  const requiredPatterns = [
    { name: '1. Application Overview', re: /application\s+overview/i },
    { name: '2. Page and Surface Inventory', re: /(page\s+and\s+surface\s+inventory|page\s+map)/i },
    { name: '3. Connections and Integration Registry', re: /connections\s+and\s+integration/i },
    { name: '4. Blast Radius and Failure Matrix', re: /blast\s+radius/i },
    { name: '5. Validation and Health Probes', re: /validation\s+and\s+health\s+probes/i },
    { name: '6. Degraded Mode Navigation and Recovery', re: /(degraded\s+mode|workarounds|recovery)/i },
  ];

  const missingSections = requiredPatterns.filter((p) => !findSection(p.re)).map((p) => p.name);
  if (missingSections.length > 0) {
    throw new Error(`Page map missing required section(s): ${missingSections.join(', ')}.`);
  }

  // Enforce 100% Blast Radius coverage for all P0 and P1 connections
  const connSec = findSection(/connections\s+and\s+integration/i);
  const blastSec = findSection(/blast\s+radius/i);
  const connLines = connSec.body.split(/\r?\n/).filter((l) => l.trim().startsWith('|'));
  for (const row of connLines) {
    const cells = row.split('|').map((c) => c.trim());
    if (cells.length < 3) continue;
    const component = cells[1].replace(/^`|`$/g, '').trim();
    if (!component || component === 'Component' || /^:?-+:?$/.test(component)) continue;
    const isCritical = /\bP[01]\b/i.test(row);
    if (isCritical && !blastSec.body.toLowerCase().includes(component.toLowerCase())) {
      throw new Error(`Critical connection "${component}" (P0/P1) is missing from the Blast Radius and Failure Matrix section.`);
    }
  }

  // Enforce disclosure leaks gate
  const leaks = scanLeaks(text, disclosureTier);
  if (leaks.length > 0) {
    const detail = leaks.map((l) => `line ${l.line} [${l.rule}]: ${l.snippet}`).join('; ');
    throw new Error(`Disclosure leak(s) detected under tier "${disclosureTier}": ${detail}`);
  }
  return true;
}

function validateReleaseReadme(markdown) {
  const text = String(markdown || '');
  if (!text.trim()) throw new Error('Release readme is empty.');
  const sections = splitMarkdownSections(text);
  const decSec = sections.find((s) => /decisions/i.test(s.heading));
  const mapSec = sections.find((s) => /page\s+map|blast\s+radius/i.test(s.heading));
  if (!decSec) {
    throw new Error('Release readme missing "## Decisions (Why X over Y)" section.');
  }
  if (!mapSec) {
    throw new Error('Release readme missing "## Page Map and Blast Radius Delta" section.');
  }
  validateDecisionDoc(decSec.body);
  return true;
}

module.exports = {
  CANONICAL_SLOTS,
  CANONICAL_FILES,
  DISCLOSURE_TIERS,
  defaultRoot,
  resolveChangelogRoot,
  resolveDisclosureTier,
  validateRoutes,
  assertAssets,
  scanLeaks,
  scanPublicSafeLeaks,
  validateDecisionDoc,
  validatePageMap,
  validateReleaseReadme,
};
