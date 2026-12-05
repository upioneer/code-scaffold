#!/usr/bin/env node
/**
 * Decipher Kinetic Motion & Spring Curve Fitter
 * Extracts active motion windows, decomposes 2D/3D CSS transform matrices,
 * fits canonical cubic-bezier curves by RMSE, solves damped harmonic spring
 * parameters from overshoot and settle time, and emits machine similarity verdicts.
 *
 * Provenance Anchor: https://github.com/upioneer/code-scaffold/tree/main/.skills/decipher
 */

import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';

/**
 * Evaluate a CSS cubic-bezier(x1, y1, x2, y2) at progress t in [0, 1] using bisection.
 * @param {number} x1
 * @param {number} y1
 * @param {number} x2
 * @param {number} y2
 * @returns {(t: number) => number}
 */
export function cubicBezier(x1, y1, x2, y2) {
  return (t) => {
    if (t <= 0) return 0;
    if (t >= 1) return 1;
    let lo = 0;
    let hi = 1;
    let u = t;
    for (let i = 0; i < 30; i++) {
      u = (lo + hi) * 0.5;
      const x = 3 * (1 - u) ** 2 * u * x1 + 3 * (1 - u) * u ** 2 * x2 + u ** 3;
      if (x < t) lo = u;
      else hi = u;
    }
    return 3 * (1 - u) ** 2 * u * y1 + 3 * (1 - u) * u ** 2 * y2 + u ** 3;
  };
}

export const CANONICAL_EASINGS = [
  { name: 'linear', family: 'linear', css: 'linear', fn: (t) => t },
  { name: 'ease', family: 'in-out', css: 'cubic-bezier(0.25, 0.1, 0.25, 1)', fn: cubicBezier(0.25, 0.1, 0.25, 1) },
  { name: 'ease-in', family: 'in', css: 'cubic-bezier(0.42, 0, 1, 1)', fn: cubicBezier(0.42, 0, 1, 1) },
  { name: 'ease-out', family: 'out', css: 'cubic-bezier(0, 0, 0.58, 1)', fn: cubicBezier(0, 0, 0.58, 1) },
  { name: 'ease-in-out', family: 'in-out', css: 'cubic-bezier(0.42, 0, 0.58, 1)', fn: cubicBezier(0.42, 0, 0.58, 1) },
  { name: 'material-standard', family: 'in-out', css: 'cubic-bezier(0.4, 0, 0.2, 1)', fn: cubicBezier(0.4, 0, 0.2, 1) },
  { name: 'material-emphasized', family: 'out', css: 'cubic-bezier(0.2, 0, 0, 1)', fn: cubicBezier(0.2, 0, 0, 1) },
  { name: 'easeOutCubic', family: 'out', css: 'cubic-bezier(0.33, 1, 0.68, 1)', fn: cubicBezier(0.33, 1, 0.68, 1) },
  { name: 'easeInOutCubic', family: 'in-out', css: 'cubic-bezier(0.65, 0, 0.35, 1)', fn: cubicBezier(0.65, 0, 0.35, 1) },
  { name: 'easeOutQuint', family: 'out', css: 'cubic-bezier(0.22, 1, 0.36, 1)', fn: cubicBezier(0.22, 1, 0.36, 1) },
  { name: 'easeOutExpo', family: 'out', css: 'cubic-bezier(0.16, 1, 0.3, 1)', fn: cubicBezier(0.16, 1, 0.3, 1) },
  { name: 'easeOutBack', family: 'spring', css: 'cubic-bezier(0.34, 1.56, 0.64, 1)', fn: cubicBezier(0.34, 1.56, 0.64, 1) }
];

/**
 * Decompose a CSS transform matrix(...) or matrix3d(...) string into translation, scale, and rotation (deg).
 * @param {string} transform
 */
