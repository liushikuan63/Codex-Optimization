#!/usr/bin/env node
'use strict';

// Adapted from Qoder-Optimization's electron-asar-code-forensics/asar-peek.cjs.
// Reviewed source: Qoder v0.4.4 commit 6696f3581b57cb37e747a9123e495a51cd3e4d1e.
// The upstream MIT notice is retained in the repository LICENSE.
// This host-adapted subset performs bounded byte search and declaration-boundary
// inspection. It never parses/extracts an ASAR tree or executes application code.
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');

const MAX_FILE_BYTES = 256 * 1024 * 1024;
const MAX_CONTEXT_BYTES = 4096;
const MAX_WINDOWS = 20;
const MAX_PRINTED_FUNCTION_CHARS = 3000;

function parseOptions(args, valueOptions) {
  const positionals = [];
  const options = new Map();
  for (let index = 0; index < args.length; index++) {
    const argument = args[index];
    if (!argument.startsWith('--')) {
      positionals.push(argument);
      continue;
    }
    if (!valueOptions.has(argument)) {
      throw new Error('unsupported option: ' + argument);
    }
    if (options.has(argument)) {
      throw new Error('option may appear only once: ' + argument);
    }
    const value = args[index + 1];
    if (value === undefined || value.startsWith('--')) {
      throw new Error('option requires one value: ' + argument);
    }
    options.set(argument, value);
    index++;
  }
  return { positionals, options };
}

function parseInteger(value, label, minimum, maximum) {
  if (!/^(0|[1-9][0-9]*)$/.test(String(value))) {
    throw new Error(label + ' must be an integer between ' + minimum + ' and ' + maximum);
  }
  const parsed = Number(value);
  if (!Number.isSafeInteger(parsed) || parsed < minimum || parsed > maximum) {
    throw new Error(label + ' must be an integer between ' + minimum + ' and ' + maximum);
  }
  return parsed;
}

function readBundle(filePath) {
  let details;
  try {
    details = fs.statSync(filePath);
  } catch (error) {
    throw new Error('cannot read target file: ' + error.message);
  }
  if (!details.isFile()) {
    throw new Error('target path is not a regular file');
  }
  if (details.size > MAX_FILE_BYTES) {
    throw new Error('target exceeds the ' + MAX_FILE_BYTES + ' byte read limit');
  }
  return fs.readFileSync(filePath);
}

function printable(value) {
  return String(value)
    .replace(/\r\n/g, '\\r\\n')
    .replace(/[\r\n]/g, '\\n')
    .replace(/\t/g, '\\t')
    .replace(/[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f]/g, '.');
}

function escapedPatterns(text) {
  let escaped = '';
  for (let index = 0; index < text.length; index++) {
    const codeUnit = text.charCodeAt(index);
    if (codeUnit <= 0x7f) {
      escaped += text[index];
    } else {
      escaped += '\\u' + codeUnit.toString(16).padStart(4, '0');
    }
  }
  const uppercaseHex = escaped.replace(/\\u([0-9a-f]{4})/g,
    (_, digits) => '\\u' + digits.toUpperCase());
  return [escaped, uppercaseHex, escaped.replace(/\\/g, '\\\\'),
    uppercaseHex.replace(/\\/g, '\\\\')];
}

function searchPatterns(text) {
  const candidates = [Buffer.from(text, 'utf8'), ...escapedPatterns(text).map(value => Buffer.from(value, 'ascii'))];
  const unique = new Map();
  for (const pattern of candidates) {
    if (pattern.length > 0) unique.set(pattern.toString('hex'), pattern);
  }
  return [...unique.values()];
}

function collectMatches(bytes, patterns, contextBytes, maximumWindows) {
  const cursors = patterns.map(pattern => ({ pattern, offset: bytes.indexOf(pattern) }));
  const windows = [];
  let total = 0;
  while (true) {
    let nextOffset = Infinity;
    for (const cursor of cursors) {
      if (cursor.offset >= 0 && cursor.offset < nextOffset) nextOffset = cursor.offset;
    }
    if (nextOffset === Infinity) break;

    let matchLength = 0;
    for (const cursor of cursors) {
      if (cursor.offset !== nextOffset) continue;
      matchLength = Math.max(matchLength, cursor.pattern.length);
      cursor.offset = bytes.indexOf(cursor.pattern, nextOffset + 1);
    }
    if (windows.length < maximumWindows) {
      const start = Math.max(0, nextOffset - contextBytes);
      const end = Math.min(bytes.length, nextOffset + matchLength + contextBytes);
      windows.push({ offset: nextOffset, text: bytes.subarray(start, end).toString('utf8') });
    }
    total++;
  }
  return { total, windows };
}

