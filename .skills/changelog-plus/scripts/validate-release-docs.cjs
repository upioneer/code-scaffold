#!/usr/bin/env node
/**
 * Changelog Plus Release Documentation & Blast Radius Validator
 *
 * Validates architectural decision ledgers (Why X over Y), living operational
 * page maps (6 mandatory sections, 100% P0/P1 blast-radius coverage, and
 * disclosure-tier leak checks), and per-release readme deltas.
 *
 * Usage:
 *   node validate-release-docs.cjs --decisions <file> --page-map <file> [--release-dir <dir>] [--disclosure public-safe|internal-team|local-ops]
 */

const fs = require('fs');
const path = require('path');
const lib = require('./capture-lib.cjs');

function parseArgs(argv) {
  const args = {};
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === '--release-dir') args.releaseDir = argv[++i];
    else if (a === '--decisions') args.decisions = argv[++i];
    else if (a === '--page-map') args.pageMap = argv[++i];
    else if (a === '--disclosure') args.disclosure = argv[++i];
  }
  return args;
}

function main() {
  const args = parseArgs(process.argv.slice(2));
  const tier = lib.resolveDisclosureTier(process.cwd(), { explicit: args.disclosure });

  if (!args.decisions && !args.pageMap && !args.releaseDir) {
    throw new Error('Specify at least one target: --decisions <file>, --page-map <file>, or --release-dir <dir>.');
  }

  if (args.decisions) {
    if (!fs.existsSync(args.decisions)) {
      throw new Error(`Decisions file not found: ${args.decisions}`);
    }
    const content = fs.readFileSync(args.decisions, 'utf8');
    lib.validateDecisionDoc(content);
    const leaks = lib.scanLeaks(content, tier);
    if (leaks.length > 0) {
      throw new Error(`Disclosure leak(s) in decisions ledger under "${tier}": ` + leaks.map((l) => `line ${l.line} [${l.rule}]`).join(', '));
    }
    console.log(`OK: decisions ledger validated (${args.decisions})`);
  }

  if (args.pageMap) {
    if (!fs.existsSync(args.pageMap)) {
      throw new Error(`Page map file not found: ${args.pageMap}`);
    }
    const content = fs.readFileSync(args.pageMap, 'utf8');
    lib.validatePageMap(content, tier);
    console.log(`OK: page map & blast radius validated under tier "${tier}" (${args.pageMap})`);
  }

  if (args.releaseDir) {
    const readmePath = path.join(args.releaseDir, 'readme.md');
    if (!fs.existsSync(readmePath)) {
      throw new Error(`Release readme not found: ${readmePath}`);
    }
    const content = fs.readFileSync(readmePath, 'utf8');
    lib.validateReleaseReadme(content);
    const leaks = lib.scanLeaks(content, tier);
    if (leaks.length > 0) {
      throw new Error(`Disclosure leak(s) in release readme under "${tier}": ` + leaks.map((l) => `line ${l.line} [${l.rule}]`).join(', '));
    }
    console.log(`OK: release readme validated (${readmePath})`);
  }
}

try {
  main();
} catch (err) {
  console.error('Release docs validation failed: ' + err.message);
  process.exit(1);
}