export function decomposeTransformMatrix(transform) {
  if (!transform || transform === 'none') {
    return { tx: 0, ty: 0, sx: 1, sy: 1, rot: 0 };
  }
  const match = String(transform).match(/matrix(3d)?\(([^)]+)\)/);
  if (!match) {
    return { tx: 0, ty: 0, sx: 1, sy: 1, rot: 0 };
  }
  const values = match[2].split(',').map((n) => Number(n.trim()));
  if (match[1]) {
    return {
      tx: values[12] || 0,
      ty: values[13] || 0,
      sx: Math.hypot(values[0] || 0, values[1] || 0),
      sy: Math.hypot(values[4] || 0, values[5] || 0),
      rot: (Math.atan2(values[1] || 0, values[0] || 1) * 180) / Math.PI
    };
  }
  return {
    tx: values[4] || 0,
    ty: values[5] || 0,
    sx: Math.hypot(values[0] || 0, values[1] || 0),
    sy: Math.hypot(values[2] || 0, values[3] || 0),
    rot: (Math.atan2(values[1] || 0, values[0] || 1) * 180) / Math.PI
  };
}

/**
 * Solve damped harmonic spring constants (stiffness, damping, zeta) from overshoot fraction and settle time.
 * @param {number} overshootFraction Fractional overshoot (e.g. 0.10 for 10%)
 * @param {number} settleMs Settle duration in milliseconds
 * @param {number} [mass=1]
 */
export function solveSpringParameters(overshootFraction, settleMs, mass = 1) {
  const safeOvershoot = Math.max(1e-4, Math.min(0.95, overshootFraction));
  const lnO = Math.log(safeOvershoot);
  const zeta = -lnO / Math.sqrt(Math.PI * Math.PI + lnO * lnO);
  const settleSec = Math.max(0.05, settleMs / 1000);
  const omega = 4 / (zeta * settleSec);
  const stiffness = omega * omega * mass;
  const damping = 2 * zeta * omega * mass;
  return {
    mass,
    zeta: Number(zeta.toFixed(4)),
    omega: Number(omega.toFixed(3)),
    stiffness: Number(stiffness.toFixed(2)),
    damping: Number(damping.toFixed(2))
  };
}

/**
 * Convert a per-frame pointer lag factor at 60 Hz into a frame-rate-independent dt multiplier.
 * @param {number} kPerFrame
 * @param {number} dtMs
 */
export function frameIndependentLag(kPerFrame, dtMs) {
  return 1 - (1 - kPerFrame) ** (dtMs / 16.6667);
}

/**
 * Extract [tMs, value] samples from a track.json or gl-track.json object.
 */
export function extractSeriesFromTrack(trackObj, { selector, prop = 'y', channel } = {}) {
  if (!trackObj || !Array.isArray(trackObj.samples)) {
    throw new Error('Track object must contain a samples array');
  }
  const series = [];
  if (trackObj.kind === 'gl-track') {
    if (!channel) throw new Error('gl-track input requires --channel <name>');
    const channels = trackObj.channels || {};
    let resolvedKey = channels[channel] ? channel : null;
    if (!resolvedKey) {
      const matches = Object.keys(channels).filter((k) => k.endsWith(`.${channel}`) || k.endsWith(channel));
      if (matches.length === 1) resolvedKey = matches[0];
      else if (matches.length > 1) throw new Error(`Ambiguous channel "${channel}": ${matches.slice(0, 8).join(', ')}`);
      else throw new Error(`Channel "${channel}" not found in gl-track`);
    }
    for (const sample of trackObj.samples) {
      if (sample.v && sample.v[resolvedKey] !== undefined) {
        series.push([Number(sample.t), Number(sample.v[resolvedKey])]);
      }
    }
    return series;
  }

  if (!selector) throw new Error('DOM track input requires --selector <css>');
  for (const sample of trackObj.samples) {
    const el = sample.els?.[selector];
    if (!el) continue;
    const matrix = decomposeTransformMatrix(el.transform);
    const props = {
      x: el.x,
      y: el.y,
      w: el.w,
      h: el.h,
      opacity: el.opacity,
      translateX: matrix.tx,
      translateY: matrix.ty,
      scale: matrix.sx,
      scaleX: matrix.sx,
      scaleY: matrix.sy,
      rotate: matrix.rot
    };
    if (!(prop in props)) {
      throw new Error(`Unsupported property "${prop}". Supported: ${Object.keys(props).join(', ')}`);
    }
    series.push([Number(sample.t), Number(props[prop])]);
  }
  return series;
}

/**
 * Analyze a [tMs, value] series: extract active window, overshoot, best-fit easing, and spring estimate.
 * @param {Array<[number, number]>} rawSeries
 */
