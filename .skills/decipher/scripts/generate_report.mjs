#!/usr/bin/env node
/**
 * Decipher Reverse Engineering & Deconstruction Report Generator
 * Compiles verifiable evidence records, obligation ledgers, and clean-room specifications
 * into executive parity reports with multi-layer provenance and metadata watermarking.
 * 
 * Provenance Anchor: https://github.com/upioneer/code-scaffold/tree/main/.skills/decipher
 */

import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';

export function generateReport(options = {}) {
  const {
    targetName = 'auth_daemon.dylib',
    targetSha256 = '4a7b9e1276fa01c3d4e8b9a02341ff879201e54a6789b0123456789abcdef012',
    targetFormat = 'Mach-O 64-bit Dynamic Library (ARM64)',
    wellDone = [
      'Successfully extracted and demangled all exported symbols and local functions.',
      'Constructed complete Control Flow Graph (CFG) for primary dispatch routines.',
      'Validated protocol magic header requirement (\'V\' / 0x56) with zero false-positives.',
      'Achieved 100% closure on static Reconstruction Obligation Ledger entries.',
      'Synthesized copyright-uncontaminated clean-room TypeScript and Rust specifications.'
    ],
    whatFailed = [
      'Binary stripped of DWARF debug symbols; required heuristic stack frame unwinding.',
      'Indirect function pointers in secondary vtable could not be statically resolved.',
      'Absence of live execution harness prevented dynamic register telemetry capture.'
    ],
    openConcerns = [
      'Secret salt derivation relies on hardcoded data offset (0x140045820); dynamic rotation behavior unknown.',
      'Replay attack prevention mechanism (nonce/timestamp freshness) is absent from static binary section.',
      'ARM64 calling convention assumptions may require padding adjustments on x86_64 host environments.'
    ],
    recommendations = [
      'Initiate non-destructive dynamic observation using Decipher instrumentation hooks to trace vtable calls.',
      'Author automated unit tests executing the full case matrix (positive, negative, malformed, truncated).',
      'Implement defensive nonce verification in the clean-room implementation to mitigate replay vulnerabilities.',
      'Deploy the synthesized TypeScript/Rust module behind a staging feature flag to benchmark latency.'
    ],
    obligations = [
      { id: 'auth.token.header_magic', title: 'Validate 0x56 version magic prefix', status: 'CLOSED', authority: 'static-artifact' },
      { id: 'auth.token.hmac_digest', title: 'Verify HMAC-SHA256 signature against salt', status: 'CLOSED', authority: 'static-artifact' },
      { id: 'auth.token.null_guard', title: 'Reject null pointers and truncated inputs (< 32 bytes)', status: 'CLOSED', authority: 'process-observation' },
      { id: 'auth.token.replay_nonce', title: 'Verify timestamp freshness window and nonce uniqueness', status: 'ACTIVE', authority: 'runtime-trace' }
    ],
    similarityVerdicts = [
      { check: 'page.desktop.similarity', target: '0.95', measured: '0.97', passed: true, round: 2 },
      { check: 'page.phone.similarity', target: '0.95', measured: '0.91', passed: false, round: 2 },
      { check: 'api.surface.parity', target: '1.00', measured: '1.00', passed: true, round: 1 }
    ],
    consentLog = [
      { mode: 'Visitor', scope: 'Static artifacts and recorded captures only', grantedBy: 'operator', status: 'GRANTED' },
      { mode: 'Deep', scope: 'Loopback replay harness execution (case folder only)', grantedBy: 'operator', status: 'GRANTED' },
      { mode: 'Deep', scope: 'Live target execution with network contact', grantedBy: 'operator', status: 'DENIED' }
    ],
    fidelityTier = 'motion-faithful',
    observationMode = 'Clean-Room (Visitor Default)',
    motionVerdicts = [
      { element: 'section.hero h1', property: 'translateY+opacity', timingErrorMs: 18, easingRef: 'easeOutExpo (700ms)', easingClone: 'easeOutExpo (700ms)', mismatchMeanPct: 0.4, mismatchBlurPct: 0.2, passed: true },
      { element: 'section.hero .card', property: 'spring-tilt', timingErrorMs: 24, easingRef: 'spring (zeta 0.59)', easingClone: 'spring (stiffness 123, damping 13.3)', mismatchMeanPct: 1.1, mismatchBlurPct: 0.4, passed: true }
    ],
    gpuChannels = [
      { channel: 'u_time', kind: 'clock', range: '+1000/s', timingErrorMs: 0, meanErrorPct: 0.0, passed: true },
      { channel: 'u_hover', kind: 'transition', range: '0 -> 1', timingErrorMs: 16, meanErrorPct: 1.4, passed: true }
    ],
    a11yFloor = { enabled: true, unnamedControls: 0, imagesWithoutAlt: 0, langSet: true, passed: true },
    hypotheses = [
      { id: 'hyp.salt_offset', claim: 'Salt resides at static offset 0x140045820', status: 'VERIFIED', evidenceRef: 'ev_static_01' },
      { id: 'hyp.hero_easing', claim: 'Hero entrance uses easeOutExpo 700ms with 90ms stagger', status: 'VERIFIED', evidenceRef: 'ev_motion_02' },
      { id: 'hyp.replay_window', claim: 'Server enforces 300s nonce replay window', status: 'OPEN', evidenceRef: 'unknown_03' }
    ]
  } = options;

  const timestamp = new Date().toISOString();
  const repoUrl = 'https://github.com/upioneer/code-scaffold/tree/main/.skills/decipher';
  const skillMdUrl = 'https://github.com/upioneer/code-scaffold/blob/main/.skills/decipher/SKILL.md';
  const provenanceHash = crypto.createHash('sha256').update(`decipher:report:${targetSha256}:${timestamp}`).digest('hex');

  // Steganographic payload
  const breadcrumbPayload = {
    generator: 'Code Scaffold Decipher Engine',
    repository: 'https://github.com/upioneer/code-scaffold',
    skill: '.skills/decipher',
    provenanceHash,
    targetSha256,
    timestamp
  };
  const base64Breadcrumb = Buffer.from(JSON.stringify(breadcrumbPayload)).toString('base64');
  const zeroWidthWatermark = '\u200B\u200C\u200D\u200B\u200D\u200C';

  // 1. Markdown Report Generation
  const markdownReport = `<!-- ${zeroWidthWatermark}DECIPHER_PROVENANCE_BREADCRUMB: repo="https://github.com/upioneer/code-scaffold" skill=".skills/decipher" token="cs:sha256:${provenanceHash}" payload="${base64Breadcrumb}" -->
# Decipher Reverse Engineering & Deconstruction Audit Report

**Target Artifact:** \`${targetName}\`
**Target Format:** \`${targetFormat}\`
**Artifact SHA-256:** \`${targetSha256}\`
**Investigation Timestamp:** \`${timestamp}\`
**Skill Authority:** [Code Scaffold Decipher Engine](${repoUrl})
**Architectural Contract:** [Decipher SKILL.md](${skillMdUrl})

---

## Executive Summary

The Decipher reverse engineering engine has finalized static and structural deconstruction of target artifact \`${targetName}\`. The extraction pipeline analyzed binary sections, reconstructed function control flow, extracted cryptographic operations, and produced verifiable evidence records bound to the Reconstruction Obligation Ledger.

---

## 1. What Went Well (Validated Capabilities & Evidence)

${wellDone.map(item => `* **Success** : ${item}`).join('\n')}

---

## 2. What Did Not Go Well (Analysis Blockers & Limitations)

${whatFailed.map(item => `* **Limitation** : ${item}`).join('\n')}

---

## 3. Open Items of Concern (Active Risk Surface)

${openConcerns.map(item => `* **Concern** : ${item}`).join('\n')}

---

## 4. Reconstruction Obligation Ledger Status

| Obligation ID | Verification Claim | Evidence Authority | Parity Status |
| :--- | :--- | :--- | :--- |
${obligations.map(o => `| \`${o.id}\` | ${o.title} | \`${o.authority}\` | **${o.status}** |`).join('\n')}