function findBytes(filePath, searchText, options = {}) {
  if (!searchText) throw new Error('search text must not be empty');
  const contextBytes = options.contextBytes === undefined ? 300 : options.contextBytes;
  const maximumWindows = options.maximumWindows === undefined ? 5 : options.maximumWindows;
  if (!Number.isSafeInteger(contextBytes) || contextBytes < 0 || contextBytes > MAX_CONTEXT_BYTES) {
    throw new Error('context must be between 0 and ' + MAX_CONTEXT_BYTES + ' bytes');
  }
  if (!Number.isSafeInteger(maximumWindows) || maximumWindows < 0 || maximumWindows > MAX_WINDOWS) {
    throw new Error('max must be between 0 and ' + MAX_WINDOWS);
  }
  const bytes = readBundle(filePath);
  return { bytes: bytes.length, ...collectMatches(bytes, searchPatterns(searchText), contextBytes, maximumWindows) };
}

function matchRegion(source, start) {
  const expectedClose = { '(': ')', '{': '}', '[': ']' };
  const stack = [];
  let state = null;
  for (let index = start; index < source.length; index++) {
    const character = source[index];
    if (state) {
      if (character === '\\') {
        index++;
      } else if (state === 'single' && character === "'") {
        state = null;
      } else if (state === 'double' && character === '"') {
        state = null;
      } else if (state === 'template' && character === '`') {
        state = null;
      } else if (state === 'line' && (character === '\n' || character === '\r')) {
        state = null;
      } else if (state === 'block' && character === '*' && source[index + 1] === '/') {
        index++;
        state = null;
      }
      continue;
    }
    if (character === "'") state = 'single';
    else if (character === '"') state = 'double';
    else if (character === '`') state = 'template';
    else if (character === '/' && source[index + 1] === '/') {
      state = 'line';
      index++;
    } else if (character === '/' && source[index + 1] === '*') {
      state = 'block';
      index++;
    } else if (expectedClose[character]) {
      stack.push(expectedClose[character]);
    } else if (character === ')' || character === '}' || character === ']') {
      if (stack.pop() !== character) return -1;
      if (stack.length === 0) return index;
    }
  }
  return -1;
}

function skipWhitespace(source, index) {
  while (index < source.length && /\s/.test(source[index])) index++;
  return index;
}

function expressionEnd(source, start) {
  const closing = { '(': ')', '{': '}', '[': ']' };
  const stack = [];
  let state = null;
  for (let index = start; index < source.length; index++) {
    const character = source[index];
    if (state) {
      if (character === '\\') index++;
      else if (state === 'single' && character === "'") state = null;
      else if (state === 'double' && character === '"') state = null;
      else if (state === 'template' && character === '`') state = null;
      else if (state === 'line' && (character === '\n' || character === '\r')) state = null;
      else if (state === 'block' && character === '*' && source[index + 1] === '/') {
        index++;
        state = null;
      }
      continue;
    }
    if (character === "'") state = 'single';
    else if (character === '"') state = 'double';
    else if (character === '`') state = 'template';
    else if (character === '/' && source[index + 1] === '/') {
      state = 'line';
      index++;
    } else if (character === '/' && source[index + 1] === '*') {
      state = 'block';
      index++;
    } else if (closing[character]) {
      stack.push(closing[character]);
    } else if (character === ')' || character === '}' || character === ']') {
      if (stack.pop() !== character) return -1;
    } else if (stack.length === 0 && (character === ';' || character === '\n' || character === '\r')) {
      return index - 1;
    }
  }
  return source.length - 1;
}