export function analyzeMotionSeries(rawSeries) {
  const series = [...rawSeries].sort((a, b) => a[0] - b[0]);
  if (series.length < 4) {
    throw new Error(`Need at least 4 samples to fit motion curve (received ${series.length})`);
  }

  const startVal = series[0][1];
  const endVal = series[series.length - 1][1];
  const span = endVal - startVal;
  const absSpan = Math.abs(span);
  const startEps = Math.max(absSpan * 1e-4, 1e-5);
  const endEps = Math.max(absSpan * 1e-5, 1e-5);

  let firstMovingIdx = 0;
  while (firstMovingIdx < series.length - 1 && Math.abs(series[firstMovingIdx + 1][1] - startVal) <= startEps) {
    firstMovingIdx++;
  }
  let lastMovingIdx = series.length - 1;
  while (lastMovingIdx > firstMovingIdx && Math.abs(series[lastMovingIdx - 1][1] - endVal) <= endEps) {
    lastMovingIdx--;
  }

  const startMs = series[firstMovingIdx][0];
  const endMs = series[lastMovingIdx][0];
  const durationMs = Math.max(1, endMs - startMs);

  let maxOvershoot = 0;
  if (absSpan > 1e-6) {
    for (const [, v] of series) {
      const progress = (v - startVal) / span;
      if (progress > 1) {
        maxOvershoot = Math.max(maxOvershoot, progress - 1);
      }
    }
  }

  const active = series.slice(firstMovingIdx, lastMovingIdx + 1);
  const rankings = CANONICAL_EASINGS.map((easing) => {
    let sqErr = 0;
    for (const [t, v] of active) {
      const u = Math.max(0, Math.min(1, (t - startMs) / durationMs));
      const actualNorm = absSpan > 1e-6 ? (v - startVal) / span : 1;
      const expectedNorm = easing.fn(u);
      const diff = actualNorm - expectedNorm;
      sqErr += diff * diff;
    }
    const rmse = Math.sqrt(sqErr / active.length);
    return {
      name: easing.name,
      family: easing.family,
      css: easing.css,
      rmse: Number(rmse.toFixed(4))
    };
  }).sort((a, b) => a.rmse - b.rmse);

  const overshootPct = Number((maxOvershoot * 100).toFixed(2));
  const bestFit = rankings[0];
  const isSpringLike = overshootPct > 2;
  const springEstimate = isSpringLike ? solveSpringParameters(maxOvershoot, durationMs, 1) : null;

  return {
    sampleCount: series.length,
    startValue: Number(startVal.toFixed(4)),
    endValue: Number(endVal.toFixed(4)),
    travelDistance: Number(span.toFixed(4)),
    delayMs: Number(startMs.toFixed(2)),
    endMs: Number(endMs.toFixed(2)),
    durationMs: Number(durationMs.toFixed(2)),
    overshootPct,
    isSpringLike,
    detectedFamily: isSpringLike ? 'spring' : bestFit.family,
    bestFit,
    topFits: rankings.slice(0, 3),
    springEstimate
  };
}

/**
 * Compare a clone series against a reference series using Decipher motion-faithful parity thresholds.
 */
