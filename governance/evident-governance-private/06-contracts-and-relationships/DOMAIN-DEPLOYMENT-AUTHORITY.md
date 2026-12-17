# Domain Deployment Authority

Every domain requires one authoritative deployment manifest containing:

- owning organization and repository;
- product or public surface;
- environment and provider;
- build root and immutable artifact;
- pinned deployment workflow;
- runner trust class;
- secret names without secret values;
- health check;
- rollback command or prior-artifact procedure;
- current capability classification.

No domain is production-ready merely because DNS, a repository or a workflow
exists. Provider, workflow, health and rollback fields must be verified before
deployment authorization.