function extractDeclaration(source, start) {
  let opening = start;
  while (opening < source.length && !'({['.includes(source[opening])) {
    if (source[opening] === ';' || source[opening] === '}') return null;
    opening++;
  }
  if (opening >= source.length) return null;

  const firstEnd = matchRegion(source, opening);
  if (firstEnd < 0) return null;
  const afterFirst = skipWhitespace(source, firstEnd + 1);
  if (source.slice(afterFirst, afterFirst + 2) === '=>') {
    const bodyStart = skipWhitespace(source, afterFirst + 2);
    if (source[bodyStart] === '{') {
      const bodyEnd = matchRegion(source, bodyStart);
      return bodyEnd < 0 ? null : source.slice(start, bodyEnd + 1);
    }
    const bodyEnd = expressionEnd(source, bodyStart);
    return bodyEnd < bodyStart ? null : source.slice(start, bodyEnd + 1);
  }
  if (source[afterFirst] === '{') {
    const bodyEnd = matchRegion(source, afterFirst);
    return bodyEnd < 0 ? null : source.slice(start, bodyEnd + 1);
  }
  return null;
}

function declarationHeads(name) {
  return [
    'function ' + name + '(', 'function ' + name + ' (',
    name + '=function(', name + '=function (', name + '= function (',
    name + ':function(', 'const ' + name + '=function(', 'var ' + name + '=function(',
    'let ' + name + '=function(', 'const ' + name + '=(', 'var ' + name + '=(',
    'const ' + name + ' = (', 'let ' + name + ' = (', name + ' = (',
  ];
}

function locateDeclaration(source, name, hint) {
  const candidates = [];
  for (const head of declarationHeads(name)) {
    let offset = -1;
    while ((offset = source.indexOf(head, offset + 1)) >= 0) candidates.push(offset);
  }
  candidates.sort((left, right) => Math.abs(left - hint) - Math.abs(right - hint));
  return candidates[0] ?? -1;
}

function inspectDeclaration(filePath, options) {
  const bytes = readBundle(filePath);
  const source = bytes.toString('latin1');
  const start = options.offset === undefined
    ? locateDeclaration(source, options.name, options.hint ?? 0)
    : options.offset;
  if (!Number.isSafeInteger(start) || start < 0 || start >= source.length) {
    throw new Error('declaration start is outside the target file');
  }
  const declaration = extractDeclaration(source, start);
  if (declaration === null) {
    return { status: 1, output: 'UNBALANCED or unsupported declaration boundary at byte ' + start };
  }
  let syntax = 'OK';
  try {
    // Compile only. The generated function is deliberately never invoked.
    new Function(declaration);
  } catch (error) {
    syntax = 'ERR ' + String(error.message).slice(0, 160);
  }
  const shown = printable(declaration.slice(0, MAX_PRINTED_FUNCTION_CHARS));
  const clipped = declaration.length > MAX_PRINTED_FUNCTION_CHARS ? ' [TRUNCATED]' : '';
  return {
    status: syntax === 'OK' ? 0 : 1,
    output: 'start=' + start + ' bytes=' + Buffer.byteLength(declaration, 'latin1')
      + ' syntax=' + syntax + '\n' + shown + clipped,
  };
}

function commandFind(args) {
  const parsed = parseOptions(args, new Set(['--ctx', '--max']));
  if (parsed.positionals.length !== 2) {
    throw new Error('usage: find <file> <literal> [--ctx N] [--max N]');
  }
  const [filePath, searchText] = parsed.positionals;
  const contextBytes = parsed.options.has('--ctx')
    ? parseInteger(parsed.options.get('--ctx'), '--ctx', 0, MAX_CONTEXT_BYTES) : 300;
  const maximumWindows = parsed.options.has('--max')
    ? parseInteger(parsed.options.get('--max'), '--max', 0, MAX_WINDOWS) : 5;
  const result = findBytes(filePath, searchText, { contextBytes, maximumWindows });
  console.log('file=' + JSON.stringify(filePath) + ' bytes=' + result.bytes);
  console.log('literal=' + JSON.stringify(searchText) + ' hits=' + result.total);
  console.log('printed=' + result.windows.length + ' of ' + result.total);
  result.windows.forEach(window => {
    console.log('--- byte offset ' + window.offset + ' ---\n' + printable(window.text));
  });
  if (result.total === 0) {
    console.log('VERDICT: no matching byte sequence; this says nothing about runtime behavior.');
    return 1;
  }
  return 0;
}

