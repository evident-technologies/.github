# Wave 0 Shared Package Ownership Contract

## Platform-owned package classes

Examples of permitted responsibility:

- evidence identity contracts;
- provenance records;
- integrity manifests;
- custody-aware events;
- deterministic serialization;
- evidence export contracts;
- claim-state vocabulary.

Required protections:

- deterministic tests;
- synthetic fixtures;
- backward-compatibility declarations;
- no web-presentation assumptions;
- no deployment credentials.

## Foundry-owned package classes

Examples of permitted responsibility:

- design tokens;
- accessible components;
- content schemas;
- route metadata;
- site templates;
- capability-language validation;
- public-asset manifests;
- preview adapters.

Required protections:

- explicit package API;
- accessibility testing;
- visual regression strategy;
- semantic versioning;
- consumer documentation;
- no private evidence dependency.

## Ops-owned package classes

Examples of permitted responsibility:

- reusable workflow implementations;
- runner bootstrap tooling;
- deployment adapters;
- observability helpers;
- backup verification;
- release manifests;
- rollback commands.

Required protections:

- trust-level classification;
- least-privilege permissions;
- environment separation;
- no embedded secrets;
- dry-run or inspection mode where practical;
- rollback documentation.

## Governance-owned contract classes

Examples of permitted responsibility:

- repository registry schema;
- product identity schema;
- ownership schema;
- approval schema;
- intercompany bridge schema;
- capability-truth classifications;
- migration and archive records.

These are governance contracts, not runtime libraries unless separately
approved and designed.

## Required package metadata

Every reusable package must declare:

- package owner;
- source repository;
- consumers;
- stability level;
- public or private classification;
- semantic version;
- compatibility policy;
- test command;
- release process;
- rollback process;
- deprecation process;
- data classifications it may process;
- prohibited data classifications.

## External consumers

Tillerstead LLC, Evident Signal and client repositories consume packages through:

- versioned releases;
- pinned commit references;
- documented compatibility;
- explicit service authority;
- independent deployment approval.

They must not depend on unpublished files inside another repository's worktree.
