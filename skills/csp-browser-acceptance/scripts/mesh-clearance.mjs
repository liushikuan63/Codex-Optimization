#!/usr/bin/env node

// Double-precision closest-distance checks for selected world-space triangle meshes.
// Input: {unit:'mm', pairs:[{a,b,minGap,uncertainty}], frames:[{phase,parts}]}

import { readFile } from "node:fs/promises";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";

const REL_EPS = Number.EPSILON * 32;
const MAX_ABS_COORDINATE = 1e40;
const LEAF_SIZE = 12;
const v = (x, y, z) => [x, y, z];
const sub = (a, b) => v(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
const add = (a, b) => v(a[0] + b[0], a[1] + b[1], a[2] + b[2]);
const mul = (a, n) => v(a[0] * n, a[1] * n, a[2] * n);
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (a, b) => v(a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]);
const length2 = a => dot(a, a);
const clamp = (n, low, high) => Math.max(low, Math.min(high, n));

function pointTriangleClosest(p, a, b, c) {
  const ab = sub(b, a), ac = sub(c, a), ap = sub(p, a);
  const bc = sub(c, b), normal = cross(ab, ac), normalLength = Math.hypot(...normal), normal2 = normalLength * normalLength;
  if (normalLength === 0 || normal2 === 0) {
    const candidates = [pointOnSegment(p, a, b), pointOnSegment(p, b, c), pointOnSegment(p, c, a)];
    candidates.sort((left, right) => length2(sub(p, left)) - length2(sub(p, right)));
    return candidates[0];
  }
  const d1 = dot(ab, ap), d2 = dot(ac, ap);
  if (d1 <= 0 && d2 <= 0) return a;
  const bp = sub(p, b), d3 = dot(ab, bp), d4 = dot(ac, bp);
  if (d3 >= 0 && d4 <= d3) return b;
  const vc = d1 * d4 - d3 * d2;
  if (vc <= 0 && d1 >= 0 && d3 <= 0) return add(a, mul(ab, d1 / (d1 - d3)));
  const cp = sub(p, c), d5 = dot(ab, cp), d6 = dot(ac, cp);
  if (d6 >= 0 && d5 <= d6) return c;
  const vb = d5 * d2 - d1 * d6;
  if (vb <= 0 && d2 >= 0 && d6 <= 0) return add(a, mul(ac, d2 / (d2 - d6)));
  const va = d3 * d6 - d5 * d4;
  if (va <= 0 && d4 - d3 >= 0 && d5 - d6 >= 0) {
    const w = (d4 - d3) / (d4 - d3 + d5 - d6);
    return add(b, mul(sub(c, b), w));
  }
  const unitNormal = mul(normal, 1 / normalLength);
  const distance = dot(ap, unitNormal);
  return sub(p, mul(unitNormal, distance));
}

function pointOnSegment(p, a, b) {
  const edge = sub(b, a), denominator = length2(edge);
  return denominator === 0 ? a : add(a, mul(edge, clamp(dot(sub(p, a), edge) / denominator, 0, 1)));
}

function edgeEdgeClosest(p1, q1, p2, q2) {
  const d1 = sub(q1, p1), d2 = sub(q2, p2), r = sub(p1, p2);
  const aa = dot(d1, d1), ee = dot(d2, d2), ff = dot(d2, r);
  let s, t;
  if (aa === 0 && ee === 0) return [p1, p2];
  if (aa === 0) { s = 0; t = clamp(ff / ee, 0, 1); }
  else {
    const cc = dot(d1, r);
    if (ee === 0) { t = 0; s = clamp(-cc / aa, 0, 1); }
    else {
      const bb = dot(d1, d2), den = aa * ee - bb * bb;
      s = den ? clamp((bb * ff - cc * ee) / den, 0, 1) : 0;
      t = (bb * s + ff) / ee;
      if (t < 0) { t = 0; s = clamp(-cc / aa, 0, 1); }
      else if (t > 1) { t = 1; s = clamp((bb - cc) / aa, 0, 1); }
    }
  }
  return [add(p1, mul(d1, s)), add(p2, mul(d2, t))];
}

function edgeHitsTriangle(start, end, a, b, c) {
  const direction = sub(end, start), edge1 = sub(b, a), edge2 = sub(c, a);
  const h = cross(direction, edge2), determinant = dot(edge1, h);
  const determinantScale = Math.sqrt(length2(edge1)) * Math.sqrt(length2(h));
  if (Math.abs(determinant) <= determinantScale * REL_EPS) return null;
  const inverse = 1 / determinant, s = sub(start, a), u = inverse * dot(s, h);
  if (u < -REL_EPS || u > 1 + REL_EPS) return null;
  const q = cross(s, edge1), w = inverse * dot(direction, q);
  if (w < -REL_EPS || u + w > 1 + REL_EPS) return null;
  const distance = inverse * dot(edge2, q);
  return distance >= -REL_EPS && distance <= 1 + REL_EPS ? add(start, mul(direction, clamp(distance, 0, 1))) : null;
}