function commandFn(args) {
  const parsed = parseOptions(args, new Set(['--name', '--hint', '--offset']));
  if (parsed.positionals.length !== 1 || (parsed.options.has('--name') === parsed.options.has('--offset'))) {
    throw new Error('usage: fn <file> (--name IDENT [--hint N] | --offset N)');
  }
  const filePath = parsed.positionals[0];
  let offset;
  let name;
  let hint = 0;
  if (parsed.options.has('--name')) {
    name = parsed.options.get('--name');
    if (!/^[A-Za-z_$][A-Za-z0-9_$]*$/.test(name)) throw new Error('--name must be a JavaScript identifier');
    if (parsed.options.has('--hint')) hint = parseInteger(parsed.options.get('--hint'), '--hint', 0, MAX_FILE_BYTES);
  } else {
    offset = parseInteger(parsed.options.get('--offset'), '--offset', 0, MAX_FILE_BYTES);
  }
  const result = inspectDeclaration(filePath, { name, hint, offset });
  console.log(result.output);
  return result.status;
}

function selfTest() {
  const scratchDirectory = fs.mkdtempSync(path.join(os.tmpdir(), 'codex asar peek '));
  let failures = 0;
  let scratchRemoved = false;
  try {
    const fixturePath = path.join(scratchDirectory, 'bundle with spaces.asar');
    const fixture = [
      'function pick(value) { return value === "x" ? 1 : 2; }',
      'const add = (left, right) => { return left + right; };',
      'line MARK and MARK again',
      'const label = "é中";',
      'const escaped = "\\u00e9\\u4e2d";',
      'const escapedUpperHex = "\\u00E9\\u4E2D";',
      'const escapedDouble = "\\\\u00e9\\\\u4e2d";',
      'binary\u0000tail',
    ].join('\n');
    fs.writeFileSync(fixturePath, fixture, 'utf8');
    const cases = [
      ['path with spaces and repeated literal', () => findBytes(fixturePath, 'MARK').total === 2],
      ['UTF-8, uppercase-hex and single/double escaped forms', () => findBytes(fixturePath, 'é中').total === 4],
      ['missing literal is distinguishable', () => findBytes(fixturePath, 'MISSING').total === 0],
      ['find output removes NUL bytes', () => !printable(fixture).includes('\u0000')],
      ['named declaration boundary and syntax', () => inspectDeclaration(fixturePath, { name: 'pick' }).status === 0],
      ['inside-body offset is rejected', () => inspectDeclaration(fixturePath, { offset: fixture.indexOf('return value') }).status === 1],
      ['zero context and zero retained windows are accepted', () => findBytes(fixturePath, 'MARK', { contextBytes: 0, maximumWindows: 0 }).windows.length === 0],
    ];
    for (const [label, check] of cases) {
      try {
        const passed = check();
        console.log((passed ? 'PASS ' : 'FAIL ') + label);
        if (!passed) failures++;
      } catch (error) {
        console.log('FAIL ' + label + ' :: ' + String(error.message).slice(0, 120));
        failures++;
      }
    }
  } finally {
    fs.rmSync(scratchDirectory, { recursive: true, force: true });
    scratchRemoved = !fs.existsSync(scratchDirectory);
    console.log('scratch=' + scratchDirectory + ' removed=' + scratchRemoved);
    if (!scratchRemoved) failures++;
  }
  console.log('SELFTEST pass=' + (7 - failures) + ' fail=' + failures + ' no-run=0');
  return failures === 0 ? 0 : 1;
}

function main(argv) {
  const [command, ...args] = argv;
  if (command === '--selftest') return selfTest();
  if (command === 'find') return commandFind(args);
  if (command === 'fn') return commandFn(args);
  console.log('Usage: asar-peek.cjs find <file> <literal> [--ctx N] [--max N]');
  console.log('       asar-peek.cjs fn <file> (--name IDENT [--hint N] | --offset N)');
  console.log('       asar-peek.cjs --selftest');
  console.log('Commands read bytes and locate declaration boundaries. They never execute application code.');
  return command === undefined || command === 'help' || command === '--help' ? 0 : 2;
}

let exitCode;
try {
  exitCode = main(process.argv.slice(2));
} catch (error) {
  console.error('INPUT_ERROR: ' + String(error.message).slice(0, 240));
  exitCode = 2;
}
process.exitCode = exitCode;
