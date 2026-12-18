# Indral Phase 1 — Connectivity and ingestion integrity (Codegrinder v2)

version: 2
roadmap-revision: P1-r1
base-branch: main
command-timeout-seconds: 3600
merge-mode: auto
required-checks:
- indral-ci

<!--
Scope and exit requirements: ../ROADMAP.md, ../CORE_ACCEPTANCE.md, ../../architecture/CONNECTIVITY.md,
../../architecture/OPERATIONAL_DATA_INTEGRITY.md, ../../architecture/REFERENCE_SCENARIOS.md and ../../architecture/TEMPORAL_MODEL.md.
Learning: ../../learning/RESOURCES.md and ../../learning/OT_SECURITY.md.
Run after the planning/bootstrap PR is merged. See ../../development/CODEGRINDER.md for operator prerequisites and checks.
This is the execution contract; per-PR implementation plans refine interfaces, tests and migration details.
All PRs start pending. Changes to the execution contract follow Codegrinder's roadmap amendment procedure.
-->

## P1-01: Python project and repeatable development baseline

### Status
pending

### Goal
Establish the first executable Indral package. Use Python 3.12, uv with a committed lockfile, a src/indral layout, pytest and Ruff. Keep the existing indral-ci check name and repository planning check. This slice creates development tooling and an offline package smoke path; it introduces no industrial adapter or database.

### Dependencies
- none

### Acceptance
- Clean checkout installs from uv.lock and imports the package; a documented smoke test runs without device/network/database dependencies.
- Extend scripts/check.sh and the existing indral-ci job to run the planning check, lockfile consistency, Ruff and pytest unit checks. Unsuccessful tests fail CI; no path filters or conditional success bypass for relevant PRs.
- Document bootstrap and commands for Linux local development; generated environments, Python caches and local secrets are ignored while grind.toml and .codegrinder remain versioned.
- Tests demonstrate the smoke path and a regression failure. Do not start Phase 2 application/UI implementation.

