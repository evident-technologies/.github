# Shared-Package Promotion Contract

A shared package must have:

- a product-neutral purpose;
- a named owner;
- at least two verified consumers or a documented platform-wide need;
- semantic versioning;
- deterministic tests;
- an explicit public API;
- a changelog and deprecation path;
- data-classification and security review;
- rollback or version-pinning instructions.

Shared packages must not contain product pricing, private evidence, customer data,
case-specific behavior, undisclosed legal logic or product-specific deployment
credentials.

The Mycelium package is a deterministic build-time dependency graph. It is not a
runtime event bus, CQRS system, secret broker or production authority.
