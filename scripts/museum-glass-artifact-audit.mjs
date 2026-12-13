#!/usr/bin/env node
'use strict';

import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { fileURLToPath } from 'node:url';

const moduleFile = fileURLToPath(import.meta.url);

const TEXT_EXT = new Set(['.html','.htm','.js','.mjs','.cjs','.css','.json','.txt','.xml','.svg','.webmanifest','.map']);
const MEDIA_EXT = new Set([
  '.png','.jpg','.jpeg','.webp','.gif','.svg','.avif','.heic','.tif','.tiff',
  '.mp4','.mov','.webm','.m4v','.mp3','.wav','.flac','.ogg',
  '.pdf','.doc','.docx','.zip','.7z','.psd','.ai','.dng','.raw','.cr2','.nef','.arw'
]);
const FORBIDDEN_PATH = /(^|\/)(\.env(?:\.[^/]*)?|\.dev\.vars|\.wrangler|secrets?)(\/|$)|\.(?:pem|key|p12|pfx)$/i;
const SECRET_PATTERNS = [
  ['private-key', /-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----/],
  ['aws-access-key', /\bAKIA[0-9A-Z]{16}\b/],
  ['github-token', /\b(?:gh[pousr]_[A-Za-z0-9]{30,255}|github_pat_[A-Za-z0-9_]{60,})\b/],
  ['stripe-secret', /\bsk_(?:live|test)_[A-Za-z0-9]{16,}\b/],
  ['supabase-secret', /\b(?:sb_secret_[A-Za-z0-9_-]{10,}|eyJ[A-Za-z0-9_-]{20,}\.eyJ[A-Za-z0-9_-]{20,})\b/],
  ['openai-secret', /\bsk-(?:proj|svcacct)-[A-Za-z0-9_-]{20,}\b/],
  ['jwt-like-token', /\beyJ[A-Za-z0-9_-]{15,}\.eyJ[A-Za-z0-9_-]{15,}\.[A-Za-z0-9_-]{15,}\b/],
  ['secret-env-assignment', /\b(?:CLOUDFLARE_API_TOKEN|SUPABASE_SERVICE_ROLE_KEY|STRIPE_SECRET_KEY|OPENAI_API_KEY|DATABASE_URL|JWT_SECRET|PRIVATE_KEY)\s*[:=]\s*['"][^'"]{8,}['"]/i],
  ['private-network-endpoint', /https?:\/\/(?:localhost|127(?:\.\d{1,3}){3}|10(?:\.\d{1,3}){3}|192\.168(?:\.\d{1,3}){2}|172\.(?:1[6-9]|2\d|3[01])(?:\.\d{1,3}){2})(?::\d+)?\b/i]
];