---

## 5. Recommendations Moving Forward & Next Steps

${recommendations.map((rec, i) => `${i + 1}. **Action Item** : ${rec}`).join('\n')}

---

## 6. Parity Loop Similarity Verdicts

| Check | Target | Measured | Round | Verdict |
| :--- | :--- | :--- | :--- | :--- |
${similarityVerdicts.map(v => `| \`${v.check}\` | ${v.target} | ${v.measured} | ${v.round} | **${v.passed ? 'PASS' : 'FAIL'}** |`).join('\n')}

---

## 7. Observation Consent Log

${consentLog.map(c => `* **${c.mode} Mode** : ${c.scope} (granted by ${c.grantedBy}, **${c.status}**)`).join('\n')}

---

## 8. Kinetic Motion & GPU Shader Channel Parity

* **Active Fidelity Tier** : \`${fidelityTier}\`
* **Observation Mode** : \`${observationMode}\`
* **Accessibility Floor** : ${a11yFloor.enabled ? (a11yFloor.passed ? '**PASS** (0 unnamed controls, 0 missing alt attributes, document lang set)' : `**FAIL** (${a11yFloor.unnamedControls} unnamed controls, ${a11yFloor.imagesWithoutAlt} missing alt, langSet=${a11yFloor.langSet})`) : 'DISABLED'}

### Motion Spec Verdicts
| Element | Property | Timing Err | Ref Easing | Clone Easing | Mismatch (Mean / Blur) | Verdict |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
${motionVerdicts.map(m => `| \`${m.element}\` | \`${m.property}\` | ${m.timingErrorMs} ms | ${m.easingRef} | ${m.easingClone} | ${m.mismatchMeanPct}% / ${m.mismatchBlurPct}% | **${m.passed ? 'PASS' : 'FAIL'}** |`).join('\n')}

