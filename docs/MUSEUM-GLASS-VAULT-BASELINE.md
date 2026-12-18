# Museum Glass / Vault Security Baseline

**Status: PROPOSED.** This document does not configure a Cloudflare zone, create an R2 bucket, authorize a release, or certify a live deployment.

## 1. Security invariant

The browser is a presentation and interaction surface, not a trust boundary.

- **Museum Glass** is the deliberately disclosed surface: public HTML, CSS, JavaScript, public data, and approved low-resolution media.
- **Vault** is the protected execution and storage surface: credentials, authorization decisions, private records, database access, proprietary algorithms, pricing rules, internal prompts, original media masters, signing keys, and operational control-plane state.

A value is not protected merely because it is minified, obfuscated, hidden in a source file, fetched after page load, or guarded by a UI component. Anything delivered to a browser can be inspected, copied, replayed, or modified by its recipient.

## 2. Classification before implementation

Every feature, endpoint, data flow, and asset must have an explicit classification.

| Class | Meaning | Browser treatment |
| --- | --- | --- |
| Public | Intentionally disclosed to any visitor | May be delivered after rights and content review |
| Protected | Available only to an authenticated and authorized principal | Deliver only after server-side authorization |
| Confidential | Business, client, personal, legal, or internal information | Keep server-side unless recipient and purpose are authorized |
| Secret | API credentials, signing keys, service tokens, private keys, passwords | Never deliver to browser code, HTML, public configuration, source maps, logs, or static assets |

Unknown classifications fail closed for publication. A public/private build label is not authorization.

## 3. Vault: execution and data boundaries

The server-side boundary owns authentication, authorization, tenant/project isolation, revocation, database queries, privileged mutations, service-role credentials, pricing and quote calculations, licensing enforcement, entitlements, proprietary business rules, API credentials, signing keys, webhook verification, provider integrations, private prompts, internal workflow definitions, evidence records, and security telemetry.

The browser submits bounded inputs and receives only the minimum response fields needed to render the authorized view. Validate inputs and authorize every request server-side. Do not trust hidden form fields, client-side role checks, route obfuscation, referer headers, or an earlier authorization decision.

Use Cloudflare Worker bindings and encrypted Worker secrets for server-side access. Separate development, preview, and production credentials and resource bindings. Grant each Worker only the bucket, database, and provider permissions it requires. Never place secret values in VITE-prefixed public environment variables, public JSON, service-worker caches, checked-in plaintext Wrangler variables, build arguments, or client-side environment injection.

## 4. Museum Glass: frontend build rules

For production browser bundles:

1. Disable source-map generation and reject every emitted .map file and every sourceMappingURL reference. Keep private debugging maps outside public deployment artifacts with restricted access and retention.
2. Minify production JavaScript. Remove debug logging and debugger statements where safe. Do not treat obfuscation as a confidentiality control.
3. Scan generated HTML, JavaScript, CSS, JSON, manifests, and static assets for credentials, private keys, internal-only endpoints, protected data, and known secret patterns. Pattern scanners are bounded evidence, not proof that no secret exists.
4. Inspect the final artifact, not only source files. Produce a file inventory and SHA-256 digest. Deployment must use the exact audited artifact, never a second independent build.
5. Keep server source, tests, configuration, lockfiles, internal documentation, source maps, local environment files, and operational receipts outside the published file inventory.

Internal endpoint names are not necessarily secrets, but may expose unnecessary attack surface. Public API routes still require explicit access controls, input validation, abuse limits, and safe error handling.

## 5. Media: original, derivative, and public preview

Treat media as three asset classes:

- **Master/original:** camera originals, full-resolution photography, raw video, working files, layered design files, and source media. Store outside the static public directory, in a private R2 bucket or equivalent protected store.
- **Protected derivative:** a resized or watermarked version that still requires authentication or a specific access grant. Serve through an authenticated backend route.
- **Public preview:** a compressed, deliberately low-resolution derivative approved for public disclosure and recorded in a versioned asset manifest with path, SHA-256, dimensions, size, rights/provenance, and owner approval.

