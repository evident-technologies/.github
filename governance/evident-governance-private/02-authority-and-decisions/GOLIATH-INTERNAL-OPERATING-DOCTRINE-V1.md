# EVIDENT GOLIATH INTERNAL OPERATING DOCTRINE — V1

**Owner:** Evident Technologies LLC
**Classification:** PRIVATE / INTERNAL / PROPRIETARY
**Status:** FOUNDER-LOCKED INTERNAL MECHANICS
**Public release:** NOT AUTHORIZED
**Purpose:** Internal architecture, engineering-control, execution, review, release, and recovery doctrine.
**Important boundary:** This document is an internal design and operating doctrine. It does not by itself modify repository governance, production authorization, infrastructure, access controls, or release state. Those remain subject to their applicable authority files and approval gates.

---

## 1. LESSONS FROM GOLIATH → EVIDENT SYSTEMS DOCTRINE

> **"Submit to great Spirit"**
> → purpose outranks the machine

> **"Trust your standing"**
> → establish current state before moving

> **"Burrow"**
> → private / fail-closed by default

> **"Wait for fish to come to you"**
> → don't manufacture events or conclusions;
> respond when evidence/conditions actually exist

> **"Stance gives perception ... not full truth of being"**
> → observation ≠ inference ≠ conclusion

> **"secure structure protects the whole"**
> → boundaries and contracts protect the platform

> **"one brain / eight legs"**
> → one authority spine, many bounded executors

---

## 2. GOLIATH CORE — INTERNAL OPERATING TOPOLOGY

```text
                         HUMAN / FOUNDER
                              │
                              ▼
                        GOLIATH CORE
               mission • authority • policy
                              │
       ┌──────────────┬───────┼───────┬──────────────┐
       ▼              ▼       ▼       ▼              ▼

     RECON           BRAVO   CHARLIE  RELEASE       RECOVERY
   observation       BUILD   CHALLENGE PROMOTE      CONTAIN

   inspect           mutate   attack   stage/push   rollback
   discover          one      assumptions deploy    isolate
   inventory         writer   verify    only with   restore
   measure                    candidate authority
```

---

## 3. ROLE DOCTRINE

### RECON

RECON has broad visibility and virtually no mutation authority.

Its job is to establish reality before action. It inventories repositories, state, dependencies, live configuration, test failures, topology, security findings, contradictions, and unresolved uncertainty.

**Primary law:** inspect first.

RECON may:
- inspect;
- discover;
- inventory;
- measure;
- compare;
- identify drift;
- report contradictions;
- produce read-only receipts.

RECON should not silently mutate the system it is observing.

---

### BRAVO-1

BRAVO-1 is the bounded construction element.

**One bounded objective. One writer. One owned path set.**

It may edit and test within its jurisdiction, but construction authority does not automatically imply institutional publication authority.

BRAVO-1 may:
- mutate explicitly owned source paths;
- implement the bounded objective;
- run local verification;
- create candidate artifacts;
- prepare an exact delta for review.

BRAVO-1 does **not** automatically gain authority to:
- stage;
- commit;
- push;
- open or merge a PR;
- migrate;
- deploy;
- publish;
- change production;
- change secrets or institutional authority.

Those remain separate gates.

---

### CHARLIE

CHARLIE is the independent challenger.

Whenever practical, CHARLIE should not be the same writer that produced the candidate.

Its job is to attempt to falsify the builder's assumptions and expose weaknesses before consequential reliance.

CHARLIE may:
- run adversarial tests;
- compare requirements against output;
- search for authorization bypasses;
- inspect provenance;
- test negative cases;
- identify contradictory states;
- challenge optimistic interpretations;
- verify whether the candidate actually satisfies its stated contract.

**Primary law:** a candidate does not become trusted merely because its builder says it works.

---

### RELEASE

RELEASE has less creative freedom and greater publication authority.

It receives an exact artifact, commit, or approved change set and answers:

> **Is this exact thing qualified for this exact environment?**

RELEASE should never casually repair source while promoting it.

Its concern is identity, qualification, environment, authorization, and promotion—not invention.

RELEASE may perform only the separately authorized publication or promotion action for an exact approved candidate.

---

### RECOVERY

RECOVERY is the containment and restoration element.

Its responsibilities include:
- backups;
- rollback manifests;
- incident containment;
- quarantine;
- restore verification;
- known-good-state recovery;
- integrity checks after restoration.

RECOVERY should have enough authority to protect the system but not silently redesign it during an incident.

**Primary law:** restore first; redesign later under a separate construction gate.

---

## 4. DELTA

# DELTA = Δ = THE EXACT CHANGE

Delta is not a team designation inside Evident.

It is the bounded, inspectable difference between an established base and a candidate state.

```text
BASE
  │
  ▼
Δ DELTA
  │
  ▼
CANDIDATE
```

A Delta should be identifiable, reviewable, reproducible, and attributable.

A mature Delta record should be capable of binding:

```text
DELTA_ID
base_identity
candidate_identity
changed_paths
contract_changes
tests
risk_class
rollback_or_containment
approvals
artifact_digest
verification_receipts
```

### Delta ownership rule

> **BRAVO-1 owns construction of the Delta until handoff.**

CHARLIE challenges the Delta.

RELEASE promotes only the exact approved Delta.

RECOVERY must be able to contain or reverse the Delta when a rollback path exists.

No role may silently redefine the Delta after approval.

---

## 5. CORE INVARIANTS

1. **Human / Founder purpose remains above the machine.**
2. **Purpose outranks implementation convenience.**
3. **Current state must be established before mutation.**
4. **Private and fail-closed are the default for uncertain boundaries.**
5. **The system must not manufacture facts, events, authority, certainty, or conclusions.**
6. **Observation, inference, interpretation, and conclusion remain distinct.**
7. **Boundaries and contracts protect the whole.**
8. **One authority spine may coordinate many bounded executors.**
9. **One bounded construction lane has one writer.**
10. **Independent challenge precedes consequential promotion when appropriate.**
11. **Construction authority does not imply publication authority.**
12. **Release promotes exact qualified identity, not an evolving worktree.**
13. **Recovery contains and restores; it does not improvise new architecture during an incident.**
14. **Every consequential change should be representable as an exact Delta.**
15. **Receipts should make important actions inspectable after the fact.**

---

## 6. PRIVATE INTERNAL IP BOUNDARY

This doctrine is intended as **Evident-branded private internal mechanics**.

Do not place this document, its internal role semantics, or its private metaphors into:
- public marketing;
- public websites;
- customer-facing documentation;
- demos;
- public repositories;
- public issues or pull requests;
- external presentations;
- third-party prompts or training corpora;

without separate Founder approval and an intentional public-safe derivative.

Public materials may express compatible high-level principles such as:
- inspect before acting;
- human-directed execution;
- bounded authority;
- source-bound conclusions;
- independent verification;
- fail-closed security;
- reproducible and reviewable changes;

without exposing this internal doctrine or its private nomenclature.

---

## 7. RELATIONSHIP TO EXISTING EVIDENT AUTHORITY

This doctrine is subordinate to applicable:
1. repository and institutional governance;
2. approved product doctrine;
3. verified runtime and infrastructure state;
4. explicit current task authorization.

It should guide implementation and terminology where consistent with those authorities.

It must **not** be interpreted as:
- a production authorization;
- a migration approval;
- a deployment approval;
- a secret-management authorization;
- a replacement for repository governance;
- evidence that any described capability is operational.

---

**Founder lock:** Preserve as private Evident internal architecture / operating IP unless explicitly superseded.
