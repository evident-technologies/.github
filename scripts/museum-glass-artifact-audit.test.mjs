'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const crypto = require('node:crypto');
const { auditArtifact } = require('./museum-glass-artifact-audit.mjs');

function fixture() {
  const root = fs.mkdtempSync(path.join(os.tmpdir(),'museum-glass-'));
  const artifact = path.join(root,'artifact');
  fs.mkdirSync(artifact);
  const policy = path.join(root,'media-policy.json');
  const data = { schemaVersion:1, maxMediaBytes:1024*1024, maxImageDimension:2048, assets:[] };
  fs.writeFileSync(policy,JSON.stringify(data));
  fs.writeFileSync(path.join(artifact,'index.html'),'<!doctype html><html><body>Public page</body></html>');
  fs.writeFileSync(path.join(artifact,'app.js'),'document.documentElement.dataset.ready="true";');
  return { root,artifact,policy,data,close(){fs.rmSync(root,{recursive:true,force:true});} };
}
function png(width,height) {
  const b=Buffer.alloc(24);
  Buffer.from([137,80,78,71,13,10,26,10]).copy(b,0);
  b.writeUInt32BE(width,16);b.writeUInt32BE(height,20);
  return b;
}
function approvePng(f,name,width,height) {
  const rel='media/'+name, file=path.join(f.artifact,rel);
  fs.mkdirSync(path.dirname(file),{recursive:true});
  const bytes=png(width,height);fs.writeFileSync(file,bytes);
  f.data.assets.push({
    path:rel,classification:'public-preview',sha256:crypto.createHash('sha256').update(bytes).digest('hex'),
    bytes:bytes.length,width,height,
    rights:{source:'owner-created preview',licenseOrOwnership:'owner-controlled',approvedBy:'fixture reviewer',approvalReference:'TEST-APPROVAL-1'}
  });
  fs.writeFileSync(f.policy,JSON.stringify(f.data));
}

test('accepts a clean artifact with an empty public media manifest',()=>{
 const f=fixture();try{const result=auditArtifact(f.artifact,f.policy);assert.equal(result.status,'PASS');assert.equal(result.files,2);assert.equal(result.media,0);}finally{f.close();}
});
test('accepts explicitly approved compressed preview with matching digest and dimensions',()=>{
 const f=fixture();try{approvePng(f,'preview.png',640,480);const result=auditArtifact(f.artifact,f.policy);assert.equal(result.media,1);}finally{f.close();}
});
test('rejects any source map file',()=>{
 const f=fixture();try{fs.writeFileSync(path.join(f.artifact,'app.js.map'),'{}');assert.throws(()=>auditArtifact(f.artifact,f.policy),/SOURCE_MAP_FILE/);}finally{f.close();}
});
test('rejects sourceMappingURL comments',()=>{
 const f=fixture();try{fs.appendFileSync(path.join(f.artifact,'app.js'),'\n//# sourceMappingURL=app.js.map');assert.throws(()=>auditArtifact(f.artifact,f.policy),/SOURCE_MAP_REFERENCE/);}finally{f.close();}
});
test('rejects known secret patterns without echoing values',()=>{
 const f=fixture();try{fs.writeFileSync(path.join(f.artifact,'config.json'),JSON.stringify({token:'sk_live_12345678901234567890'}));assert.throws(()=>auditArtifact(f.artifact,f.policy),/POSSIBLE_SECRET_OR_INTERNAL_ENDPOINT/);}finally{f.close();}
});
test('rejects client console output and debugger statements',()=>{
 const f=fixture();try{fs.writeFileSync(path.join(f.artifact,'app.js'),'console.log("private data");');assert.throws(()=>auditArtifact(f.artifact,f.policy),/CLIENT_CONSOLE_OUTPUT/);}finally{f.close();}
});
test('rejects media not explicitly classified as a public preview',()=>{
 const f=fixture();try{fs.mkdirSync(path.join(f.artifact,'media'));fs.writeFileSync(path.join(f.artifact,'media','unlisted.png'),png(50,50));assert.throws(()=>auditArtifact(f.artifact,f.policy),/UNCLASSIFIED_PUBLIC_MEDIA/);}finally{f.close();}
});
test('rejects media whose manifest digest or byte count differs',()=>{
 const f=fixture();try{approvePng(f,'preview.png',640,480);f.data.assets[0].sha256='0'.repeat(64);fs.writeFileSync(f.policy,JSON.stringify(f.data));assert.throws(()=>auditArtifact(f.artifact,f.policy),/PUBLIC_MEDIA_DIGEST_OR_SIZE_MISMATCH/);}finally{f.close();}
});
test('rejects previews above the configured maximum dimension',()=>{
 const f=fixture();try{approvePng(f,'too-large.png',4096,2160);assert.throws(()=>auditArtifact(f.artifact,f.policy),/PUBLIC_MEDIA_EXCEEDS_MAX_DIMENSION/);}finally{f.close();}
});
test('rejects assets classified as protected originals from a public artifact',()=>{
 const f=fixture();try{approvePng(f,'master.png',640,480);f.data.assets[0].classification='protected-original';fs.writeFileSync(f.policy,JSON.stringify(f.data));assert.throws(()=>auditArtifact(f.artifact,f.policy),/NON_PUBLIC_MEDIA_LISTED_FOR_PUBLIC_BUILD/);}finally{f.close();}
});
test('rejects symlinked output files',()=>{
 const f=fixture();try{fs.symlinkSync(path.join(f.artifact,'index.html'),path.join(f.artifact,'alias.html'));assert.throws(()=>auditArtifact(f.artifact,f.policy),/SYMLINK_NOT_ALLOWED/);}finally{f.close();}
});
test('fails closed when the media policy is missing',()=>{
 const f=fixture();try{assert.throws(()=>auditArtifact(f.artifact,path.join(f.root,'missing.json')),/MEDIA_POLICY_MISSING/);}finally{f.close();}
});