export function compareMotionSeries(refSeries, cloneSeries, options = {}) {
  const timingThresholdMs = options.timingThresholdMs ?? 80;
  const diffThresholdPct = options.diffThresholdPct ?? 5;

  const refAnalysis = analyzeMotionSeries(refSeries);
  const cloneAnalysis = analyzeMotionSeries(cloneSeries);

  const startErrMs = Number((cloneAnalysis.delayMs - refAnalysis.delayMs).toFixed(2));
  const endErrMs = Number((cloneAnalysis.endMs - refAnalysis.endMs).toFixed(2));
  const durationErrMs = Number((cloneAnalysis.durationMs - refAnalysis.durationMs).toFixed(2));

  // Interpolate clone values onto reference timestamps for pointwise error
  const sortedClone = [...cloneSeries].sort((a, b) => a[0] - b[0]);
  const sampleAt = (t) => {
    if (t <= sortedClone[0][0]) return sortedClone[0][1];
    if (t >= sortedClone[sortedClone.length - 1][0]) return sortedClone[sortedClone.length - 1][1];
    for (let i = 0; i < sortedClone.length - 1; i++) {
      const [t0, v0] = sortedClone[i];
      const [t1, v1] = sortedClone[i + 1];
      if (t >= t0 && t <= t1) {
        const alpha = t1 === t0 ? 0 : (t - t0) / (t1 - t0);
        return v0 + (v1 - v0) * alpha;
      }
    }
    return sortedClone[sortedClone.length - 1][1];
  };

  let maxAbsDiff = 0;
  let sumAbsDiff = 0;
  for (const [t, refVal] of refSeries) {
    const absDiff = Math.abs(sampleAt(t) - refVal);
    if (absDiff > maxAbsDiff) maxAbsDiff = absDiff;
    sumAbsDiff += absDiff;
  }
  const meanAbsDiff = sumAbsDiff / refSeries.length;
  const refTravel = Math.max(Math.abs(refAnalysis.travelDistance), 1e-4);
  const meanAbsDiffPct = (meanAbsDiff / refTravel) * 100;

  const familyMatch = refAnalysis.detectedFamily === cloneAnalysis.detectedFamily;
  const timingPass =
    Math.abs(startErrMs) <= timingThresholdMs &&
    Math.abs(endErrMs) <= timingThresholdMs &&
    Math.abs(durationErrMs) <= timingThresholdMs;
  const curvePass = meanAbsDiffPct <= diffThresholdPct && familyMatch;

  return {
    passed: timingPass && curvePass,
    thresholds: { timingMs: timingThresholdMs, meanAbsDiffPct: diffThresholdPct },
    timingErrorMs: { start: startErrMs, end: endErrMs, duration: durationErrMs },
    easingFamilyMatch: familyMatch,
    maxAbsDiff: Number(maxAbsDiff.toFixed(4)),
    meanAbsDiff: Number(meanAbsDiff.toFixed(4)),
    meanAbsDiffPct: Number(meanAbsDiffPct.toFixed(2)),
    reference: refAnalysis,
    clone: cloneAnalysis
  };
}

function parseCliArgs(argv) {
  const args = {};
  for (let i = 0; i < argv.length; i++) {
    const token = argv[i];
    if (!token.startsWith('--')) continue;
    const eq = token.indexOf('=');
    if (eq !== -1) {
      args[token.slice(2, eq)] = token.slice(eq + 1);
    } else {
      const key = token.slice(2);
      const next = argv[i + 1];
      if (next !== undefined && !next.startsWith('--')) {
        args[key] = next;
        i++;
      } else {
        args[key] = true;
      }
    }
  }
  return args;
}

