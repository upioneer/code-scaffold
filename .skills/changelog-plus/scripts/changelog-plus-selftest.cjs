#!/usr/bin/env node
/**
 * Changelog Plus maintained selftest.
 * Exercises capture-lib contracts without launching a browser:
 * directory resolution, disclosure tiers, decision ledger schema,
 * page map + blast radius + leak checks, route manifest validation, asset gate.
 */

const assert = require('assert');
const fs = require('fs');
const os = require('os');
const path = require('path');
const lib = require('./capture-lib.cjs');

let passed = 0;
function check(name, fn) {
  fn();
  passed++;
  console.log('ok: ' + name);
}

function makeTempRoot() {
  try {
    return fs.mkdtempSync(path.join(os.tmpdir(), 'clp-selftest-'));
  } catch (e) {
    const alt = path.join(process.cwd(), '.tmp-selftest');
    fs.mkdirSync(alt, { recursive: true });
    return fs.mkdtempSync(path.join(alt, 'clp-selftest-'));
  }
}
const tmpRoot = makeTempRoot();
const defRoot = lib.defaultRoot(tmpRoot);
fs.mkdirSync(defRoot, { recursive: true });

check('default root resolves under project_details/changelog', () => {
  assert.strictEqual(lib.defaultRoot('/proj'), path.join('/proj', 'project_details', 'changelog'));
});

check('explicit root wins over everything', () => {
  process.env.CHANGELOG_DIR = '/from-env';
  fs.writeFileSync(path.join(defRoot, '.changelog-dir'), '/from-file\n');
  assert.strictEqual(lib.resolveChangelogRoot(tmpRoot, { explicit: '/from-param' }), '/from-param');
});

check('env beats persisted file', () => {
  assert.strictEqual(lib.resolveChangelogRoot(tmpRoot, {}), '/from-env');
});

check('persisted file beats default', () => {
  delete process.env.CHANGELOG_DIR;
  assert.strictEqual(lib.resolveChangelogRoot(tmpRoot, {}), '/from-file');
});

check('default when nothing configured', () => {
  fs.rmSync(path.join(defRoot, '.changelog-dir'));
  assert.strictEqual(lib.resolveChangelogRoot(tmpRoot, {}), defRoot);
});

check('disclosure tier precedence: explicit > env > file > public-safe default', () => {
  delete process.env.CHANGELOG_DISCLOSURE;
  assert.strictEqual(lib.resolveDisclosureTier(tmpRoot, {}), 'public-safe');
  fs.writeFileSync(path.join(defRoot, '.changelog-disclosure'), 'local-ops\n');
  assert.strictEqual(lib.resolveDisclosureTier(tmpRoot, {}), 'local-ops');
  process.env.CHANGELOG_DISCLOSURE = 'internal-team';
  assert.strictEqual(lib.resolveDisclosureTier(tmpRoot, {}), 'internal-team');
  assert.strictEqual(lib.resolveDisclosureTier(tmpRoot, { explicit: 'public-safe' }), 'public-safe');
  delete process.env.CHANGELOG_DISCLOSURE;
  fs.rmSync(path.join(defRoot, '.changelog-disclosure'));
});

check('invalid disclosure tier throws', () => {
  assert.throws(() => lib.resolveDisclosureTier(tmpRoot, { explicit: 'secret-dump' }), /Invalid disclosure tier/);
});

const goodManifest = {
  routes: [
    { slot: 'splash', url: '/' },
    { slot: 'main', url: '/app' },
    { slot: 'final', url: '/done' }
  ]
};

check('valid route manifest passes', () => {
  assert.strictEqual(lib.validateRoutes(goodManifest), true);
});

check('manifest missing final slot throws', () => {
  assert.throws(() => lib.validateRoutes({ routes: goodManifest.routes.slice(0, 2) }), /final/);
});

check('manifest with no routes throws', () => {
  assert.throws(() => lib.validateRoutes({}), /routes/);
});