### Allowed Paths
- src/indral/**
- tests/**
- docs/development/**
- docs/architecture/**
- pyproject.toml
- uv.lock
- .github/workflows/ci.yml
- scripts/check.sh
- scripts/check-integration.sh
- scripts/**
- README.md
- docs/README.md
- .gitignore

### Checks
- bash scripts/check.sh
- git diff --check

## P1-02: Source registry, evidence and versioned intake contracts

### Status
pending

### Goal
Implement a domain-independent, typed source registry and common evidence/observation/validation model. Follow the boundaries in docs/architecture/OPERATIONAL_DATA_INTEGRITY.md, CONNECTIVITY.md and TEMPORAL_MODEL.md. Define reusable intake and adapter-facing APIs, including authority declarations scoped to fact/entity/context; defer actual cross-source reconciliation until Phase 3.

### Dependencies
- P1-01

### Acceptance
- Canonical source/asset/signal identity is stable and distinct from native endpoint/point/record IDs; two sources with the same labels cannot collide.
- Versioned source mappings, authority declarations and intake contracts define expected fields, types, unit/time rules and quality constraints; document native vs normalized values, source/received/recorded times, absence, uncertainty and version references.
- Pure validation/normalization tests cover valid input, malformed and unknown schema, incompatible units, missing fields/times, unacceptable ranges, source bad quality, revised contracts and unchanged evidence. Return explicit outcome/reason without silently coercing or inventing missing data.
- Specify stable delivery identity versus distinct repeated samples, including evidence and limits when native delivery IDs are unavailable. Define the interfaces and typed errors consumed by P1-03. No persisted historian, MES, BAS or fleet rules.

### Allowed Paths
- src/indral/**
- tests/**
- docs/development/**
- docs/architecture/**
- pyproject.toml
- uv.lock

### Checks
- bash scripts/check.sh
- git diff --check

## P1-03: PostgreSQL durable evidence, validation and quarantine

### Status
pending

### Goal
Implement the minimal PostgreSQL persistence required for reliable Phase 1 intake, using explicit migrations. Persist source/configuration versions, received evidence or durable payload reference, validation outcome, accepted observations, quarantine and idempotency metadata through documented transaction boundaries. The full historian and store-and-forward/recovery layer belong to Phase 2.

### Dependencies
- P1-02

### Acceptance
- Use real isolated PostgreSQL with a clean migration and restart test; no alternative in-memory store may qualify the durable path. Document native PostgreSQL prerequisites (initdb, pg_ctl and client tools); scripts own temporary clusters and cleanup, never touch a user/production database.
- All accepted/rejected outcomes link evidence, native and canonical identities and applicable versions. Invalid data cannot enter accepted observation queries. Quarantine stores reasons and references, with auditable explicit reprocessing and prior outcomes preserved.
- Transactional tests cover committed replay/retry, duplicate delivery keys including concurrent attempts, genuine identical-value samples, conflicting payload for an existing key, partial failure, restart and rollback. Unknown or incomplete source coverage is visible; do not promise exactly-once transport.
- Introduce scripts/check-integration.sh as a host-only mandatory gate performing all real integration cases; in indral-ci install supported PostgreSQL binaries, execute that same gate and fail on missing/unexecuted cases. Unit checks remain independently runnable.
- Document retained original data, credential redaction, quarantine access/retention and actual captured/committed timestamps. Preserve original evidence and correction lineage.

### Allowed Paths
- src/indral/**
- tests/**
- docs/development/**
- docs/architecture/**
- pyproject.toml
- uv.lock
- .github/workflows/ci.yml
- scripts/check.sh
- scripts/check-integration.sh
- scripts/**
- migrations/**
- docs/roadmap/CORE_ACCEPTANCE.md

### Checks
- bash scripts/check.sh
- host-only: bash scripts/check-integration.sh
- git diff --check

## P1-04: Deterministic capture, replay and common adapter lifecycle

### Status
pending

### Goal
Deliver a shared supervised read-only adapter contract and a domain-neutral capture/replay harness using the real intake path. Implement a synthetic source, controlled clock/ordering and isolated replay runs before adding network protocols.

### Dependencies
- P1-03

### Acceptance
- Adapter lifecycle covers configure/validate/connect/intake/pause/retry/stop, actual capabilities, structured diagnostics, bounded retry, and explicit read-only enforcement. Keep write/actuation APIs out of Core.
- Reusable captured dataset identifies source/delivery/order/time provenance and config/contract versions. Same input, clock and versions produce equivalent normalized output, rejection and duplicate dispositions; compare semantic results rather than incidental run IDs.
- Exercise missing source time, malformed values, repeated delivery, distinct repeated samples, schema drift, disconnect and delayed evidence against real PostgreSQL. Replay is isolated from live history and outbound notification/control endpoints.
- Persist and expose run evidence, coverage gaps, validation outcomes and clean termination. All fixtures use deterministic inputs, local resources and bounded waits.

### Allowed Paths
- src/indral/**
- tests/**
- docs/development/**
- docs/architecture/**
- pyproject.toml
- uv.lock
- migrations/**
- fixtures/**
- scripts/check-integration.sh

### Checks
- bash scripts/check.sh
- host-only: bash scripts/check-integration.sh
- git diff --check

## P1-05: Modbus TCP read-only vertical slice

### Status
pending

### Goal
Implement the first real protocol adapter (Modbus TCP) and deterministic local server fixture through the common registry, adapter lifecycle, intake, PostgreSQL evidence and replay contracts. Select and lock a maintained Python library based on actual behavior; document protocol scope.

### Dependencies
- P1-04

### Acceptance
- Real local Modbus TCP server/client exercise configured register and coil reads, poll/decode, native unit/register identity, declared type/byte ordering and optional unit mapping, source timestamp absence and quality/error fidelity.
- Capture and replay the received dataset with the same validation outcomes. Real tests cover malformed/exception response as supported, unavailable endpoint, disconnect/reconnect, duplicate labels, unknown time and correct distinct sample identity.
- Only configured read operations are exposed. No control, writes or serial RTU support. Tests verify allowed operation capabilities and prohibited write paths without touching real equipment.
- Record fixture setup and resource cleanup and expose diagnostic state; unit tests plus real protocol and PostgreSQL integration coverage remain mandatory.

### Allowed Paths
- src/indral/**
- tests/**
- docs/development/**
- docs/architecture/**
- pyproject.toml
- uv.lock
- fixtures/**
- scripts/check-integration.sh
- .github/workflows/ci.yml

### Checks
- bash scripts/check.sh
- host-only: bash scripts/check-integration.sh
- git diff --check

## P1-06: OPC UA read and subscription vertical slice

### Status
pending

### Goal
Add OPC UA to the same shared ingestion path against an isolated real local OPC UA server. Evaluate maintained Python library compatibility and the supported security modes in detailed planning; support native metadata and certificate/credential handling without weakening production access expectations.

### Dependencies
- P1-05

### Acceptance
- Real browse, read and subscription deliver typed values preserving NodeId/namespace identity, native status and source/server timestamps when present. Explicit unknowns remain unknown.
- Exercise subscription disconnect/reconnect, malformed input, missing timestamp, bad source quality and rejection/diagnostic paths; actual supported modes and capabilities are documented.
- Test read-only client behavior (no device method execution or write API), safe configured endpoint trust/security, and rejection of invalid configured trust or credentials where supported by the fixture; secrets are not logged.
- Common durable intake, capture/replay and idempotency tests pass without protocol-specific Core fact semantics.

### Allowed Paths
- src/indral/**
- tests/**
- docs/development/**
- docs/architecture/**
- pyproject.toml
- uv.lock
- fixtures/**
- scripts/check-integration.sh
- .github/workflows/ci.yml

### Checks
- bash scripts/check.sh
- host-only: bash scripts/check-integration.sh
- git diff --check

## P1-07: MQTT subscription vertical slice

### Status
pending

### Goal
Add MQTT broker/topic ingestion using a real local broker and explicit, versioned application payload contracts. Maintain common identity, evidence, quality, validation and replay semantics.

### Dependencies
- P1-06

### Acceptance
- Local broker and client test subscribed measurements/events, origin broker/topic, configured payload mapping, QoS/retained flags and declared timestamps; do not infer missing times or uniform ordering.
- Exercise reconnect/session behavior, redelivery and retained-message handling; distinguish transport retries from new equal-valued events. Malformed or changed payloads are quarantined with diagnostic evidence.
- Enforce no command publication/management API. Use isolated test broker credentials and document authentication/TLS support and limitations; no secrets in diagnostics.
- Capture/replay equivalent results through PostgreSQL; add broker provisioning and deterministic teardown to integration gate and CI with no publicly writable broker.

### Allowed Paths
- src/indral/**
- tests/**
- docs/development/**
- docs/architecture/**
- pyproject.toml
- uv.lock
- .github/workflows/ci.yml
- scripts/check.sh
- scripts/check-integration.sh
- scripts/**
- fixtures/**

### Checks
- bash scripts/check.sh
- host-only: bash scripts/check-integration.sh
- git diff --check

## P1-08: BACnet/IP read and discovery vertical slice

### Status
pending

### Goal
Add BACnet/IP device/object/property access using an isolated real protocol fixture. Support known-device access and bounded discovery in the supported topology; add COV subscriptions where the fixture/library supports them. Keep Core free of HVAC/building vocabulary.

### Dependencies
- P1-07

### Acceptance
- Local BACnet/IP device exercises configured analog/binary property reads, native device/object/property identity, quality/status and source timestamp behavior; discovery and known-device fallback tested in a suitable local topology.
- COV is exercised when supported; expose tested capability and explicit unsupported status when unavailable. Never manufacture trends or completeness claims. Test timeouts, malformed/invalid values, reconnect and duplicate names.
- Reads and bounded discovery only; no WriteProperty, building control, MS/TP, BACnet/SC or network management scope. Never discover production networks from test fixtures.
- All four protocol fixtures now persist into common registry/intake/evidence and support deterministic capture/replay and diagnostic health. Real local integration tests and cleanup are mandatory.

### Allowed Paths
- src/indral/**
- tests/**
- docs/development/**
- docs/architecture/**
- pyproject.toml
- uv.lock
- fixtures/**
- scripts/check-integration.sh
- .github/workflows/ci.yml

### Checks
- bash scripts/check.sh
- host-only: bash scripts/check-integration.sh
- git diff --check

## P1-09: Validated CSV and Excel fallback acquisition

### Status
pending

### Goal
Add bounded generic read-side CSV and Excel (.xlsx) ingestion with explicit file/source identity, versioned parsing contracts, traceable native file/sheet/row references and auditable reprocessing. Preserve the original input or durable reference using the same evidence model. File fallback is explicitly identified.

### Dependencies
- P1-08

### Acceptance
- Deterministic local CSV and XLSX fixtures verify expected sheet/header/field/shape, configured type/time/unit/range and row-count expectations where declared; provenance captures file identity/content and contract version.
- Renamed/missing/duplicate field, changed sheet, invalid type/unit, formula/unsupported input policy, truncated/malformed file and invalid row cases cannot silently populate accepted facts. Define bounded parsing/resource limits; don't execute macros or fetch external workbook content.
- Retry of the same import/row delivery is idempotent; distinct legitimate records are retained. Repair contract, replay/reprocess and compare outcomes while keeping original evidence and previous rejection history.
- No vendor-specific ERP/MES file semantics; do not change four required industrial protocols.

### Allowed Paths
- src/indral/**
- tests/**
- docs/development/**
- docs/architecture/**
- pyproject.toml
- uv.lock
- fixtures/**
- migrations/**
- scripts/check-integration.sh

### Checks
- bash scripts/check.sh
- host-only: bash scripts/check-integration.sh
- git diff --check

## P1-10: Read-side historian and SQL acquisition

### Status
pending

### Goal
Add one bounded, configurable generic SQL/historian-query acquisition path, demonstrated against a separate local PostgreSQL source containing historic operational sample data. Prefer safe configured SELECT capability/read-only credentials rather than accepting unrestricted user SQL or making a vendor historian mandatory.

### Dependencies
- P1-09

### Acceptance
- Read from a separately provisioned local test source via an explicit read-only connection and configured bounded query/paging or watermark contract; retain source/query/record identity, time/quality and coverage limits.
- Test schema drift, null/malformed values, repeated/late pages, connection interruption, failed query, stable delivery identity versus distinct records, and explicit missing coverage.
- Source changes are not written by the adapter; read-only restrictions and sanitized diagnostics verified. Source credential and core database credential are isolated.
- Demonstrate accepted and quarantined results and replay with common evidence. Document historian interoperability limitations and where a later vendor-specific integration belongs.

### Allowed Paths
- src/indral/**
- tests/**
- docs/development/**
- docs/architecture/**
- pyproject.toml
- uv.lock
- fixtures/**
- scripts/check-integration.sh

### Checks
- bash scripts/check.sh
- host-only: bash scripts/check-integration.sh
- git diff --check

## P1-11: Read-side REST API acquisition

### Status
pending

### Goal
Add a bounded generic read-only HTTP REST intake path demonstrated against an isolated local deterministic HTTP fixture. Support configured endpoint, credential handling, response schema, paging/limited requests and source metadata; do not introduce domain APIs.

### Dependencies
- P1-10

### Acceptance
- Local HTTP fixture exercises GET acquisition of measurements/events, explicit field/time/unit mappings, paging/record identity and response validation through common intake.
- Exercise changed payload schema, invalid record, repeated page, rate-limit/transient error, timeout/retry limits, and missing coverage; record explicit reasons and avoid unbounded requests or redirects outside configured source boundary.
- No state-changing HTTP methods or arbitrary remote execution; redacted auth and bounded endpoint/network configuration are tested; credentials stay outside version control.
- Evidence, quarantine, read-only diagnostics and deterministic replay pass the same real integration gate.

### Allowed Paths
- src/indral/**
- tests/**
- docs/development/**
- docs/architecture/**
- pyproject.toml
- uv.lock
- fixtures/**
- scripts/check-integration.sh

### Checks
- bash scripts/check.sh
- host-only: bash scripts/check-integration.sh
- git diff --check

## P1-12: Ignition interoperability qualification

### Status
pending

### Goal
Demonstrate a supported read-side Ignition integration using the implemented OPC UA path against one operator-provisioned isolated local Ignition gateway. Preserve optionality: Indral Core must still run and pass normal CI without Ignition. Use vendor-supported configuration and licensing/trial terms selected by the operator; do not provision or contact production equipment.

### Dependencies
- P1-11

### Acceptance
- Document the supported Ignition version, local-only test endpoint/fixture setup, tags/quality/timestamps, read-only credentials/trust, acquisition and teardown. Specify operator prerequisites before the real qualification runs, including the test endpoint and known node ID/value and secure credential injection.
- Provide a mandatory host-only scripts/qualify-ignition.sh command that exercises a real configured local Ignition gateway over OPC UA, verifies known tag values and native metadata through real PostgreSQL intake, and proves Indral can replay the captured dataset. Unavailable gateway or unmet prerequisites fail visibly; no simulated gateway or skipped case is counted as real qualification.
- Keep the normal indral-ci gate free of proprietary software requirements; test adapter and qualification-script behavior with independent isolation/error cases there. Stage this PR only after the local gateway is ready.
- Document limitations and record actual qualified read path; Ignition-independent startup and all earlier protocol gates continue to pass.

### Allowed Paths
- src/indral/**
- tests/**
- docs/development/**
- docs/architecture/**
- pyproject.toml
- uv.lock
- fixtures/**
- scripts/qualify-ignition.sh
- scripts/check-integration.sh
- docs/roadmap/CORE_ACCEPTANCE.md

### Checks
- bash scripts/check.sh
- host-only: bash scripts/check-integration.sh
- host-only: bash scripts/qualify-ignition.sh
- git diff --check

## P1-13: Phase 1 end-to-end integrity qualification and closeout

### Status
pending

### Goal
Qualify the complete Phase 1 domain-neutral scenario from docs/architecture/REFERENCE_SCENARIOS.md and the Phase 1 exit criteria in docs/roadmap/CORE_ACCEPTANCE.md. Use the merged implementation, no new feature family. Confirm the boundary for Phase 2 historian/events/UI.

### Dependencies
- P1-12

### Acceptance
- Document one repeatable local demonstration covering all four real protocol fixtures, generic file/SQL/REST paths, source registry/authority declarations, validation, quarantine and controlled reprocessing, observed native metadata, gaps, read-only enforcement and replay.
- Automated cross-source independent assertions include stable canonical/native identity, genuine repeated observations vs retried deliveries, unknown timestamp/unit, schema drift, corrupted input, disconnections, late evidence, equivalent deterministic replay and no live side effects. Verify the exact candidate on a real PostgreSQL cluster and local protocol fixtures.
- Repeat the supported real Ignition qualification; absence/invalid credentials do not become a PASS. Normal GitHub CI must remain independent of Ignition but execute all generally reproducible real fixture gates.
- Evidence maps every Phase 1 acceptance item to tests, commands and documented demo outcomes; mark limitations honestly, including supported conditional COV and protocol security modes. Codegrinder records completion only after the exact required gates, review and CI pass.
- Leave Phase 2 historian, long-term operational recovery, alarms/notification management and dashboard; Phase 3 bitemporal reconciliation/graph/time travel; Manufacturing/BAS and AI for their corresponding roadmaps.

### Allowed Paths
- src/indral/**
- tests/**
- docs/development/**
- docs/architecture/**
- pyproject.toml
- uv.lock
- fixtures/**
- scripts/**
- docs/roadmap/CORE_ACCEPTANCE.md
- docs/README.md
- README.md

### Checks
- bash scripts/check.sh
- host-only: bash scripts/check-integration.sh
- host-only: bash scripts/qualify-ignition.sh
- git diff --check
