"use strict";

const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { spawnSync } = require('node:child_process');

const helper = path.resolve(__dirname, '../skills/csp-desktop-verification/scripts/asar-peek.cjs');
const scratch = fs.mkdtempSync(path.join(os.tmpdir(), 'codex asar peek tests '));
test.after(() => fs.rmSync(scratch, { recursive: true, force: true }));

function runHelper(args) {
  return spawnSync(process.execPath, [helper, ...args], {
    cwd: scratch,
    encoding: 'utf8',
    windowsHide: true,
  });
}

const bundlePath = path.join(scratch, 'bundle with spaces.asar');
fs.writeFileSync(bundlePath, [
  'function pick(value) { return value === "x" ? 1 : 2; }',
  'const add = (left, right) => { return left + right; };',
  'const label = "数据同步中";',
  'const escaped = "\\u6570\\u636e\\u540c\\u6b65\\u4e2d";',
  'const escapedUpperHex = "\\u6570\\u636E\\u540C\\u6B65\\u4E2D";',
  'const escapedDouble = "\\\\u6570\\\\u636e\\\\u540c\\\\u6b65\\\\u4e2d";',
  'twice HIT and HIT again',
  'binary\u0000tail',
].join('\n'), 'utf8');

test('find accepts bundle paths with spaces and counts all repeated matches', () => {
  const result = runHelper(['find', bundlePath, 'HIT', '--ctx', '0', '--max', '1']);
  assert.equal(result.status, 0, result.stderr);
  assert.match(result.stdout, /hits=2/);
  assert.match(result.stdout, /printed=1 of 2/);
  assert.doesNotMatch(result.stdout, /\u0000/);
});

test('zero matches, missing paths and invalid options have distinct exit codes', () => {
  const zeroMatches = runHelper(['find', bundlePath, 'NOT_PRESENT']);
  const missingPath = runHelper(['find', path.join(scratch, 'missing bundle.asar'), 'NOT_PRESENT']);
  const invalidLimit = runHelper(['find', bundlePath, 'HIT', '--max', '21']);
  assert.equal(zeroMatches.status, 1, zeroMatches.stderr);
  assert.match(zeroMatches.stdout, /hits=0/);
  assert.equal(missingPath.status, 2);
  assert.match(missingPath.stderr, /cannot read target file/);
  assert.equal(invalidLimit.status, 2);
  assert.match(invalidLimit.stderr, /--max must be an integer/);
});

test('find matches UTF-8 and escaped Unicode while respecting bounded inputs', () => {
  const unicode = runHelper(['find', bundlePath, '数据同步中']);
  const emptyLiteral = runHelper(['find', bundlePath, '']);
  const largeContext = runHelper(['find', bundlePath, 'HIT', '--ctx', '4097']);
  assert.equal(unicode.status, 0, unicode.stderr);
  assert.match(unicode.stdout, /hits=4/);
  assert.equal(emptyLiteral.status, 2);
  assert.match(emptyLiteral.stderr, /search text must not be empty/);
  assert.equal(largeContext.status, 2);
});

test('find accepts inclusive context and output bounds and rejects values beyond them', () => {
  const maximums = runHelper(['find', bundlePath, 'HIT', '--ctx', '4096', '--max', '20']);
  const zeroOutput = runHelper(['find', bundlePath, 'HIT', '--ctx', '0', '--max', '0']);
  const negativeContext = runHelper(['find', bundlePath, 'HIT', '--ctx', '-1']);
  const duplicateOption = runHelper(['find', bundlePath, 'HIT', '--max', '1', '--max', '2']);
  assert.equal(maximums.status, 0, maximums.stderr);
  assert.equal(zeroOutput.status, 0, zeroOutput.stderr);
  assert.match(zeroOutput.stdout, /hits=2/);
  assert.match(zeroOutput.stdout, /printed=0 of 2/);
  assert.equal(negativeContext.status, 2);
  assert.equal(duplicateOption.status, 2);
});

test('fn locates a declaration but refuses a body offset', () => {
  const found = runHelper(['fn', bundlePath, '--name', 'pick']);
  const bodyOffset = fs.readFileSync(bundlePath, 'latin1').indexOf('return value');
  const insideBody = runHelper(['fn', bundlePath, '--offset', String(bodyOffset)]);
  assert.equal(found.status, 0, found.stderr);
  assert.match(found.stdout, /syntax=OK/);
  assert.match(found.stdout, /function pick/);
  assert.equal(insideBody.status, 1);
  assert.match(insideBody.stdout, /UNBALANCED or unsupported declaration boundary/);
});

test('helper has no application-code execution command', () => {
  const source = fs.readFileSync(helper, 'utf8');
  const help = runHelper(['--help']);
  assert.doesNotMatch(source, /function commandExec\s*\(/);
  assert.doesNotMatch(help.stdout, /\bexec\b/);
  assert.match(help.stdout, /never execute application code/);
});

test('selftest reports all cases and removes its own scratch directory', () => {
  const result = runHelper(['--selftest']);
  assert.equal(result.status, 0, result.stderr + result.stdout);
  assert.match(result.stdout, /SELFTEST pass=7 fail=0 no-run=0/);
  const scratchMatch = result.stdout.match(/codex asar peek [^\\/\r\n]+/);
  assert.ok(scratchMatch, result.stdout);
});
