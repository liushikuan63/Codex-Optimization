import assert from 'node:assert/strict';
import test from 'node:test';
import { checkFixture } from '../skills/csp-browser-acceptance/scripts/mesh-clearance.mjs';
import { worldTriangles } from '../skills/csp-browser-acceptance/scripts/world-triangles.mjs';

const face = (x, y = 0, z = 0, size = 1) => [x, y, z, x + size, y, z, x, y + size, z];
const triangleAtX = x => [x, 0, 0, x, 1, 0, x, 0, 1];
const fixture = (partA, partB, { minGap = 0, uncertainty = 0, phase = 'rest' } = {}) => ({
  unit: 'mm',
  phases: [phase],
  pairs: [{ a: 'a', b: 'b', minGap, uncertainty }],
  frames: [{ phase, parts: { a: partA, b: partB } }]
});

test('parallel separated triangles report exact gap, closest faces, and points', () => {
  const [result] = checkFixture(fixture([face(0)], [face(0, 0, 2)], { minGap: 1.9 }));
  assert.equal(result.gap, 2);
  assert.equal(result.status, 'pass');
  assert.deepEqual(result.closest, { triangleA: 0, triangleB: 0, pointA: [0, 0, 0], pointB: [0, 0, 2] });
});

test('non-coplanar crossing triangles are reported as intersections', () => {
  const a = [0, 0, 0, 2, 0, 0, 0, 2, 0];
  const b = [0.5, 0.5, -1, 0.5, 0.5, 1, 1.5, 0.5, 0];
  const [result] = checkFixture(fixture([a], [b], { minGap: 0.1 }));
  assert.equal(result.intersects, true);
  assert.equal(result.gap, 0);
  assert.equal(result.status, 'fail');
});

test('coplanar edges that cross without contained vertices still intersect', () => {
  const a = [0, 0, 0, 2, 0, 0, 1, 2, 0];
  const b = [0.5, 1.5, 0, 1.5, 1.5, 0, 1, -0.5, 0];
  const [result] = checkFixture(fixture([a], [b]));
  assert.equal(result.intersects, true);
  assert.equal(result.gap, 0);
});

test('BVH pruning preserves the true nearest triangle face', () => {
  const second = [...Array.from({ length: 6 }, () => triangleAtX(-0.5)), ...Array.from({ length: 7 }, () => triangleAtX(0.4))];
  const [result] = checkFixture(fixture([triangleAtX(0)], second, { minGap: 0.45 }));
  assert.equal(result.gap, 0.4);
  assert.equal(result.closest.triangleA, 0);
  assert.equal(result.closest.triangleB, 6);
  assert.equal(result.status, 'fail');
});

test('sub-millimetre distances at the threshold return review for floating-point margin', () => {
  const first = [0, 0, 0, 0.001, 0, 0, 0, 0.001, 0];
  const second = [2, 0, 0, 2.001, 0, 0, 2, 0.001, 0];
  const [result] = checkFixture(fixture([first], [second], { minGap: 1.999 }));
  assert.ok(Math.abs(result.gap - 1.999) < 1e-10, 'reported gap ' + result.gap);
  assert.equal(result.intersects, false);
  assert.equal(result.status, 'review');
});

test('tiny triangle distance remains finite while point geometry requires review', () => {
  const tiny = [0, 0, 0, 1e-20, 0, 0, 0, 1e-20, 0];
  const point = [2.5e-21, 2.5e-21, 1e-21, 2.5e-21, 2.5e-21, 1e-21, 2.5e-21, 2.5e-21, 1e-21];
  const [result] = checkFixture(fixture([tiny], [point], { minGap: 0.95e-21 }));
  assert.ok(Math.abs(result.gap - 1e-21) < 1e-30, 'reported gap ' + result.gap);
  assert.equal(result.intersects, false);
  assert.equal(result.precisionUncertain, true);
  assert.equal(result.status, 'review');
});