function fail(message) { throw new Error(message); }
function sha256(bytes) { return crypto.createHash('sha256').update(bytes).digest('hex'); }
function isInside(root, candidate) {
  const rel = path.relative(root, candidate);
  return rel === '' || (!rel.startsWith('..' + path.sep) && rel !== '..' && !path.isAbsolute(rel));
}
function walk(root) {
  const files = [];
  function visit(dir) {
    for (const item of fs.readdirSync(dir, { withFileTypes: true })) {
      const full = path.join(dir, item.name);
      const stat = fs.lstatSync(full);
      if (stat.isSymbolicLink()) fail('SYMLINK_NOT_ALLOWED: ' + path.relative(root, full));
      if (stat.isDirectory()) visit(full);
      else if (stat.isFile()) files.push(full);
      else fail('SPECIAL_FILE_NOT_ALLOWED: ' + path.relative(root, full));
    }
  }
  visit(root);
  return files.sort((a,b) => path.relative(root,a).localeCompare(path.relative(root,b)));
}
function jpegDimensions(buf) {
  if (buf.length < 4 || buf[0] !== 0xff || buf[1] !== 0xd8) return null;
  let offset = 2;
  while (offset + 4 < buf.length) {
    if (buf[offset] !== 0xff) { offset += 1; continue; }
    const marker = buf[offset + 1];
    offset += 2;
    if (marker === 0xd8 || marker === 0xd9 || (marker >= 0xd0 && marker <= 0xd7)) continue;
    if (offset + 2 > buf.length) break;
    const length = buf.readUInt16BE(offset);
    if (length < 2 || offset + length > buf.length) break;
    if ([0xc0,0xc1,0xc2,0xc3,0xc5,0xc6,0xc7,0xc9,0xca,0xcb,0xcd,0xce,0xcf].includes(marker)) {
      if (length < 7) break;
      return { width: buf.readUInt16BE(offset + 5), height: buf.readUInt16BE(offset + 3) };
    }
    offset += length;
  }
  return null;
}
function imageDimensions(file, ext) {
  const buf = fs.readFileSync(file);
  if (ext === '.png') {
    if (buf.length < 24 || !buf.subarray(0,8).equals(Buffer.from([137,80,78,71,13,10,26,10]))) return null;
    return { width: buf.readUInt32BE(16), height: buf.readUInt32BE(20) };
  }
  if (ext === '.gif') {
    if (buf.length < 10 || !/^GIF8[79]a$/.test(buf.toString('ascii',0,6))) return null;
    return { width: buf.readUInt16LE(6), height: buf.readUInt16LE(8) };
  }
  if (ext === '.jpg' || ext === '.jpeg') return jpegDimensions(buf);
  if (ext === '.webp') {
    if (buf.length < 30 || buf.toString('ascii',0,4) !== 'RIFF' || buf.toString('ascii',8,12) !== 'WEBP') return null;
    const kind = buf.toString('ascii',12,16);
    if (kind === 'VP8X') return { width: 1 + buf[24] + (buf[25]<<8) + (buf[26]<<16), height: 1 + buf[27] + (buf[28]<<8) + (buf[29]<<16) };
    if (kind === 'VP8 ' && buf.length >= 30 && buf[23] === 0x9d && buf[24] === 0x01 && buf[25] === 0x2a) {
      return { width: buf.readUInt16LE(26) & 0x3fff, height: buf.readUInt16LE(28) & 0x3fff };
    }
    return null;
  }
  return null;
}
function inspectText(file, relative) {
  const ext = path.extname(file).toLowerCase();
  if (!TEXT_EXT.has(ext)) return;
  const stat = fs.statSync(file);
  if (stat.size > 5 * 1024 * 1024) fail('TEXT_FILE_TOO_LARGE_TO_INSPECT: ' + relative);
  const body = fs.readFileSync(file, 'utf8');
  if (ext === '.map' || /sourceMappingURL\s*=/.test(body)) fail('SOURCE_MAP_REFERENCE: ' + relative);
  for (const [id, regex] of SECRET_PATTERNS) {
    regex.lastIndex = 0;
    if (regex.test(body)) fail('POSSIBLE_SECRET_OR_INTERNAL_ENDPOINT (' + id + '): ' + relative);
  }
  if (['.js','.mjs','.cjs'].includes(ext) && /\bconsole\s*\.\s*(?:log|debug|info|warn|error|trace)\s*\(/.test(body)) {
    fail('CLIENT_CONSOLE_OUTPUT: ' + relative);
  }
  if (['.js','.mjs','.cjs'].includes(ext) && /\bdebugger\s*;/.test(body)) fail('DEBUGGER_STATEMENT: ' + relative);
}
function safeManifestPath(value) {
  if (typeof value !== 'string' || !value || value.includes('\\') || value.startsWith('/') || value.split('/').some(x => !x || x === '.' || x === '..')) {
    fail('INVALID_MEDIA_MANIFEST_PATH');
  }
  return value;
}
function auditArtifact(artifactRoot, manifestPath) {
  const root = path.resolve(artifactRoot);
  const policyFile = path.resolve(manifestPath);
  if (!fs.existsSync(root) || !fs.statSync(root).isDirectory()) fail('ARTIFACT_DIRECTORY_MISSING');
  if (!fs.existsSync(policyFile) || !fs.statSync(policyFile).isFile()) fail('MEDIA_POLICY_MISSING');
  const policy = JSON.parse(fs.readFileSync(policyFile,'utf8'));
  if (policy.schemaVersion !== 1 || !Number.isSafeInteger(policy.maxMediaBytes) || policy.maxMediaBytes < 1 ||
      !Number.isSafeInteger(policy.maxImageDimension) || policy.maxImageDimension < 1 || !Array.isArray(policy.assets)) {
    fail('MEDIA_POLICY_SCHEMA_INVALID');
  }
  const expected = new Map();
  for (const item of policy.assets) {
    const rel = safeManifestPath(item.path);
    if (expected.has(rel)) fail('DUPLICATE_MEDIA_POLICY_ENTRY: ' + rel);
    if (item.classification !== 'public-preview') fail('NON_PUBLIC_MEDIA_LISTED_FOR_PUBLIC_BUILD: ' + rel);
    if (!/^[a-f0-9]{64}$/.test(item.sha256 || '') || !Number.isSafeInteger(item.bytes) || item.bytes < 0) fail('MEDIA_POLICY_DIGEST_OR_SIZE_INVALID: ' + rel);
    if (!item.rights || !item.rights.source || !item.rights.licenseOrOwnership || !item.rights.approvedBy || !item.rights.approvalReference) {
      fail('MEDIA_RIGHTS_APPROVAL_INCOMPLETE: ' + rel);
    }
    expected.set(rel,item);
  }
  const files = walk(root);
  if (!files.length) fail('ARTIFACT_EMPTY');
  const actualMedia = new Set();
  const fileRows = [];
  for (const file of files) {
    const rel = path.relative(root,file).split(path.sep).join('/');
    const lower = rel.toLowerCase();
    if (FORBIDDEN_PATH.test(lower)) fail('FORBIDDEN_PRIVATE_PATH: ' + rel);
    if (lower.endsWith('.map') || lower.endsWith('.map.gz')) fail('SOURCE_MAP_FILE: ' + rel);
    inspectText(file,rel);
    const bytes = fs.readFileSync(file);
    fileRows.push({ path: rel, bytes: bytes.length, sha256: sha256(bytes) });
    const ext = path.extname(lower);
    if (MEDIA_EXT.has(ext)) {
      actualMedia.add(rel);
      const approved = expected.get(rel);
      if (!approved) fail('UNCLASSIFIED_PUBLIC_MEDIA: ' + rel);
      if (bytes.length !== approved.bytes || sha256(bytes) !== approved.sha256) fail('PUBLIC_MEDIA_DIGEST_OR_SIZE_MISMATCH: ' + rel);
      if (bytes.length > policy.maxMediaBytes) fail('PUBLIC_MEDIA_EXCEEDS_MAX_BYTES: ' + rel);
      const dims = imageDimensions(file,ext);
      if (['.png','.jpg','.jpeg','.webp','.gif'].includes(ext)) {
        if (!dims || !Number.isSafeInteger(dims.width) || !Number.isSafeInteger(dims.height) || dims.width < 1 || dims.height < 1) {
          fail('IMAGE_DIMENSIONS_UNREADABLE: ' + rel);
        }
        if (dims.width !== approved.width || dims.height !== approved.height) fail('PUBLIC_MEDIA_DIMENSIONS_MISMATCH: ' + rel);
        if (Math.max(dims.width,dims.height) > policy.maxImageDimension) fail('PUBLIC_MEDIA_EXCEEDS_MAX_DIMENSION: ' + rel);
      } else {
        if (!Number.isSafeInteger(approved.width) || !Number.isSafeInteger(approved.height) || !approved.inspectionEvidence) {
          fail('MEDIA_INSPECTION_EVIDENCE_MISSING: ' + rel);
        }
        if (Math.max(approved.width,approved.height) > policy.maxImageDimension) fail('PUBLIC_MEDIA_EXCEEDS_MAX_DIMENSION: ' + rel);
      }
    }
  }
  for (const rel of expected.keys()) if (!actualMedia.has(rel)) fail('MANIFEST_MEDIA_NOT_FOUND: ' + rel);
  const canonical = fileRows.map(row => row.path + '\0' + row.sha256 + '\0' + row.bytes + '\n').join('');
  const digest = sha256(Buffer.from(canonical,'utf8'));
  const result = { status: 'PASS', files: fileRows.length, media: actualMedia.size, sha256: digest, inventory: fileRows };
  const summary = [
    '### Museum Glass artifact audit: PASS',
    '',
    '- Files inspected: ' + result.files,
    '- Public media assets approved and verified: ' + result.media,
    '- Artifact inventory SHA-256: `' + result.sha256 + '`',
    '- Source maps, source-map references, known secret patterns, client console output, and unclassified media: none detected.'
  ].join('\n') + '\n';
  if (process.env.GITHUB_STEP_SUMMARY) fs.appendFileSync(process.env.GITHUB_STEP_SUMMARY,summary);
  if (process.env.GITHUB_OUTPUT) fs.appendFileSync(process.env.GITHUB_OUTPUT,'artifact-sha256=' + result.sha256 + '\n');
  return result;
}

if (process.argv[1] && path.resolve(process.argv[1]) === moduleFile) {
  try {
    if (process.argv.length !== 4) fail('USAGE: node museum-glass-artifact-audit.mjs <artifact-directory> <media-policy-json>');
    const result = auditArtifact(process.argv[2],process.argv[3]);
    process.stdout.write(JSON.stringify({status:result.status,files:result.files,media:result.media,sha256:result.sha256})+'\n');
  } catch (error) {
    const message = String(error && error.message || 'AUDIT_FAILED');
    process.stderr.write('MUSEUM_GLASS_AUDIT_FAIL: ' + message.replace(/[\r\n]/g,' ') + '\n');
    process.exitCode = 1;
  }
}
export { auditArtifact };