function triangle2(first, second) {
  const [a, b, c] = first, [d, e, f] = second;
  const one = [[a, b], [b, c], [c, a]], two = [[d, e], [e, f], [f, d]];
  for (const [x, y] of one) {
    const point = edgeHitsTriangle(x, y, d, e, f);
    if (point) return { gap: 0, pointA: point, pointB: point, intersects: true };
  }
  for (const [x, y] of two) {
    const point = edgeHitsTriangle(x, y, a, b, c);
    if (point) return { gap: 0, pointA: point, pointB: point, intersects: true };
  }
  let best = { gap: Infinity, pointA: null, pointB: null, intersects: false };
  function consider(pointA, pointB) {
    const gap = Math.hypot(...sub(pointA, pointB));
    if (gap < best.gap) best = { gap, pointA, pointB, intersects: false };
  }
  for (const p of first) consider(p, pointTriangleClosest(p, d, e, f));
  for (const p of second) consider(pointTriangleClosest(p, a, b, c), p);
  for (const [x, y] of one) for (const [z, w] of two) {
    const [pointA, pointB] = edgeEdgeClosest(x, y, z, w);
    consider(pointA, pointB);
  }
  best.intersects = best.gap === 0;
  return best;
}

function boxFor(triangles, indices) {
  const min = [Infinity, Infinity, Infinity], max = [-Infinity, -Infinity, -Infinity];
  for (const index of indices) for (const point of triangles[index]) for (let axis = 0; axis < 3; axis++) {
    min[axis] = Math.min(min[axis], point[axis]);
    max[axis] = Math.max(max[axis], point[axis]);
  }
  return { min, max };
}

function boxDistance(one, two) {
  const distances = [];
  for (let axis = 0; axis < 3; axis++) {
    const d = one.max[axis] < two.min[axis] ? two.min[axis] - one.max[axis]
      : two.max[axis] < one.min[axis] ? one.min[axis] - two.max[axis] : 0;
    distances.push(d);
  }
  return Math.hypot(...distances);
}

function normalizePair(first, second) {
  const min = [Infinity, Infinity, Infinity], max = [-Infinity, -Infinity, -Infinity];
  for (const triangle of [...first, ...second]) for (const point of triangle) for (let axis = 0; axis < 3; axis++) {
    min[axis] = Math.min(min[axis], point[axis]);
    max[axis] = Math.max(max[axis], point[axis]);
  }
  const extent = max.map((value, axis) => value - min[axis]);
  const scale = Math.max(...extent) || 1;
  const origin = min.map((value, axis) => value + extent[axis] / 2);
  const normalize = triangles => triangles.map(triangle => triangle.map(point => point.map((value, axis) => (value - origin[axis]) / scale)));
  const restore = point => point.map((value, axis) => origin[axis] + value * scale);
  return { first: normalize(first), second: normalize(second), scale, restore };
}

function precisionUncertain(triangle) {
  const [a, b, c] = triangle, ab = sub(b, a), ac = sub(c, a), bc = sub(c, b);
  const normalLength = Math.hypot(...cross(ab, ac));
  const areaScale = Math.max(Math.hypot(...ab) * Math.hypot(...ac), Math.hypot(...ab) * Math.hypot(...bc), Math.hypot(...ac) * Math.hypot(...bc));
  return areaScale === 0 || normalLength <= areaScale * REL_EPS;
}

function bvh(triangles, indices) {
  const box = boxFor(triangles, indices);
  if (indices.length <= LEAF_SIZE) return { box, indices };
  const extent = box.max.map((n, axis) => n - box.min[axis]);
  const axis = extent.indexOf(Math.max(...extent));
  indices.sort((left, right) => {
    const a = triangles[left].reduce((sum, p) => sum + p[axis], 0) / 3;
    const b = triangles[right].reduce((sum, p) => sum + p[axis], 0) / 3;
    return a - b;
  });
  const middle = Math.floor(indices.length / 2);
  return { box, left: bvh(triangles, indices.slice(0, middle)), right: bvh(triangles, indices.slice(middle)) };
}

function closestGap(first, second) {
  const normalized = normalizePair(first, second);
  first = normalized.first;
  second = normalized.second;
  const leftRoot = bvh(first, first.map((_, index) => index));
  const rightRoot = bvh(second, second.map((_, index) => index));
  let best = { gap: Infinity, pointA: null, pointB: null, intersects: false, triangleA: -1, triangleB: -1 };
  function visit(left, right) {
    if (boxDistance(left.box, right.box) > best.gap) return;
    if (left.indices && right.indices) {
      for (const i of left.indices) for (const j of right.indices) {
        const candidate = triangle2(first[i], second[j]);
        if (!Number.isFinite(candidate.gap) || candidate.gap < 0 || !candidate.pointA.every(Number.isFinite) || !candidate.pointB.every(Number.isFinite)) {
          throw new Error('Non-finite triangle distance');
        }
        if (candidate.gap < best.gap) best = { ...candidate, triangleA: i, triangleB: j };
        if (candidate.intersects) return;
      }
      return;
    }
    if (left.indices) { visit(left, right.left); if (!best.intersects) visit(left, right.right); return; }
    if (right.indices) { visit(left.left, right); if (!best.intersects) visit(left.right, right); return; }
    const children = [[boxDistance(left.left.box, right.box), left.left], [boxDistance(left.right.box, right.box), left.right]];
    children.sort((a, b) => a[0] - b[0]);
    for (const child of children) { visit(child[1], right); if (best.intersects) return; }
  }
  visit(leftRoot, rightRoot);
  if (!Number.isFinite(best.gap)) throw new Error('No finite triangle distance was measured');
  const uncertain = [...first, ...second].some(precisionUncertain);
  return { ...best, gap: best.gap * normalized.scale, pointA: normalized.restore(best.pointA), pointB: normalized.restore(best.pointB), precisionUncertain: uncertain };
}