test('uniformly tiny non-degenerate faces can pass when the measured clearance is safe', () => {
  const size = 1e-20, gap = 1e-21;
  const lower = [0, 0, 0, size, 0, 0, 0, size, 0];
  const upper = [0, 0, gap, size, 0, gap, 0, size, gap];
  const [result] = checkFixture(fixture([lower], [upper], { minGap: gap * 0.95 }));
  assert.ok(Math.abs(result.gap - gap) < gap * 1e-12, 'reported gap ' + result.gap);
  assert.equal(result.precisionUncertain, false);
  assert.equal(result.status, 'pass');
});

test('a skinny nonzero-area triangle uses its face interior instead of an edge-only distance', () => {
  const height = 1e-16;
  const face = [0, 0, 0, 1, 0, 0, 0, height, 0];
  const point = [0.5, 0.25 * height, 0.2 * height, 0.5, 0.25 * height, 0.2 * height, 0.5, 0.25 * height, 0.2 * height];
  const [result] = checkFixture(fixture([face], [point], { minGap: 0.25 * height }));
  assert.ok(Math.abs(result.gap - 0.2 * height) < height * 1e-15, 'reported gap ' + result.gap);
  assert.equal(result.precisionUncertain, true);
  assert.equal(result.status, 'fail');
});

test('uniformly tiny meshes are normalized before distance and intersection checks', () => {
  const scale = 1e-100;
  const face = [0, 0, 0, scale, 0, 0, 0, scale, 0];
  const point = [0.25 * scale, 0.25 * scale, scale, 0.25 * scale, 0.25 * scale, scale, 0.25 * scale, 0.25 * scale, scale];
  const [near] = checkFixture(fixture([face], [point], { minGap: 1.02 * scale }));
  assert.ok(Math.abs(near.gap - scale) < scale * 1e-12, 'reported gap ' + near.gap);
  assert.equal(near.status, 'fail');

  const tinyScale = 1e-170;
  const lower = [0, 0, 0, tinyScale, 0, 0, 0, tinyScale, 0];
  const upper = [0, 0, tinyScale, tinyScale, 0, tinyScale, 0, tinyScale, tinyScale];
  const [separated] = checkFixture(fixture([lower], [upper]));
  assert.ok(Math.abs(separated.gap - tinyScale) < tinyScale * 1e-12, 'reported gap ' + separated.gap);
  assert.equal(separated.intersects, false);
});

test('degenerate collinear triangles measure their closed edges and require review', () => {
  const line = [0, 0, 0, 1, 0, 0, 2, 0, 0];
  const triangle = [0.5, -0.2, 0.2, 0.5, 0.2, 0.2, 0.5, 0, 0.5];
  const [result] = checkFixture(fixture([line], [triangle], { minGap: 0.19 }));
  assert.ok(Math.abs(result.gap - 0.2) < 1e-10, 'reported gap ' + result.gap);
  assert.equal(result.status, 'review');
});

test('uncertain threshold bands return review instead of pass', () => {
  const [review] = checkFixture(fixture([face(0)], [face(0, 0, 2.1)], { minGap: 2, uncertainty: 0.2 }));
  const [clear] = checkFixture(fixture([face(0)], [face(0, 0, 2.3)], { minGap: 2, uncertainty: 0.2 }));
  assert.equal(review.status, 'review');
  assert.equal(clear.status, 'pass');
});

test('all declared phases are measured independently', () => {
  const sample = fixture([face(0)], [face(0, 0, 2)]);
  sample.phases.push('loaded');
  sample.frames.push({ phase: 'loaded', parts: { a: [face(0)], b: [face(0, 0, 2.5)] } });
  assert.deepEqual(checkFixture(sample).map(result => result.phase), ['rest', 'loaded']);
});

test('rejects coordinates outside the finite geometry precision range', () => {
  assert.throws(() => checkFixture(fixture([[1e200, 0, 0, 1, 0, 0, 0, 1, 0]], [face(0)])), /numeric range/);
});