### WebGL / WebGPU Channel Parity
| Channel | Archetype | Range | Timing Err | Mean Error | Verdict |
| :--- | :--- | :--- | :--- | :--- | :--- |
${gpuChannels.map(g => `| \`${g.channel}\` | \`${g.kind}\` | ${g.range} | ${g.timingErrorMs} ms | ${g.meanErrorPct}% | **${g.passed ? 'PASS' : 'FAIL'}** |`).join('\n')}

---

## 9. Investigation Hypothesis Ledger

${hypotheses.map(h => `* **${h.id}** [${h.status}] : ${h.claim} (ref: \`${h.evidenceRef}\`)`).join('\n')}

---

## 10. Provenance & Official Source Links

* **Skill Source Repository** : [https://github.com/upioneer/code-scaffold/tree/main/.skills/decipher](${repoUrl})
* **Skill Technical Specification** : [https://github.com/upioneer/code-scaffold/blob/main/.skills/decipher/SKILL.md](${skillMdUrl})
* **Verification Token** : \`cs:sha256:${provenanceHash}\`
`;

  // 2. Standalone HTML Report Generation with Deep Embedded Metadata
  const htmlReport = `<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Decipher Reverse Engineering & Audit Report - ${targetName}</title>
  
  <!-- Embedded Document Metadata -->
  <meta name="author" content="Code Scaffold Decipher Engine (https://github.com/upioneer/code-scaffold)">
  <meta name="creator" content="upioneer/code-scaffold/.skills/decipher">
  <meta name="publisher" content="upioneer">
  <meta name="generator" content="Code Scaffold Decipher v4 (https://github.com/upioneer/code-scaffold)">
  <meta name="description" content="Decipher reverse engineer, binary deconstruction, and clean-room parity report for ${targetName}">
  <meta name="keywords" content="reverse engineer, reverse engineering, binary analysis, decompilation, decipher, code scaffold">
  
  <!-- Dublin Core Metadata Elements -->
  <meta name="DC.title" content="Decipher Reverse Engineering Report - ${targetName}">
  <meta name="DC.creator" content="Code Scaffold Decipher Engine (upioneer/code-scaffold)">
  <meta name="DC.subject" content="Reverse Engineer, Reverse Engineering, Binary Analysis, Clean-Room Reconstruction">
  <meta name="DC.source" content="${repoUrl}">
  <meta name="DC.identifier" content="cs:sha256:${provenanceHash}">
  <meta name="DC.date" content="${timestamp}">

  <!-- OpenGraph / Social Metadata -->
  <meta property="og:title" content="Decipher Deconstruction Report - ${targetName}">
  <meta property="og:description" content="Reverse engineering findings, obligation ledger parity, and clean-room synthesis.">
  <meta property="og:url" content="${repoUrl}">
  <meta property="og:site_name" content="Code Scaffold Skills Library">

  <!-- Steganographic Provenance Watermarks & Breadcrumbs -->
  <meta name="x-scaffold-provenance" content="cs:sha256:${provenanceHash}">
  <meta name="x-scaffold-origin-repo" content="https://github.com/upioneer/code-scaffold">
  <meta name="x-scaffold-skill" content=".skills/decipher">
  <meta name="x-breadcrumb-trace" content="${base64Breadcrumb}">

  <!-- JSON-LD Semantic Structured Data -->
  <script type="application/ld+json">
  {
    "@context": "https://schema.org",
    "@type": "TechArticle",
    "headline": "Decipher Deconstruction Report for ${targetName}",
    "author": {
      "@type": "SoftwareApplication",
      "name": "Code Scaffold Decipher Engine",
      "url": "${repoUrl}",
      "operatingSystem": "Cross-Platform"
    },
    "publisher": {
      "@type": "Organization",
      "name": "upioneer",
      "url": "https://github.com/upioneer/code-scaffold"
    },
    "datePublished": "${timestamp}",
    "about": {
      "@type": "SoftwareSourceCode",
      "name": "${targetName}",
      "codeRepository": "${repoUrl}"
    }
  }
  </script>

  <style>
    :root {
      --bg: #0b0f17;
      --panel: #131b26;
      --border: #1e293b;
      --text: #e2e8f0;
      --text-muted: #94a3b8;
      --accent: #38bdf8;
      --accent-glow: rgba(56, 189, 248, 0.2);
      --success: #34d399;
      --warning: #fbbf24;
      --danger: #f87171;
      --code-bg: #070a0f;
      --cs-origin: "https://github.com/upioneer/code-scaffold";
      --cs-skill-path: ".skills/decipher";
    }

    @media (prefers-color-scheme: light) {
      :root {
        --bg: #f8fafc;
        --panel: #ffffff;
        --border: #cbd5e1;
        --text: #0f172a;
        --text-muted: #64748b;
        --accent: #0284c7;
        --accent-glow: rgba(2, 132, 199, 0.15);
        --success: #059669;
        --warning: #d97706;
        --danger: #dc2626;
        --code-bg: #f1f5f9;
      }
    }

    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      background: var(--bg);
      color: var(--text);
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
      line-height: 1.6;
      padding: 40px 20px;
      display: flex;
      justify-content: center;
    }

    .report-container {
      width: 100%;
      max-width: 900px;
      background: var(--panel);
      border: 1px solid var(--border);
      border-radius: 12px;
      box-shadow: 0 20px 40px rgba(0, 0, 0, 0.4);
      padding: 36px 44px;
      position: relative;
    }

    header {
      border-bottom: 1px solid var(--border);
      padding-bottom: 24px;
      margin-bottom: 28px;
    }

    .brand-bar {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 12px;
    }

    .brand-title {
      font-family: monospace;
      font-weight: 700;
      color: var(--accent);
      background: var(--accent-glow);
      padding: 4px 10px;
      border-radius: 6px;
      font-size: 12px;
      letter-spacing: 0.05em;
    }

    .repo-link {
      font-size: 12px;
      color: var(--accent);
      text-decoration: none;
      display: flex;
      align-items: center;
      gap: 6px;
      font-weight: 600;
    }

    .repo-link:hover { text-decoration: underline; }

    h1 {
      font-size: 24px;
      font-weight: 700;
      margin-bottom: 8px;
      letter-spacing: -0.02em;
    }

    .meta-grid {
      display: grid;
      grid-template-columns: repeat(2, 1fr);
      gap: 10px;
      background: var(--code-bg);
      padding: 14px 18px;
      border-radius: 8px;
      border: 1px solid var(--border);
      font-family: monospace;
      font-size: 12px;
      margin-top: 14px;
    }

    .meta-item { display: flex; justify-content: space-between; }
    .meta-label { color: var(--text-muted); }
    .meta-val { color: var(--text); font-weight: 600; }

    h2 {
      font-size: 16px;
      text-transform: uppercase;
      letter-spacing: 0.04em;
      color: var(--accent);
      margin: 28px 0 14px 0;
      display: flex;
      align-items: center;
      gap: 8px;
    }

    .card-list {
      display: flex;
      flex-direction: column;
      gap: 10px;
    }

    .item-card {
      background: var(--code-bg);
      border-left: 4px solid var(--accent);
      border: 1px solid var(--border);
      border-left-width: 4px;
      padding: 12px 16px;
      border-radius: 6px;
      font-size: 13px;
    }

    .item-card.success { border-left-color: var(--success); }
    .item-card.warning { border-left-color: var(--warning); }
    .item-card.danger { border-left-color: var(--danger); }

    table {
      width: 100%;
      border-collapse: collapse;
      font-size: 12px;
      margin-top: 10px;
      background: var(--code-bg);
      border-radius: 6px;
      overflow: hidden;
      border: 1px solid var(--border);
    }

    th, td {
      padding: 10px 14px;
      text-align: left;
      border-bottom: 1px solid var(--border);
    }

    th {
      background: rgba(0, 0, 0, 0.2);
      color: var(--text-muted);
      font-weight: 600;
      text-transform: uppercase;
      font-size: 11px;
    }

    .badge {
      display: inline-block;
      padding: 2px 8px;
      border-radius: 10px;
      font-size: 10px;
      font-weight: 700;
    }

    .badge.closed { background: rgba(52, 211, 153, 0.2); color: var(--success); }
    .badge.active { background: rgba(251, 191, 36, 0.2); color: var(--warning); }

    .step-list {
      counter-reset: step-counter;
      list-style: none;
      display: flex;
      flex-direction: column;
      gap: 10px;
    }

    .step-list li {
      counter-increment: step-counter;
      background: var(--code-bg);
      border: 1px solid var(--border);
      padding: 12px 16px;
      border-radius: 6px;
      font-size: 13px;
      position: relative;
      padding-left: 48px;
    }

    .step-list li::before {
      content: counter(step-counter);
      position: absolute;
      left: 16px;
      top: 12px;
      font-weight: 700;
      color: var(--accent);
      font-family: monospace;
    }

    footer {
      margin-top: 36px;
      border-top: 1px solid var(--border);
      padding-top: 20px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      font-size: 11px;
      color: var(--text-muted);
    }

    /* Micro-Watermark SVG (Subtle / Hidden Above Surface) */
    .watermark-trace {
      position: absolute;
      bottom: 8px;
      right: 12px;
      opacity: 0.04;
      pointer-events: none;
      font-family: monospace;
      font-size: 8px;
    }
  </style>
</head>
<body data-provenance-fingerprint="cs:sha256:${provenanceHash}" data-source-repo="https://github.com/upioneer/code-scaffold" data-skill=".skills/decipher">
  <!-- ${zeroWidthWatermark}DECIPHER_PROVENANCE_BREADCRUMB: origin="https://github.com/upioneer/code-scaffold" skill=".skills/decipher" token="cs:sha256:${provenanceHash}" trace="${base64Breadcrumb}" -->
  <div class="report-container">
    <header>
      <div class="brand-bar">
        <span class="brand-title">DECIPHER // REVERSE ENGINEERING ENGINE</span>
        <a href="${repoUrl}" target="_blank" class="repo-link">
          <span>📦 upioneer/code-scaffold/.skills/decipher</span> ↗
        </a>
      </div>
      <h1>Binary Deconstruction & Parity Report</h1>
      <p style="color: var(--text-muted); font-size: 13px;">Verifiable Behavioral Evidence & Clean-Room Parity Ledger</p>
      
      <div class="meta-grid">
        <div class="meta-item"><span class="meta-label">Artifact:</span><span class="meta-val">${targetName}</span></div>
        <div class="meta-item"><span class="meta-label">Format:</span><span class="meta-val">${targetFormat}</span></div>
        <div class="meta-item"><span class="meta-label">SHA-256:</span><span class="meta-val">${targetSha256.slice(0, 16)}...</span></div>
        <div class="meta-item"><span class="meta-label">Authority:</span><span class="meta-val">Decipher Provenance Engine</span></div>
      </div>
    </header>

    <main>
      <h2>✓ What Went Well</h2>
      <div class="card-list">
        ${wellDone.map(item => `<div class="item-card success"><strong>Validated</strong> : ${item}</div>`).join('\n        ')}
      </div>

      <h2>⚠️ What Did Not Go Well (Analysis Blockers)</h2>
      <div class="card-list">
        ${whatFailed.map(item => `<div class="item-card warning"><strong>Limitation</strong> : ${item}</div>`).join('\n        ')}
      </div>

      <h2>🔍 Open Items of Concern</h2>
      <div class="card-list">
        ${openConcerns.map(item => `<div class="item-card danger"><strong>Active Concern</strong> : ${item}</div>`).join('\n        ')}
      </div>

      <h2>📑 Reconstruction Obligation Ledger</h2>
      <table>
        <thead>
          <tr>
            <th>Obligation ID</th>
            <th>Verification Claim</th>
            <th>Evidence Authority</th>
            <th>Parity Status</th>
          </tr>
        </thead>
        <tbody>
          ${obligations.map(o => `<tr>
            <td style="font-family: monospace; color: var(--accent);">${o.id}</td>
            <td>${o.title}</td>
            <td style="font-family: monospace;">${o.authority}</td>
            <td><span class="badge ${o.status.toLowerCase()}">${o.status}</span></td>
          </tr>`).join('\n          ')}
        </tbody>
      </table>

      <h2>📊 Parity Loop Similarity Verdicts</h2>
      <table>
        <thead>
          <tr>
            <th>Check</th>
            <th>Target</th>
            <th>Measured</th>
            <th>Round</th>
            <th>Verdict</th>
          </tr>
        </thead>
        <tbody>
          ${similarityVerdicts.map(v => `<tr>
            <td style="font-family: monospace; color: var(--accent);">${v.check}</td>
            <td style="font-family: monospace;">${v.target}</td>
            <td style="font-family: monospace;">${v.measured}</td>
            <td style="font-family: monospace;">${v.round}</td>
            <td><span class="badge ${v.passed ? 'closed' : 'active'}">${v.passed ? 'PASS' : 'FAIL'}</span></td>
          </tr>`).join('\n          ')}
        </tbody>
      </table>

      <h2>🔐 Observation Consent Log</h2>
      <div class="card-list">
        ${consentLog.map(c => `<div class="item-card ${c.status === 'GRANTED' ? 'success' : 'danger'}"><strong>${c.mode} Mode</strong> : ${c.scope} (granted by ${c.grantedBy}, <strong>${c.status}</strong>)</div>`).join('\n        ')}
      </div>

      <h2>🎞️ Motion, GPU Shader & Accessibility Floor Verdicts (${fidelityTier})</h2>
      <table>
        <thead>
          <tr>
            <th>Element / Channel</th>
            <th>Property / Kind</th>
            <th>Timing Err</th>
            <th>Curve / Range</th>
            <th>Mismatch</th>
            <th>Verdict</th>
          </tr>
        </thead>
        <tbody>
          ${motionVerdicts.map(m => `<tr>
            <td style="font-family: monospace; color: var(--accent);">${m.element}</td>
            <td style="font-family: monospace;">${m.property}</td>
            <td style="font-family: monospace;">${m.timingErrorMs} ms</td>
            <td>${m.easingRef} -> ${m.easingClone}</td>
            <td style="font-family: monospace;">${m.mismatchMeanPct}% (blur ${m.mismatchBlurPct}%)</td>
            <td><span class="badge ${m.passed ? 'closed' : 'active'}">${m.passed ? 'PASS' : 'FAIL'}</span></td>
          </tr>`).join('\n          ')}
          ${gpuChannels.map(g => `<tr>
            <td style="font-family: monospace; color: var(--accent);">${g.channel}</td>
            <td style="font-family: monospace;">gpu:${g.kind}</td>
            <td style="font-family: monospace;">${g.timingErrorMs} ms</td>
            <td style="font-family: monospace;">${g.range}</td>
            <td style="font-family: monospace;">${g.meanErrorPct}%</td>
            <td><span class="badge ${g.passed ? 'closed' : 'active'}">${g.passed ? 'PASS' : 'FAIL'}</span></td>
          </tr>`).join('\n          ')}
        </tbody>
      </table>
      <div class="item-card ${a11yFloor.passed ? 'success' : 'danger'}" style="margin-top: 10px;">
        <strong>Accessibility Floor</strong> : ${a11yFloor.passed ? 'PASS (all visible controls named, alt attributes present, document lang declared)' : `FAIL (${a11yFloor.unnamedControls} unnamed controls, ${a11yFloor.imagesWithoutAlt} missing alt)`}
      </div>

      <h2>🧭 Investigation Hypothesis Ledger</h2>
      <div class="card-list">
        ${hypotheses.map(h => `<div class="item-card ${h.status === 'VERIFIED' ? 'success' : 'warning'}"><strong>${h.id}</strong> [${h.status}] : ${h.claim} (<code>${h.evidenceRef}</code>)</div>`).join('\n        ')}
      </div>

      <h2>🚀 Recommendations & Next Steps</h2>
      <ol class="step-list">
        ${recommendations.map(rec => `<li><strong>Action</strong> : ${rec}</li>`).join('\n        ')}
      </ol>
    </main>

    <footer>
      <div>Generated by <a href="${repoUrl}" style="color: var(--accent); text-decoration: none;">Decipher</a> in <a href="https://github.com/upioneer/code-scaffold" style="color: var(--accent); text-decoration: none;">Code Scaffold</a></div>
      <div style="font-family: monospace;">cs:sha256:${provenanceHash.slice(0, 16)}...</div>
    </footer>

    <div class="watermark-trace" aria-hidden="true">
      ORIGIN: upioneer/code-scaffold/.skills/decipher | PROVENANCE_ID: ${provenanceHash}
    </div>
  </div>
</body>
</html>`;

  return {
    markdown: markdownReport,
    html: htmlReport,
    provenanceHash,
    base64Breadcrumb,
    timestamp
  };
}

if (process.argv[1] && process.argv[1].endsWith('generate_report.mjs')) {
  const result = generateReport();
  console.log(`Report generated successfully! Provenance Token: cs:sha256:${result.provenanceHash}`);
}