A protected asset request authenticates the requester, authorizes the exact asset and tenant/project relationship, and rechecks revocation before delivery. Prefer a same-origin Worker route that streams from a private R2 binding when per-request authorization is required. If presigned object URLs are used, treat them as bearer credentials: keep expiry short, scope them to one object and method, and never log or expose them to third parties. Apply private/no-store caching to sensitive responses unless an independently reviewed cache design says otherwise.

Apply required dynamic watermarks server-side to the delivered derivative. A client-side overlay is not a watermark protection mechanism.

A ProtectedImage component may standardize UI, avoid accidental drag, and discourage casual context-menu actions. It cannot prevent screenshots, developer-tools access, browser caching, extensions, or saving bytes already delivered. It is not an authorization mechanism. Unauthenticated views reference only approved public previews, never a master or protected derivative URL.

## 6. Edge and request protection

Apply controls by route and asset class after compatibility review:

- WAF managed and custom rules for relevant attack patterns and restricted routes;
- rate limits for login, intake, search, image transforms, download, and write endpoints;
- bot controls appropriate to the product and its accessibility/legitimate automation requirements;
- hotlink controls for public media where useful.

Hotlink protection is a bandwidth/embedding deterrent, not authorization: referer headers can be absent or forged, and hotlink rules do not prevent scraping or direct access. Private assets require server authorization regardless of hotlink settings. Document rule IDs, scope, action, exceptions, owner, and false-positive tests.

## 7. Required release gates

A browser-facing release is not admitted until applicable checks produce inspectable evidence:

1. **Source and dependency admission:** committed lockfile for the full dependency graph, pinned build/runtime/deployment tools, reviewed registries, secret scan, dependency review, and least-privilege CI permissions.
2. **Build qualification:** one clean production build; tests and static analysis; minification; no source maps; no forbidden secret markers; no unclassified media or prohibited private files in output.
3. **Artifact seal:** deterministic file inventory, per-file hashes, total artifact SHA-256, source commit, lockfile digest, toolchain identity, policy version, and build mode.
4. **Runtime qualification:** isolated preview proves Worker execution, routes, bindings, environment separation, static asset behavior, authentication and denial paths, tenant isolation, expired/revoked access, and safe error handling. Use synthetic data and preview-only credentials.
5. **Independent release admission:** mandatory CI checks and artifact verification pass; required human reviewer is independent of the change author where practicable; production credentials are available only to the protected deploy job.
6. **Exact-artifact deployment:** deployment downloads and re-verifies the sealed build; it does not rebuild. No deploy on missing/mismatched digest, scanner findings, skipped mandatory tests, unavailable runtime evidence, or absent approval.
7. **Post-deploy verification and recovery:** verify deployed commit and expected public behavior, test protected denial and authorization paths without exposing real data, record provider receipt, and retain a documented tested rollback target.

A green source scan alone does not establish that a production bundle is safe. A green build alone does not authorize deployment. A successful deployment command alone does not prove the intended bytes are serving.

## 8. Application of this policy

The shared organization repository defines reusable defaults and review language. Each product repository owns its source, classification manifest, build output, environment, deployment workflow, runtime qualification, release record, and rollback. Shared checks must be adopted by explicit, reviewed callers; adding a reusable workflow does not activate it in every repository.

Use profiles appropriate to the repository:

- web application/static site: bundle and public-media audit;
- Worker/API: binding, secret, route, authorization, and runtime tests;
- native desktop/mobile application: package/signing/update-channel audit, not a static-site checklist;
- library/SDK/compiler: package contents, source maps, secret scan, provenance, and license review;
- governance/evidence repository: confidentiality and access review; do not publish private operational records;
- archived or non-deployable repository: inventory and exposure review, not an invented deployment gate.

Existing product-specific release controls remain authoritative until a reviewed migration explicitly replaces them. Do not weaken or bypass current artifact seals, protected workflow sources, repository admissions, or release approvals.

## 9. Evidence and limitations

Every check records exact repository, commit, artifact digest, policy version, command/tool version, result, and limitations. Use only these result states: **PASS**, **FAIL**, **HOLD**, and **NOT RUN**. A missing result is not a pass. Keep sensitive findings in the authorized private process and redact secret values from CI output.

This baseline is a proposal. It does not prove that a production site has been scanned, that an R2 bucket is private, that Cloudflare WAF/rate-limit rules are active, or that a live deployment is compliant.
