# Indral Phase 1 — Connectivity and ingestion integrity (Codegrinder v2)

version: 2
roadmap-revision: P1-r3
base-branch: main
command-timeout-seconds: 3600
merge-mode: auto
required-checks:
- indral-ci
- indral-security

<!--
Scope and exit requirements: ../ROADMAP.md, ../CORE_ACCEPTANCE.md, ../../architecture/CONNECTIVITY.md,
../../architecture/OPERATIONAL_DATA_INTEGRITY.md, ../../architecture/REFERENCE_SCENARIOS.md and ../../architecture/TEMPORAL_MODEL.md.
Learning: ../../learning/RESOURCES.md and ../../learning/OT_SECURITY.md.
Run after the planning/bootstrap PR is merged. See ../../development/CODEGRINDER.md for operator prerequisites and checks.
This is the execution contract; per-PR implementation plans refine interfaces, tests and migration details.
All 29 PRs start pending (28 agreed slices plus the dedicated P1-01A security-tooling baseline). This revision decomposes the prior 13 proposed PRs before implementation;
see DECOMPOSITION.md for the scope/acceptance mapping. P1-r3 retains the same 29 slices and makes stored-function-only PostgreSQL persistence mandatory per AGENTS.md and ../../decisions/ADR-0003-stored-function-persistence.md. Changes after execution begins follow Codegrinder's roadmap amendment procedure.
-->

## P1-01: Python project and repeatable development baseline

### Status
pending

### Goal
Establish the first executable Indral package. Use Python 3.12, uv with a committed lockfile, a src/indral layout and the quality tools required by AGENTS.md (Ruff, strict Mypy, pytest and pytest-cov). Keep the existing indral-ci and indral-security check names and repository planning check. This slice creates development tooling and an offline package smoke path only; it introduces no operational application logic, industrial adapter or database. Python security scanning tools are configured in P1-01A before product implementation.

### Dependencies
- none

### Acceptance
- Clean checkout installs from uv.lock and imports the package; a documented smoke test runs without device/network/database dependencies.
- Extend scripts/check.sh and the existing indral-ci job to run planning check, lockfile consistency, Ruff lint/import sorting and formatting checks, strict Mypy on src and tests, and pytest tests/unit with pytest-cov enforcing at least 85% statement coverage across the entire src/indral package. Use the unit-only coverage command in AGENTS.md; integration tests must not satisfy this threshold. Unsuccessful or empty tests fail CI; no quality/check suppression to manufacture a pass. Retain the separate mandatory indral-security job and its real Gitleaks scan.
- Document bootstrap and commands for Linux local development; generated environments, Python caches and local secrets are ignored while grind.toml and .codegrinder remain versioned.
- Tests demonstrate the smoke path and a regression failure; document the separate tests/unit and tests/integration structure and command contracts. No external-boundary integration test required for this offline scaffold; real integration starts with P1-05. Do not start product features or Phase 2 application/UI implementation.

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

## P1-01A: Python security and dependency scanning baseline

### Status
pending

### Goal
Extend the already-required indral-security CI job with the Python security and dependency gates mandated by AGENTS.md, following the relevant engineering model from Agentic Threat Investigator. Keep this tooling-only slice independent of product features. It must merge before P1-02; the existing Gitleaks history scan remains mandatory.

### Dependencies
- P1-01

### Acceptance
- Add locked Python-compatible development tooling and a canonical scripts/check-security.sh command that runs Bandit (static Python analysis), Semgrep (security rules), Safety and pip-audit (dependency vulnerability audits). Pin tool versions and compatible public security rules where supported, document supported invocation/data-feed access and audit the locked project environment. Do not import another repository's vulnerability ignore list or unsupported dependency overrides.
- Extend the stable indral-security job to provision locked dependencies and run all four scans on every PR in parallel with indral-ci; keep Gitleaks full-history secret detection in the same required security job. Each scanner's finding, unavailable required feed/tool, or nonzero exit fails the gate unless an independently documented, narrowly scoped false-positive/accepted-risk exception applies. No blanket suppressions, permissive exit handling, skip paths or unapproved security exemptions.
- Verify the script's command execution and failure propagation deterministically (e.g. isolated tool test doubles for command/error routing), and qualify all real scanners against the candidate on hosted CI. Clearly distinguish test doubles from actual scanner evidence. Normal local quality checks do not require vulnerability-feed access; local security scans are runnable when the configured tools/feeds are available.
- Document security commands, required check names, explicit exception process and safe configuration in the developer guide. No security credentials, production endpoints, or application logic in this tooling slice.