function triangles(raw, name) {
  if (!Array.isArray(raw) || raw.length === 0) throw new Error(name + ' has no triangles');
  return raw.map((face, index) => {
    if (!Array.isArray(face) || face.length !== 9 || face.some(n => !Number.isFinite(n))) throw new Error(name + ' triangle ' + index + ' is invalid');
    if (face.some(n => Math.abs(n) > MAX_ABS_COORDINATE)) throw new Error(name + ' triangle ' + index + ' exceeds the numeric range');
    return [v(face[0], face[1], face[2]), v(face[3], face[4], face[5]), v(face[6], face[7], face[8])];
  });
}

export function checkFixture(fixture) {
  if (!fixture || fixture.unit !== 'mm' || !Array.isArray(fixture.phases) || !fixture.phases.length
    || !Array.isArray(fixture.pairs) || !fixture.pairs.length || !Array.isArray(fixture.frames) || !fixture.frames.length) {
    throw new Error('Fixture needs unit mm and non-empty phases, pairs and frames');
  }
  if (fixture.phases.some(phase => typeof phase !== 'string' || phase.length === 0)
    || new Set(fixture.phases).size !== fixture.phases.length) throw new Error('Fixture phases must be unique non-empty strings');
  const seenPairs = new Set();
  for (const pair of fixture.pairs) {
    if (!pair || typeof pair.a !== 'string' || !pair.a || typeof pair.b !== 'string' || !pair.b || pair.a === pair.b) throw new Error('Each pair needs two distinct named parts');
    const id = JSON.stringify([pair.a, pair.b].sort());
    if (seenPairs.has(id)) throw new Error('Duplicate part pair ' + pair.a + '/' + pair.b);
    seenPairs.add(id);
    if (typeof pair.minGap !== 'number' || !Number.isFinite(pair.minGap) || pair.minGap < 0
      || (pair.uncertainty !== undefined && (typeof pair.uncertainty !== 'number' || !Number.isFinite(pair.uncertainty) || pair.uncertainty < 0))) {
      throw new Error('Gap and uncertainty thresholds must be finite, non-negative numbers for ' + pair.a + '/' + pair.b);
    }
  }
  const measuredPhases = new Set();
  const results = [];
  for (const frame of fixture.frames) {
    if (!frame || typeof frame.phase !== 'string' || !frame.phase || !frame.parts || typeof frame.parts !== 'object' || Array.isArray(frame.parts)) throw new Error('Each frame needs a named phase and parts');
    if (!fixture.phases.includes(frame.phase)) throw new Error('Undeclared phase ' + frame.phase);
    measuredPhases.add(frame.phase);
    const parts = Object.fromEntries(Object.entries(frame.parts).map(([name, raw]) => [name, triangles(raw, name)]));
    for (const pair of fixture.pairs) {
      if (!Object.hasOwn(parts, pair.a) || !Object.hasOwn(parts, pair.b)) throw new Error(frame.phase + ': missing ' + pair.a + ' or ' + pair.b);
      const required = pair.minGap, uncertainty = pair.uncertainty ?? 0;
      const measurement = closestGap(parts[pair.a], parts[pair.b]);
      const numericMargin = REL_EPS * Math.max(required, measurement.gap, Number.MIN_VALUE);
      const status = measurement.intersects || measurement.gap + uncertainty < required - numericMargin ? 'fail'
        : measurement.precisionUncertain || measurement.gap - uncertainty <= required + numericMargin ? 'review' : 'pass';
      results.push({ phase: frame.phase, a: pair.a, b: pair.b, gap: measurement.gap, intersects: measurement.intersects,
        requiredGap: required, uncertainty, precisionUncertain: measurement.precisionUncertain, status,
        closest: { triangleA: measurement.triangleA, triangleB: measurement.triangleB, pointA: measurement.pointA, pointB: measurement.pointB } });
    }
  }
  if (fixture.phases.some(phase => !measuredPhases.has(phase))) throw new Error('One or more declared phases were not measured');
  return results;
}

if (process.argv[1] && import.meta.url === pathToFileURL(resolve(process.argv[1])).href) {
  const path = process.argv[2];
  if (!path) throw new Error('Usage: node mesh-clearance.mjs fixture.json');
  const results = checkFixture(JSON.parse(await readFile(path, 'utf8')));
  console.log(JSON.stringify({ results }, null, 2));
  if (results.some(result => result.status !== 'pass')) process.exitCode = 1;
}