test('rejects incomplete phases, pairs, parts, and invalid numeric thresholds', () => {
  const missingPhase = fixture([face(0)], [face(0, 0, 2)]);
  missingPhase.phases.push('missing');
  assert.throws(() => checkFixture(missingPhase), /not measured/);

  const emptyPairs = fixture([face(0)], [face(0)]);
  emptyPairs.pairs = [];
  assert.throws(() => checkFixture(emptyPairs), /non-empty/);

  const missingParts = fixture([face(0)], [face(0)]);
  delete missingParts.frames[0].parts.b;
  assert.throws(() => checkFixture(missingParts), /missing a or b/);

  for (const minGap of [null, '2', -1, Infinity]) {
    assert.throws(() => checkFixture(fixture([face(0)], [face(0)], { minGap })), /thresholds must be finite/);
  }
});

test('NUL characters in distinct part names do not alias pair keys', () => {
  const triangle = face(0);
  const sample = {
    unit: 'mm',
    phases: ['rest'],
    pairs: [
      { a: 'a', b: 'b\u0000c', minGap: 0 },
      { a: 'a\u0000b', b: 'c', minGap: 0 }
    ],
    frames: [{ phase: 'rest', parts: { a: [triangle], 'b\u0000c': [triangle], 'a\u0000b': [triangle], c: [triangle] } }]
  };
  assert.equal(checkFixture(sample).length, 2);
});

test('floating-point threshold margins require review on both sides', () => {
  const first = [0, 0, 0, 0.5, 0, 0, 0, 0.5, 0];
  const second = [1.5, 0, 1, 2, 0, 1, 1.5, 0.5, 1];
  const sample = fixture([first], [second], { minGap: Math.SQRT2 });
  const [result] = checkFixture(sample);
  assert.equal(result.gap, Math.SQRT2);
  assert.equal(result.status, 'review');
});

const identity = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1];
const baseRenderCallback = () => {};
const materialPrototype = { onBeforeRender: baseRenderCallback, onBeforeCompile: baseRenderCallback, customProgramCacheKey: baseRenderCallback };
function mockMesh(values, { indices, groups = [], drawRange = { start: 0, count: Infinity }, material = Object.assign(Object.create(materialPrototype), { visible: true }), matrix = identity } = {}) {
  const position = {
    count: values.length / 3,
    getX: index => values[index * 3],
    getY: index => values[index * 3 + 1],
    getZ: index => values[index * 3 + 2]
  };
  const index = indices && { count: indices.length, getX: offset => indices[offset] };
  const mesh = Object.assign(Object.create({ onBeforeRender: baseRenderCallback }), {
    isMesh: true,
    visible: true,
    geometry: { attributes: { position }, index, groups, drawRange },
    material,
    matrixWorld: { elements: matrix },
    updateWorldMatrix() {},
    traverseVisible(callback) { if (this.visible) callback(this); }
  });
  return mesh;
}

test('world triangle export applies transforms and model-to-millimetre scale', () => {
  const translation = [...identity];
  translation[12] = 2;
  translation[13] = 3;
  translation[14] = 4;
  const mesh = mockMesh([0, 0, 0, 1, 0, 0, 0, 1, 0], { indices: [0, 1, 2], matrix: translation });
  assert.deepEqual(worldTriangles([mesh], 1000, { vertexPositionsVerified: true }), [[2000, 3000, 4000, 3000, 3000, 4000, 2000, 4000, 4000]]);
});

test('world triangle export follows visible material groups and draw ranges', () => {
  const values = [0, 0, 0, 1, 0, 0, 0, 1, 0, 4, 0, 0, 5, 0, 0, 4, 1, 0];
  const groups = [{ start: 0, count: 3, materialIndex: 0 }, { start: 3, count: 3, materialIndex: 1 }];
  const mesh = mockMesh(values, { groups, material: [{ visible: true }, { visible: false }] });
  assert.deepEqual(worldTriangles([mesh], 1, { vertexPositionsVerified: true }), [[0, 0, 0, 1, 0, 0, 0, 1, 0]]);
  mesh.material = { visible: true };
  mesh.geometry.groups = [];
  mesh.geometry.drawRange = { start: 3, count: 3 };
  assert.deepEqual(worldTriangles([mesh], 1, { vertexPositionsVerified: true }), [[4, 0, 0, 5, 0, 0, 4, 1, 0]]);
});