### Allowed Paths
- pyproject.toml
- uv.lock
- .github/workflows/ci.yml
- scripts/check-security.sh
- scripts/check.sh
- scripts/**
- tests/unit/**
- docs/development/**
- security/**

### Checks
- bash scripts/check.sh
- git diff --check

## P1-02: Source registry and canonical identities

### Status
pending

### Goal
Implement the domain-independent typed source registry and versioned identity/authority declarations. Establish stable source, asset and signal IDs separately from native endpoints, points and record locators. The implementation is a pure registry/model slice; persistence and intake follow.

### Dependencies
- P1-01A

### Acceptance
- Stable source/asset/signal identity is distinct from native endpoint, point and record identifiers; equal display labels cannot collide. Configurable mappings preserve source identity, mapping version and native locator.
- Versioned authority declarations identify the fact type, entity/context, source, eligibility and expected freshness/coverage. Preserve prior declaration/mapping versions; no cross-source choice or reconciliation algorithm.
- Unit tests cover multiple sources with identical native names, ambiguous mappings, incompatible or unknown IDs and version changes. Expose typed lookup/validation errors and diagnostic metadata without inventing completeness.
- Document the public registry boundary and invariants; no database schema, protocol code, device control or domain-specific entity types.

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

## P1-03: Received evidence and observation contracts

### Status
pending

### Goal
Define the common typed received-evidence, observation, delivery-identity and validation-outcome interfaces used by all intake paths. Establish immutable provenance and identity semantics before implementing validation or persistence.

### Dependencies
- P1-02

### Acceptance
- Evidence distinguishes original representation or durable reference, source/native and canonical references, received/reported/recorded time, native quality and mapping/contract version. Accepted observation links to evidence; unknown source time, units or quality remain explicit.
- Define distinct delivery identity versus sample/observation identity, including explicit indeterminate identity when a source provides no reliable delivery ID. Equal values alone cannot identify duplicates.
- Tests cover valid and malformed received envelopes, unknown times/units/quality, different sources with equal values, retries versus genuinely new identical samples, and round-trip/reference fidelity. Expose typed outcomes/reasons and preserve original payload/metadata.
- No database, validator implementation, live acquisition, temporal graph or fact reconciliation.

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

## P1-04: Versioned intake validation and normalization

### Status
pending

### Goal
Implement pure validation and normalization against versioned data contracts and source mappings using P1-02/P1-03 interfaces. A rejection is an evidence-linked outcome; no invalid value becomes an accepted observation.

### Dependencies
- P1-03

### Acceptance
- Versioned contracts express expected fields, required/optional values, schema/shape, types, unit/time rules, allowed ranges and source quality constraints. Explicit mapping/transform versions preserve the meaning of original and normalized values.
- Pure unit cases cover conformant data, malformed input, renamed/missing/extra fields according to contract, incompatible units, missing/invalid time, invalid ranges, bad/unknown source quality and revised contracts. Unexpected drift does not silently become a trusted fact.
- Validate explicit unknowns and source time independence. Preserve received evidence unchanged, link outcome and normalized value to applicable versions, and return typed rejection reasons rather than silently coercing or throwing away bad data.
- No durable persistence, source-specific parsing, historian queries, alarms or cross-source resolution.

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

## P1-05: Isolated PostgreSQL integration-test infrastructure

### Status
pending

### Goal
Create a reusable real local PostgreSQL qualification environment, a locked supported client dependency and mandatory test runner. This PR owns test infrastructure and connection qualification only; application tables and migrations follow in P1-06.

### Dependencies
- P1-04

### Acceptance
- Implement scripts/check-integration.sh to create, initialize, start and clean up a private temporary PostgreSQL cluster with documented native initdb, pg_ctl and client prerequisites on a non-root Linux host. It must never use or mutate an operator/production cluster. Use bounded readiness, isolated endpoints, deterministic cleanup, redacted diagnostics and documented supported versions.
- Real tests under tests/integration connect, execute a disposable test transaction and verify rollback, shutdown/restart and data continuity. Non-production setup/diagnostic SQL is maintained in versioned SQL files, not embedded in Python. No application persistence path is introduced. Use the dedicated integration invocation; do not contribute its test coverage to the unit-only gate. Test unavailable or invalid fixture configuration, timeout and failed setup; the script fails on missing or unexecuted required tests and preserves useful diagnostics.
- Extend existing indral-ci to provision supported PostgreSQL binaries and execute the same real gate; keep unit coverage verification independent and preserve its stable check name. The host-only gate is implemented and runnable in this PR.
- Document local setup, test credentials isolation and cleanup behavior. No Indral production schema, durable evidence repository, adapter or historian.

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
- scripts/check.sh
- scripts/**

### Checks
- bash scripts/check.sh
- host-only: bash scripts/check-integration.sh
- git diff --check

## P1-06: Durable evidence and observation persistence

### Status
pending

### Goal
Implement minimal explicit PostgreSQL SQL migrations and typed abstract evidence/intake repository interfaces with concrete PostgreSQL implementations invoking versioned stored functions, as mandated by AGENTS.md and ADR-0003. Use the established registry, evidence and validator contracts. Deliver atomic recording of source/configuration versions, received evidence, validation outcomes and accepted observations in one documented boundary. No live adapter is exposed yet.

### Dependencies
- P1-05

### Acceptance
- Apply migrations and verify normal startup/restart against the real P1-05 cluster. Persist versioned registry/mapping/authority/contract references and original evidence or a durable reference, with actual receiver/commit timestamps, native identities, status, provenance and applicable version links.
- Implement all Indral-owned application read/write SQL in versioned stored functions, with concrete repositories restricted to fixed parameterized function invocations and typed result mapping. Use separate migration and least-privilege runtime roles; grant execution of approved functions and deny direct application-table access to runtime roles. Real tests prove both the repository/function path and runtime-role denial of direct table access.
- Add a mandatory automated persistence-boundary check to scripts/check.sh and therefore indral-ci. Regression tests prove rejection of inline application SQL, ORM/query-builder or direct database access outside the approved production repository invocation boundary. Preserve the check in all later PRs; independent review and real database privilege checks complement it.
- Accepted outcome and normalized observation are committed consistently with the source evidence. Rejected outcome retains original input and diagnostic reasons and cannot enter accepted-observation queries. Preserve history and differentiate recorded/received/reported time.
- Tests exercise accepted and invalid input, original/reference fidelity, missing versions, constrained identity, transaction rollback/partial failure, restart and read-back consistency. Persist an explicit delivery key or indeterminate delivery identity as modeled in P1-03; prevent unsafe silent duplicate writes. Full retry/concurrent idempotency resolution follows in P1-07.
- Document stored-function signatures, repository contracts, runtime/migration role boundaries, guard command, original payload storage, retention/access boundary, secret redaction, transaction success/failure and schema upgrade. No reprocessing workflow, buffering/historian or live connector.

### Allowed Paths
- src/indral/**
- tests/**
- docs/development/**
- docs/architecture/**
- pyproject.toml
- uv.lock
- fixtures/**
- scripts/check-integration.sh
- migrations/**
- scripts/**

### Checks
- bash scripts/check.sh
- host-only: bash scripts/check-integration.sh
- git diff --check

## P1-07: Transactional delivery idempotency and concurrency

### Status
pending

### Goal
Complete the durable receipt/delivery transaction semantics of the existing PostgreSQL intake path. Ensure idempotency is enforced at a real storage boundary without conflating genuinely distinct samples or promising exactly-once transport.

### Dependencies
- P1-06

### Acceptance
- Document the delivery key scope and evidence/payload identity comparison, including how absent or unreliable native identifiers are represented and limits communicated. Retry of a committed known delivery reproduces its recorded outcome without additional accepted observations. A conflicting payload for the same key is visible and cannot silently override prior evidence.
- Real independent/concurrent client tests cover two retries racing on the same delivery key, conflicting payload race, a failure after partial work/rollback, post-commit retry and restart, and distinct equal-valued samples producing separate observations. Include unidentifiable deliveries and coverage limits explicitly.
- Keep original evidence and outcome lineage discoverable; transaction/migration and unit tests verify no untracked or incorrect accepted observation. No assumption of exactly-once protocol delivery or uniform ordering.
- Reuse the typed repository/function boundary and real PostgreSQL gate. Implement database-level idempotency and concurrency invariants in versioned stored functions and constraints, not inline SQL or separate Python persistence logic. No quarantine reprocessing, store-and-forward recovery or live adapters.

### Allowed Paths
- src/indral/**
- tests/**
- docs/development/**
- docs/architecture/**
- pyproject.toml
- uv.lock
- fixtures/**
- scripts/check-integration.sh
- migrations/**

### Checks
- bash scripts/check.sh
- host-only: bash scripts/check-integration.sh
- git diff --check

## P1-08: Quarantine inspection and audited reprocessing

### Status
pending

### Goal
Build the Phase 1 quarantine and bounded reprocessing capability on evidence-linked rejected outcomes. Use a repository-level and local testable command or interface; the operator dashboard remains Phase 2.

### Dependencies
- P1-07

### Acceptance
- Rejected input is discoverable with source/native locator, original evidence or durable reference, applicable contract/mapping version, diagnostic reason and status. Invalid data cannot appear as accepted fact; quarantine access, retention and credential/redaction rules are documented and exercised.
- An explicit reprocessing request with corrected approved version and recorded actor/reason produces a new evidence-linked validation outcome without rewriting or losing the prior rejection; successful results follow P1-07 delivery/idempotency semantics with separately identified reprocessing.
- Real PostgreSQL cases cover missing/invalid evidence, unauthorized/invalid request as applicable to local access boundary, failed reprocessing, repaired contract, repeated/retried reprocessing and restart. Previous accepted/rejected history remains discoverable. No silent fallback/acceptance or implicit live notifications.
- Implement quarantine queries and atomic reprocessing persistence through the typed repository/stored-function path, preserving the same permissions and boundary check. Document a deterministic local inspection/reprocessing demonstration. No production UI, general correction/reconciliation or continuously scheduled recovery.

### Allowed Paths
- src/indral/**
- tests/**
- docs/development/**
- docs/architecture/**
- pyproject.toml
- uv.lock
- fixtures/**
- scripts/check-integration.sh
- migrations/**

### Checks
- bash scripts/check.sh
- host-only: bash scripts/check-integration.sh
- git diff --check

## P1-09: Common read-only adapter lifecycle

### Status
pending

### Goal
Establish the supervised protocol-neutral adapter interface and a synthetic source demonstrating the existing validated durable intake. Concentrate on lifecycle/capabilities, health, diagnostics and read-only boundary; capture/replay and real protocols follow.

### Dependencies
- P1-08

### Acceptance
- Reusable adapter contract covers configure/validate/connect/intake/pause/retry/stop, advertised capabilities, bounded retry/deadlines, diagnostic states and clean termination. Unsupported capabilities are explicit. No device write/actuation interface.
- Deterministic synthetic source demonstrates registry mapping and one end-to-end accepted/rejected outcome through real PostgreSQL; source/native ID, quality and missing timestamps survive. Tests cover invalid config, unreachable/failing simulated operation, pause/retry/stop, explicit unknown/gap reporting and rejection of unsupported operations.
- Source-specific credentials remain external to version control and sanitized from diagnostics. Use controlled clocks and local fixtures; no protocol-specific or domain-specific assumptions in Core.
- Document lifecycle transitions, failure semantics and supported capabilities. No network protocol, capture format or replay execution yet.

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

## P1-10: Deterministic input capture

### Status
pending

### Goal
Implement a reusable versioned capture dataset format and capture operation for received synthetic-source evidence. This slice establishes reproducible input selection and provenance for P1-11; it does not run replay.

### Dependencies
- P1-09

### Acceptance
- Capture a bounded dataset identifying source/delivery and order, reported and received time/quality, original payload or durable reference, contract/mapping/config versions, explicit gaps and controlled clock/seed information. Preserve distinct equal samples, missing/invalid data, delayed arrival and retry identity.
- Real local test captures from the common synthetic intake through PostgreSQL; verifies stable ordering/selection, payload fidelity, metadata, changed contract version, missing source time, malformed input and visible gaps. Capture does not change live history or expose secrets.
- Define readable manifest and validation/error behavior for corrupted, incomplete or incompatible datasets. Document bounded resource/retention behavior and capture command/fixture setup; no live notifications or control side effects.
- No execution of replay, network protocol or historian.

### Allowed Paths
- src/indral/**
- tests/**
- docs/development/**
- docs/architecture/**
- pyproject.toml
- uv.lock
- fixtures/**
- scripts/check-integration.sh
- migrations/**

### Checks
- bash scripts/check.sh
- host-only: bash scripts/check-integration.sh
- git diff --check

## P1-11: Isolated deterministic replay and qualification

### Status
pending

### Goal
Execute captured datasets from P1-10 through the existing validator and durable intake in an explicitly isolated replay context. Provide controlled clock and ordering and qualify equivalent semantic results with the synthetic source before real protocol work.

### Dependencies
- P1-10

### Acceptance
- Replay against explicit captured evidence, recorded contract/mapping versions, order and clock inputs to a separate, identifiable replay run/output. Repeated equivalent runs produce equivalent accepted/rejected/duplicate outcomes and gap metadata independent of incidental run IDs.
- Real PostgreSQL cases include malformed data, missing source time, schema drift, repeated delivery versus separate equal samples, disconnect/gap and delayed evidence. Corrupted/incomplete/unsupported capture fails or reports explicit incompleteness; never invent coverage.
- Assert live evidence/observations remain unchanged, outbound notifications and equipment control are impossible, and run evidence, validation, coverage and cleanup are recorded. Use fixed input/clock, bounded waits and documented reproduction.
- No industrial network adapter, fact reconciliation, operational historian or hypothetical rule engine.

### Allowed Paths
- src/indral/**
- tests/**
- docs/development/**
- docs/architecture/**
- pyproject.toml
- uv.lock
- fixtures/**
- scripts/check-integration.sh
- migrations/**

### Checks
- bash scripts/check.sh
- host-only: bash scripts/check-integration.sh
- git diff --check

## P1-12: Modbus TCP configured reads and decoding

### Status
pending

### Goal
Implement the first real Modbus TCP local fixture and read-only configured register/coil acquisition through the established registry, durable intake and capture/replay path. Select and lock a maintained Python library based on demonstrated behavior; polling/reconnect hardening follows in P1-13.

### Dependencies
- P1-11

### Acceptance
- Real loopback Modbus TCP client/server fixture exercises configured register and coil reads, native unit/register identity, declared value type/byte ordering, optional unit mapping, absent source time, status/quality and accepted or rejected evidence in PostgreSQL.
- Focused tests cover register/coil bounds, decode/unsupported mapping, protocol exception/malformed response where fixture supports it, unreachable endpoint with bounded timeout, duplicate display labels and unknown times. Capture/replay equivalent validation outcomes.
- Only configured read operations exposed; verify no write/control interface and no serial RTU. Document supported functions, safe connection configuration and tested limitations; local fixtures only, no live equipment.
- Add real fixture provisioning and teardown to existing integration gate/CI. No continuous polling or advanced reconnection state machine until P1-13.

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

## P1-13: Modbus TCP polling, reconnect and diagnostics

### Status
pending

### Goal
Extend the proven configured read path with bounded polling lifecycle and failure recovery. Use the existing adapter interface and fixture; do not add new protocol functions.

### Dependencies
- P1-12

### Acceptance
- Real repeated polling exercises configured cadence and bounded lifecycle, quality/error fidelity and distinct samples that report the same value; retries and indeterminate delivery identity are explicit, never inferred from equality.
- Inject disconnect, unavailable endpoint, exception and malformed responses as supported; verify bounded retry/reconnect, health/diagnostic states, cleanup and explicit missing coverage instead of fake measurements.
- Capture/replay the received dataset through existing PostgreSQL evidence/validation; assert equivalent outcomes with original metadata, no write/control and no live notifications. All earlier checks remain mandatory.
- Document timing/availability limitations, supported behavior and deterministic test commands.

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

## P1-14: OPC UA browse and read vertical slice

### Status
pending

### Goal
Add a real local OPC UA server/client fixture with configured endpoint, browse and read through common intake. Select and lock a maintained Python library; implement explicit read-only capabilities and a bounded fixture security profile before subscription and full security qualification.

### Dependencies
- P1-13

### Acceptance
- Real local browse/read exercises typed values, native NodeId and namespace identity, native status and source/server timestamps where provided. Unknown timestamps/quality remain explicit; preserve evidence, mapping/version, accepted/rejected result and capture/replay through PostgreSQL.
- Test configured endpoint availability, invalid node/mapping, malformed/invalid value, missing time or bad status, bounded failures and read-only behavior. No write or device method execution API; supported trust/auth configuration is explicit, invalid/unsupported modes are rejected. Any no-security mode is confined to explicitly configured isolated development fixtures and cannot silently downgrade a secured connection.
- Document selected library and supported browse/read/security capability and limitations; deterministic server fixture, safe teardown and integration gate/CI registration. No subscription or broader certificate/credential qualification until P1-15/P1-16.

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

## P1-15: OPC UA subscriptions and reconnection

### Status
pending

### Goal
Add real local data-change subscriptions using the existing read-only OPC UA adapter, fixture and common lifecycle. Preserve metadata and explicit delivery limitations during reconnect.

### Dependencies
- P1-14

### Acceptance
- Real subscription fixture delivers typed values and NodeId/namespace, source/server timestamps, status/quality and available sequence/identity metadata through durable intake. Separate genuine repeated samples from supported retry/delivery identity without inventing native timestamps or guaranteed completeness.
- Test missing timestamp, bad status, malformed input, disconnect/resubscribe and bounded reconnect/stop, gaps and diagnostic/error outcomes with deterministic fixture timing. Unsupported subscription capability is explicit.
- Capture and replay equivalent received data and validation outcomes; verify idempotency and no device write/method invocation or notification side effects. Preserve the established endpoint security configuration and earlier browse/read tests.
- Document subscription/reconnect support and limitations. Full certificate/credential qualification follows in P1-16.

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

## P1-16: OPC UA authentication, certificates and security qualification

### Status
pending

### Goal
Qualify the supported OPC UA endpoint trust and credential modes of the existing adapter against an isolated real local secured server fixture. Keep scope to read-side integration security, not broad certificate infrastructure.

### Dependencies
- P1-15

### Acceptance
- Document and test at least the supported secured endpoint profile agreed in detailed planning, configured trust/certificates and supported credential mode(s). Prove real browse/read and subscription work with valid configured trust/credentials; credentials and private material remain external and redacted.
- Exercise invalid/untrusted certificate and invalid credentials where the qualified profile uses them, invalid/unsupported configuration, expired/invalid trust as applicable, and no implicit security-mode downgrade. Fail closed with structured diagnostics. Explicitly document unsupported modes; do not claim untested security capability.
- Re-run earlier read, subscription, reconnect, provenance, capture/replay and PostgreSQL tests against applicable profiles. Preserve read-only restrictions, isolated fixtures and zero live notifications. Fixture material and resources are temporary and cleaned up.
- No certificate authority service, production device commissioning, broader OT network deployment or write/control support.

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

## P1-17: MQTT broker subscription and payload intake

### Status
pending

### Goal
Add a real isolated local MQTT broker/client fixture, configured read-only topic subscription and explicit versioned application payload mapping using common intake. Establish basic connection/credential and payload fidelity before extended delivery/session behavior.

### Dependencies
- P1-16

### Acceptance
- Real broker/client tests subscribe to configured measurements/events and preserve broker/topic origin, native flags/quality metadata including available QoS/retained markings, configured payload/version and declared times. Missing timestamps/quality remain unknown. Accepted and malformed/changed payloads flow through evidence and quarantine.
- Test topic/config validity, bad payload/contract drift, unavailable broker and bounded failure; support isolated broker authentication as configured, redact credentials, document supported TLS/auth capability and reject unsupported security configurations. Adapter exposes no command publication or broker-management APIs; fixture publishes solely to supply test inputs.
- Capture/replay equivalent accepted/rejected outcomes through real PostgreSQL. Add supported local broker provisioning, deterministic teardown and CI integration gate; no publicly writable broker.
- Document basic subscription scope and limits. Full session recovery, retained and QoS/redelivery semantics follow in P1-18.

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
- scripts/check.sh
- scripts/**

### Checks
- bash scripts/check.sh
- host-only: bash scripts/check-integration.sh
- git diff --check

## P1-18: MQTT session recovery, QoS and delivery semantics

### Status
pending

### Goal
Extend the existing MQTT subscriber with bounded session recovery and explicit QoS, retained-message and redelivery semantics demonstrated by the real local broker. Treat source delivery identity and coverage honestly.

### Dependencies
- P1-17

### Acceptance
- Real tests exercise the supported QoS/session scenarios, reconnect, redelivery, retained inputs and new equal-valued events. Preserve available transport/topic/payload metadata; distinguish known repeated delivery from genuine sample when evidence allows, and surface indeterminate identity/coverage or ordering limits.
- Inject disconnect/reconnect, unavailable broker, malformed/changed payload and invalid session/configuration; verify bounded lifecycle, gap/health diagnostics, quarantine and clean termination. Do not assume uniform ordering or exactly-once application receipt.
- Compare capture/replay and recorded outcomes through real PostgreSQL, including duplicate-key cases as applicable; retain source times and quality explicitly. Read-only subscription, broker trust/credential handling and no outbound command publication/notifications remain enforced.
- No full broker administration, command/control or domain-specific MQTT schema.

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

## P1-19: BACnet/IP known-device property reads

### Status
pending

### Goal
Add a real isolated BACnet/IP synthetic device and configured known-device object/property reads. Select and lock a maintained supported Python library; establish metadata, read-only capability and evidence before network discovery/COV.

### Dependencies
- P1-18

### Acceptance
- Real local device exercises configured analog/binary property reads, native device/object/property identity, native quality/status and source timestamp behavior. Preserve raw and normalized evidence, mapping and unknown times; prove capture/replay through real PostgreSQL.
- Test invalid config, unknown device/property, invalid/malformed value, bounded timeout/unreachable endpoint, duplicate native/display names and supported error responses. Advertise known-device read capability and explicit unsupported features.
- No WriteProperty, building control, MS/TP, BACnet/SC or network management. Fixtures use an isolated local topology and configured device access; no production network discovery. Register fixture and cleanup with real integration gate/CI.
- Document actual read capability, topology and limitations; discovery and COV follow independently.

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

## P1-20: BACnet/IP bounded discovery and fallback

### Status
pending

### Goal
Add bounded device/object discovery to the existing BACnet/IP read path in a suitable isolated local topology. Keep known-device configuration as the deterministic fallback.

### Dependencies
- P1-19

### Acceptance
- Real local discovery and configured known-device fallback demonstrate device/object identity and bounded discovery scope. Retain discovered native identifiers and explicit limitations; neither discovery nor a failed search proves complete network coverage.
- Exercise bounded timeout, no response, duplicate/native names, unavailable or non-discoverable device and discovery-to-configured-read path. Verify correct failure states, bounded resources, cleanup and native metadata preservation. No production network scanning or arbitrary discovery.
- Prove discovered/known-device acquisition flows through existing evidence, validation and replay. Preserve read-only restrictions, lack of network management and absence of HVAC/building assumptions.
- Document topology, tested discovery and fallback capabilities; no COV subscription or additional protocol families.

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

## P1-21: BACnet/IP COV subscriptions and qualification

### Status
pending

### Goal
Qualify change-of-value (COV) capability of the existing BACnet/IP adapter where the selected library and local fixture support it. Extend read/discovery with bounded subscription lifecycle only for supported capability.

### Dependencies
- P1-20

### Acceptance
- If COV is supported, exercise a real local change notification with configured device/object/property identity, quality/status, timestamp availability and durable intake; test subscription lifecycle, renewal/reconnect or expiry where applicable, bounded timeout/stop and missing coverage. Distinct samples, retry identity and unknown metadata remain explicit.
- If the selected library or synthetic fixture cannot support COV, demonstrate the explicit unsupported capability and actual tested read/discovery fallback, with evidence and documented reason. Do not claim COV qualification or invent completeness/trend behavior.
- Re-run real BACnet/IP known-device, discovery/fallback, evidence, validation, gap/diagnostic and capture/replay tests. Maintain read-only device operations, isolated topology and no write/control or domain-specific behavior.
- Document supported conditional COV status and limitations for Phase 1 closeout. No other BACnet transports or network-management functions.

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

## P1-22: Validated CSV fallback acquisition

### Status
pending

### Goal
Implement bounded generic read-side CSV imports and reusable file/row identity and contract handling. Use versioned parsing contracts and trace native file/row evidence through the existing intake and quarantine model; Excel follows in P1-23.

### Dependencies
- P1-21

### Acceptance
- Deterministic local CSV fixture verifies source/file identity or durable content reference, expected header/field/shape, configured type/unit/time/range and row-count expectations where declared. Trace native row reference, original evidence, applicable parsing/validation contract and fallback origin.
- Test changed/missing/duplicate columns, invalid type/unit, malformed/truncated input and invalid row cases under explicit bounded parser/resource policy. Failed schema or record cannot silently populate accepted facts; preserve rejection reason and quarantine evidence.
- Retry same import/row delivery idempotently; independently valid equal-valued records remain distinct. Repair contract, reprocess/replay and verify prior evidence/rejection history against real PostgreSQL. No vendor-specific ERP/MES semantics.
- Document reusable file identity and parser boundary; no Excel parser, domain schema or external file execution.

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

## P1-23: Validated Excel (.xlsx) fallback acquisition

### Status
pending

### Goal
Add bounded read-side XLSX parsing on the existing generic file intake and identity/reprocessing contract. Preserve workbook/sheet/row references and make layout drift and spreadsheet-specific risks explicit.

### Dependencies
- P1-22

### Acceptance
- Deterministic XLSX fixtures verify expected sheet/header/field/shape, configured types/time/unit/range, row-count expectations where declared, workbook/content identity and native sheet/row reference. Persist original evidence or durable reference and fallback provenance through common intake.
- Test renamed/missing/changed sheet, renamed/missing/duplicate columns, invalid type/unit/row, formula and unsupported input policy, truncated/malformed workbook and resource bounds. Never execute macros or fetch external workbook content. Invalid input is quarantined with reason.
- Test repeated import/row delivery versus distinct records and repaired-contract reprocessing/replay with earlier rejection history discoverable in real PostgreSQL. Reuse CSV file identity/validation and regression tests; no vendor-specific ERP/MES semantics.
- Document supported spreadsheet scope and limits; four industrial adapters remain unchanged.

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

## P1-24: Read-side historian and SQL acquisition

### Status
pending

### Goal
Add one bounded, configurable generic SQL/historian-query acquisition path against a separate isolated local PostgreSQL source containing historic operational sample data. Reuse the existing registry, validation, durable evidence and replay path.

### Dependencies
- P1-23

### Acceptance
- Use explicit read-only connection/credentials and an explicitly configured bounded source query kept outside Python source (SQL file/configuration) and paging or watermark contract; this acquisition exception never authorizes direct SQL against Indral-owned persistence; retain source/query/record identity, time/quality and coverage limits. Avoid unrestricted user SQL or a vendor historian dependency.
- Real tests exercise schema drift, null/malformed values, repeated/late pages, connection interruption, failed query, stable delivery identity versus distinct records, explicit missing coverage and sanitized diagnostics.
- Source changes are not written by adapter; verify read-only restrictions and isolated source/core credentials. Demonstrate accepted and quarantined results, reprocessing as applicable and deterministic replay through common evidence.
- Document historian interoperability scope, requirements and limitations. Use separate temporary source provisioning with existing PostgreSQL test infrastructure and bounded teardown; no full historian or vendor-specific integration.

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

## P1-25: Read-side REST API acquisition

### Status
pending

### Goal
Add a bounded generic read-only HTTP REST intake path demonstrated against an isolated deterministic local HTTP fixture. Support configured endpoint, credential handling, response schema and bounded pagination using the same intake and evidence contracts; no domain API.

### Dependencies
- P1-24

### Acceptance
- Real local HTTP fixture exercises configured GET acquisition of measurements/events, explicit field/time/unit mappings, paging/record identity and response validation through common intake.
- Exercise changed payload schema, invalid record, repeated page, rate limit/transient error, timeout/retry limits and missing coverage. Record explicit outcomes; avoid unbounded requests or redirects outside configured source boundary.
- No state-changing HTTP methods, arbitrary remote execution or external fixture calls; verify redacted authentication, bounded endpoint/network configuration and externalized credentials. Evidence/quarantine, capture/replay and read-only diagnostics pass real PostgreSQL integration.
- Document supported API acquisition limits, local fixture and teardown. No vendor-specific or business-semantic APIs.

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

## P1-26: Ignition qualification infrastructure

### Status
pending

### Goal
Prepare a reusable read-side Ignition qualification command using the implemented, security-qualified OPC UA adapter and durable intake/replay contracts. Test command behavior with isolated generic local fixtures; the actual vendor gateway qualification is P1-27.

### Dependencies
- P1-25

### Acceptance
- Implement scripts/qualify-ignition.sh and deterministic assertions for one explicitly configured isolated local Ignition endpoint with known node ID/value/quality and supported trust/auth setup. Reuse established adapter/temporary PostgreSQL; verify native metadata, provenance and capture/replay, use bounded waits and cleanup.
- Document operator prerequisites and setup for an isolated local gateway before P1-27, including supported version candidates/config, trial/license terms selected by operator, test tags/expected values, exact command, explicit endpoint/trust and secure credential injection. No production or vendor service contacted in normal gates.
- Test command argument/config validation, missing/unreachable endpoint, wrong expected value, invalid credential/trust as applicable and outcome reporting using isolated generic OPC UA test fixtures. Unavailable or simulated gateway cannot count as real Ignition qualification. Ordinary indral-ci and integration gate are Ignition-independent.
- No claim of real Ignition compatibility yet, and no separate proprietary runtime dependency or new adapter.

### Allowed Paths
- src/indral/**
- tests/**
- docs/development/**
- docs/architecture/**
- pyproject.toml
- uv.lock
- fixtures/**
- scripts/check-integration.sh
- scripts/qualify-ignition.sh

### Checks
- bash scripts/check.sh
- host-only: bash scripts/check-integration.sh
- git diff --check

## P1-27: Real local Ignition interoperability qualification

### Status
pending

### Goal
Qualify the P1-26 command against one operator-provisioned, isolated, actual local Ignition gateway via the implemented OPC UA path. Stage this qualification only with the local gateway prepared. Limit changes to evidence, fixture docs and bounded interoperability corrections within the existing supported read path.

### Dependencies
- P1-26

### Acceptance
- Mandatory host-only scripts/qualify-ignition.sh exercises an actual configured local Ignition gateway; record qualified version/profile, known tag values, native node/quality/time metadata, real temporary PostgreSQL intake and equivalent capture/replay. A generic OPC UA substitute, unavailable gateway or skipped case cannot satisfy this gate.
- Verify configured read-only trust/credentials, redaction and local-only scope; no control/write operations. Missing/invalid prerequisites fail visibly with actionable diagnostics. Preserve normal Ignition-independent runtime/startup and all earlier real fixture gates.
- Record commands, reproducible setup, actual qualification results and limitations in docs. Keep CI independent of proprietary software; normal CI tests local generic qualification-script behavior and all reproducible fixture gates.
- No mandatory production Ignition deployment, new vendor API or broad OPC UA redesign.

### Allowed Paths
- src/indral/**
- tests/**
- docs/development/**
- docs/architecture/**
- pyproject.toml
- uv.lock
- fixtures/**
- scripts/check-integration.sh
- scripts/qualify-ignition.sh
- docs/roadmap/CORE_ACCEPTANCE.md

### Checks
- bash scripts/check.sh
- host-only: bash scripts/check-integration.sh
- host-only: bash scripts/qualify-ignition.sh
- git diff --check

## P1-28: Phase 1 end-to-end integrity qualification and closeout

### Status
pending

### Goal
Qualify the complete Phase 1 domain-neutral scenario from docs/architecture/REFERENCE_SCENARIOS.md and Phase 1 exit criteria in docs/roadmap/CORE_ACCEPTANCE.md using merged functionality. This slice assembles evidence and a reproducible demonstration; no new feature family.

### Dependencies
- P1-27

### Acceptance
- Document one repeatable local demonstration covering four real protocol fixtures, CSV/XLSX, historian/SQL and REST inputs, source identities/authority declarations, validation, quarantine and audited reprocessing, native metadata, gaps, read-only enforcement and isolated replay. Link actual supported protocol capabilities/limitations to the demonstration.
- Automated cross-source independent assertions include canonical/native identity, retries versus genuine repeated samples, unknown timestamps/units, schema drift, corrupted/invalid input, disconnections, late evidence, equivalent deterministic replay and absence of live side effects. Run real temporary PostgreSQL and accumulated protocol fixtures against the exact candidate; correct narrow defects, no new feature family.
- Repeat real Ignition qualification (absence/invalid credentials is a failed/unavailable gate). Hosted CI stays Ignition-independent and runs all generally reproducible fixture gates. Record supported security modes and actual conditional COV status without unsupported claims.
- Map every Phase 1 acceptance item to its specific tests, commands, documented demo evidence and limitations. Codegrinder records completion after required gates, independent review and CI pass. No Phase 2 historian/long-term recovery, alarms, notifications or dashboards; no Phase 3 reconciliation/graph/time travel, Manufacturing/BAS or AI.

### Allowed Paths
- src/indral/**
- tests/**
- docs/development/**
- docs/architecture/**
- pyproject.toml
- uv.lock
- fixtures/**
- scripts/check-integration.sh
- scripts/**
- docs/roadmap/CORE_ACCEPTANCE.md
- docs/README.md
- README.md

### Checks
- bash scripts/check.sh
- host-only: bash scripts/check-integration.sh
- host-only: bash scripts/qualify-ignition.sh
- git diff --check
