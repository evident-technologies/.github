# Pull request

## Change and purpose

<!-- State the problem, expected behavior, affected paths, and applicable product/security profile. -->

## Scope, classification, and provenance

<!-- Identify source/base revisions, downstream consumers, public/protected/confidential/secret data,
media classification, client/tenant scope, third-party sources and licenses, and material AI assistance.
Do not paste credentials, private evidence, client records, or agreements. -->

## Verification evidence

<!-- List exact commands, tool versions, actual results, and source revision. For CI include run URL,
job/job ID, runner class, and conclusion. Record PASS / FAIL / HOLD / NOT RUN. Never mark unrun checks
as passed. Attach or link the artifact inventory and digest where a browser-facing artifact is produced. -->

## Museum Glass / Vault review

Complete the checks that apply. Mark a check N/A only with a short reason.

- [ ] **Classification:** affected code, data, endpoints, and media are classified Public / Protected / Confidential / Secret; unknown material is excluded from publication.
- [ ] **Server boundary:** secrets, database operations, authorization, tenant isolation, proprietary algorithms, pricing, licensing, and privileged provider calls execute server-side. No secret or private logic is assumed safe because it is minified or obfuscated.
- [ ] **Browser artifact:** the final generated artifact was inspected; no .map files or sourceMappingURL references, credentials, private keys, protected records, or unapproved internal configuration are present.
- [ ] **Build behavior:** production JavaScript is minified; debug logs and debugger statements are removed where safe; build inputs and tool versions are pinned and reproducible.
- [ ] **Media inventory:** every published image/video is included in the approved public-media manifest with digest, dimensions, byte size, rights/provenance, and approval. High-resolution masters and unapproved media are absent from public output.
- [ ] **Protected media:** originals are stored outside public build output. Authenticated delivery authorizes the exact asset and tenant/project, handles expiry/revocation, and uses private cache behavior. Presigned URLs, if used, are short-lived bearer credentials.
- [ ] **ProtectedImage:** authenticated views use the approved protected-media route; unauthenticated views use only approved public previews. UI restrictions are treated as deterrence, not access control. N/A reason: ______
- [ ] **Edge protection:** applicable WAF, rate-limit, bot, and hotlink controls are documented and tested; referer/hotlink controls are not used as private-asset authorization.
- [ ] **Runtime qualification:** preview tests cover allowed and denied access, expired/revoked grants, tenant isolation, Worker routes/bindings, error handling, and public asset resolution.
- [ ] **Release admission:** secret scan, dependency/build checks, bundle/media audit, runtime qualification, and required independent approval passed. The deployed artifact is the exact verified artifact digest; no rebuild occurs in deployment.
- [ ] **Post-deployment and recovery:** serving commit/artifact, public behavior, protected denial/allow behavior, provider receipt, and rollback target were verified and recorded.

## Risk and recovery

<!-- Describe privacy/security/safety implications, compatibility, migration and rollback steps, and
any separate operational authorization needed. Vulnerability details belong in the private disclosure
process. -->

## Review checklist

- [ ] The change is within the authorized task and contribution terms; required rights and attribution are documented.
- [ ] Public content contains no private records, credentials, client information, or sensitive infrastructure details.
- [ ] Claims distinguish verified behavior, limitations, development work, and prospective services.
- [ ] Tests and link/asset checks match the changed scope; gaps are stated.
- [ ] Governance, security, licensing, evidence-integrity, workflow, or qualification changes are identified for applicable authorized review.

<!-- Passing checks do not authorize merge, release, deployment, permission changes, or broader testing. -->