test('world triangle export rejects missing, invalid and unsupported surfaces', () => {
  assert.throws(() => worldTriangles([], 1, { vertexPositionsVerified: true }), /non-empty mesh roots/);
  assert.throws(() => worldTriangles([mockMesh([0, 0, 0, 1, 0, 0, 0, 1, 0])], 0, { vertexPositionsVerified: true }), /positive finite scale/);
  const hidden = mockMesh([0, 0, 0, 1, 0, 0, 0, 1, 0]);
  hidden.visible = false;
  assert.throws(() => worldTriangles([hidden], 1, { vertexPositionsVerified: true }), /No visible Mesh triangles/);
  const instanced = mockMesh([0, 0, 0, 1, 0, 0, 0, 1, 0]);
  instanced.isInstancedMesh = true;
  assert.throws(() => worldTriangles([instanced], 1, { vertexPositionsVerified: true }), /Bake instanced/);
  const morphed = mockMesh([0, 0, 0, 1, 0, 0, 0, 1, 0]);
  morphed.morphTargetInfluences = [0.5];
  assert.throws(() => worldTriangles([morphed], 1, { vertexPositionsVerified: true }), /Bake morph-target/);
});

test('world triangle export requires a confirmed pose and rejects shader callbacks', () => {
  const values = [0, 0, 0, 1, 0, 0, 0, 1, 0];
  const mesh = mockMesh(values);
  assert.throws(() => worldTriangles([mesh]), /Verify that CPU vertex positions/);
  mesh.material.onBeforeCompile = () => {};
  assert.throws(() => worldTriangles([mesh], 1, { vertexPositionsVerified: true }), /Bake shader-deformed/);
  delete mesh.material.onBeforeCompile;
  mesh.onBeforeRender = () => {};
  assert.throws(() => worldTriangles([mesh], 1, { vertexPositionsVerified: true }), /custom render callbacks/);
});

test('world triangle export rejects built-in displacement and BatchedMesh surfaces', () => {
  const mesh = mockMesh([0, 0, 0, 1, 0, 0, 0, 1, 0]);
  mesh.material.displacementMap = {};
  mesh.material.displacementScale = 5;
  assert.throws(() => worldTriangles([mesh], 1, { vertexPositionsVerified: true }), /Bake displacement-mapped/);
  const batched = mockMesh([0, 0, 0, 1, 0, 0, 0, 1, 0]);
  batched.isBatchedMesh = true;
  assert.throws(() => worldTriangles([batched], 1, { vertexPositionsVerified: true }), /Expand BatchedMesh/);
});

test('world triangle export rejects inherited object and material callbacks and NodeMaterial', () => {
  const values = [0, 0, 0, 1, 0, 0, 0, 1, 0];
  const moving = mockMesh(values);
  const movingPrototype = Object.create(Object.getPrototypeOf(moving));
  movingPrototype.onBeforeRender = () => {};
  Object.setPrototypeOf(moving, movingPrototype);
  assert.throws(() => worldTriangles([moving], 1, { vertexPositionsVerified: true }), /custom render callbacks/);

  const materialCallback = mockMesh(values);
  materialCallback.material.onBeforeRender = () => {};
  assert.throws(() => worldTriangles([materialCallback], 1, { vertexPositionsVerified: true }), /custom material render callbacks/);

  const nodeMaterial = mockMesh(values);
  nodeMaterial.material.isNodeMaterial = true;
  nodeMaterial.material.positionNode = {};
  assert.throws(() => worldTriangles([nodeMaterial], 1, { vertexPositionsVerified: true }), /Bake shader-deformed/);
});