check('full asset set passes the gate', () => {
  assert.strictEqual(lib.assertAssets(['demo.gif', 'demo_splash.png', 'demo_main.png', 'demo_final.png', 'readme.md']), true);
});

check('missing demo.gif fails the gate', () => {
  assert.throws(() => lib.assertAssets(['demo_splash.png', 'demo_main.png', 'demo_final.png']), /demo\.gif/);
});

const tplDir = path.join(__dirname, '..', 'templates');

check('decisions template validates cleanly', () => {
  const tpl = fs.readFileSync(path.join(tplDir, 'decisions.template.md'), 'utf8');
  assert.strictEqual(lib.validateDecisionDoc(tpl), true);
});

check('no architectural decisions attestation passes', () => {
  assert.strictEqual(lib.validateDecisionDoc('No architectural decisions in this release.\n'), true);
});

check('incomplete DEC entry missing Revisit Trigger rejects', () => {
  const badDec = [
    '### DEC-002: Pick Queue B',
    '* **Status:** Accepted',
    '* **Context:** Need async jobs',
    '* **Chosen:** Queue B',
    '* **Rejected:** Queue A',
    '* **Consequences:** Works well',
  ].join('\n');
  assert.throws(() => lib.validateDecisionDoc(badDec), /Revisit Trigger/);
});

check('page-map template validates cleanly under public-safe', () => {
  const tpl = fs.readFileSync(path.join(tplDir, 'page-map.template.md'), 'utf8');
  assert.strictEqual(lib.validatePageMap(tpl, 'public-safe'), true);
});

check('page-map rejects P0 connection missing from Blast Radius', () => {
  const tpl = fs.readFileSync(path.join(tplDir, 'page-map.template.md'), 'utf8');
  const injected = tpl.replace(
    '| `Edge Cache` | Outbound TLS RESP | Precomputed view projections | `REDIS_URL` | `P1 Degraded` |',
    '| `Edge Cache` | Outbound TLS RESP | Precomputed view projections | `REDIS_URL` | `P1 Degraded` |\n| `Billing Webhook` | Inbound HTTPS | Invoice state sync | `BILLING_SECRET` | `P0 Hard` |'
  );
  assert.throws(() => lib.validatePageMap(injected, 'public-safe'), /Billing Webhook/);
});

check('public-safe rejects private IP, internal DNS, OS path, and credential tokens', () => {
  const baseTpl = fs.readFileSync(path.join(tplDir, 'page-map.template.md'), 'utf8');
  assert.throws(() => lib.validatePageMap(baseTpl + '\nHost: 10.0.4.12\n', 'public-safe'), /private-ipv4-10/);
  assert.throws(() => lib.validatePageMap(baseTpl + '\nDB: db.prod.internal\n', 'public-safe'), /internal-domain/);
  assert.throws(() => lib.validatePageMap(baseTpl + '\nPath: C:\\Users\\alice\\repo\n', 'public-safe'), /os-home-path/);
  assert.throws(() => lib.validatePageMap(baseTpl + '\nToken: ghp_1234567890abcdefghijklmnop\n', 'public-safe'), /credential-token/);
  // internal-team allows private hostnames but STILL blocks OS paths & credential tokens
  assert.strictEqual(lib.validatePageMap(baseTpl + '\nDB: db.prod.internal\n', 'internal-team'), true);
  assert.throws(() => lib.validatePageMap(baseTpl + '\nPath: C:\\Users\\alice\\repo\n', 'internal-team'), /os-home-path/);
});

check('release-readme template validates cleanly', () => {
  const tpl = fs.readFileSync(path.join(tplDir, 'release-readme.template.md'), 'utf8');
  assert.strictEqual(lib.validateReleaseReadme(tpl), true);
});

fs.rmSync(tmpRoot, { recursive: true, force: true });
fs.rmSync(path.join(process.cwd(), '.tmp-selftest'), { recursive: true, force: true });
console.log('selftest: ' + passed + ' checks passed');