function runSelfTest() {
  // 1. EaseOutExpo verification (delay 200ms, duration 700ms, translateY 40 -> 0)
  const expoFn = cubicBezier(0.16, 1, 0.3, 1);
  const expoSeries = [];
  for (let t = 0; t <= 1000; t += 20) {
    const u = t <= 200 ? 0 : t >= 900 ? 1 : (t - 200) / 700;
    expoSeries.push([t, 40 * (1 - expoFn(u))]);
  }
  const expoFit = analyzeMotionSeries(expoSeries);
  assert.equal(expoFit.bestFit.name, 'easeOutExpo', 'Expected easeOutExpo best fit');
  assert.ok(expoFit.bestFit.rmse < 0.02, `Expected low RMSE, got ${expoFit.bestFit.rmse}`);
  assert.ok(Math.abs(expoFit.delayMs - 200) <= 25, `Expected delay ~200ms, got ${expoFit.delayMs}`);

  // 2. Damped spring overshoot verification (~10% overshoot, settle ~600ms)
  const springParams = solveSpringParameters(0.1, 600, 1);
  assert.ok(springParams.zeta > 0.55 && springParams.zeta < 0.63, `Expected zeta ~0.59, got ${springParams.zeta}`);
  const omegaD = springParams.omega * Math.sqrt(1 - springParams.zeta ** 2);
  const springSeries = [];
  for (let t = 0; t <= 800; t += 16) {
    const sec = t / 1000;
    const envelope = Math.exp(-springParams.zeta * springParams.omega * sec);
    const val = 1 - envelope * (Math.cos(omegaD * sec) + (springParams.zeta / Math.sqrt(1 - springParams.zeta ** 2)) * Math.sin(omegaD * sec));
    springSeries.push([t, val * 100]);
  }
  const springFit = analyzeMotionSeries(springSeries);
  assert.equal(springFit.isSpringLike, true, 'Expected spring detection from overshoot');
  assert.ok(springFit.overshootPct >= 8 && springFit.overshootPct <= 12, `Expected ~10% overshoot, got ${springFit.overshootPct}`);

  // 3. Compare verdict pass & intentional linear-vs-expo failure
  const passVerdict = compareMotionSeries(expoSeries, expoSeries);
  assert.equal(passVerdict.passed, true, 'Identical series must pass parity check');

  const linearSeries = [];
  for (let t = 0; t <= 1000; t += 20) {
    const u = t <= 200 ? 0 : t >= 900 ? 1 : (t - 200) / 700;
    linearSeries.push([t, 40 * (1 - u)]);
  }
  const failVerdict = compareMotionSeries(expoSeries, linearSeries);
  assert.equal(failVerdict.passed, false, 'Linear clone against easeOutExpo reference must fail');

  // 4. Matrix3d decomposition & frame-rate-independent lag check
  const mat = decomposeTransformMatrix('matrix(1, 0, 0, 1, 24, -18)');
  assert.equal(mat.tx, 24);
  assert.equal(mat.ty, -18);
  const lag60 = frameIndependentLag(0.12, 16.6667);
  assert.ok(Math.abs(lag60 - 0.12) < 1e-4, '60 Hz lag should remain identical');

  console.log(
    JSON.stringify(
      {
        selfTest: 'PASS',
        checks: 4,
        expoFit: { best: expoFit.bestFit.name, rmse: expoFit.bestFit.rmse, durationMs: expoFit.durationMs },
        springFit: { overshootPct: springFit.overshootPct, stiffness: springParams.stiffness, damping: springParams.damping },
        failVerdictMeanDiffPct: failVerdict.meanAbsDiffPct
      },
      null,
      2
    )
  );
}

function loadSeriesFromArgs(args, prefix = '') {
  const seriesKey = prefix ? `${prefix}-series` : 'series';
  const trackKey = prefix ? `${prefix}` : 'track';
  const selectorKey = prefix ? `${prefix}-selector` : 'selector';
  const propKey = prefix ? `${prefix}-prop` : 'prop';
  const channelKey = prefix ? `${prefix}-channel` : 'channel';

  let raw;
  if (args[seriesKey]) {
    raw = JSON.parse(String(args[seriesKey]));
  } else if (args[trackKey]) {
    const absPath = path.resolve(String(args[trackKey]));
    const trackObj = JSON.parse(fs.readFileSync(absPath, 'utf8'));
    raw = extractSeriesFromTrack(trackObj, {
      selector: args[selectorKey] || args.selector,
      prop: args[propKey] || args.prop || 'y',
      channel: args[channelKey] || args.channel
    });
  } else {
    return null;
  }

  const fromMs = args['from-ms'] !== undefined ? Number(args['from-ms']) : -Infinity;
  const toMs = args['to-ms'] !== undefined ? Number(args['to-ms']) : Infinity;
  return raw.filter(([t]) => t >= fromMs && t <= toMs);
}

if (process.argv[1] && process.argv[1].endsWith('fit_motion_curve.mjs')) {
  const args = parseCliArgs(process.argv.slice(2));
  if (args['self-test']) {
    runSelfTest();
    process.exit(0);
  }
  const refSeries = loadSeriesFromArgs(args);
  if (!refSeries) {
    console.error('Usage: node fit_motion_curve.mjs --series "[[0,0],...]" | --track <file.json> --selector <css> --prop <prop> [--compare <clone.json>] [--self-test]');
    process.exit(1);
  }
  const cloneSeries = loadSeriesFromArgs(args, 'compare');
  const result = cloneSeries
    ? compareMotionSeries(refSeries, cloneSeries, {
        timingThresholdMs: args['timing-threshold'] ? Number(args['timing-threshold']) : 80,
        diffThresholdPct: args['diff-threshold'] ? Number(args['diff-threshold']) : 5
      })
    : analyzeMotionSeries(refSeries);
  console.log(JSON.stringify(result, null, 2));
}
