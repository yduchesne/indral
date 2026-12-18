# Phase 1 execution-roadmap decomposition (P1-r3)

The [Phase 1 execution roadmap](ROADMAP.md) replaces the 13 proposed P1-r1 cycles before implementation begins. The approved scope remains connectivity and ingestion integrity. Every new PR starts pending and has one primary independently verifiable concern. There are 28 capability slices plus P1-01A, a separate security-tooling baseline added before any operational feature work following the [coding-agent instructions](../../../AGENTS.md).

The previous roadmap was broadest around contracts, persistence, adapter lifecycle/replay and protocol behavior. Splitting these concerns makes the code, test evidence and review easier to reason about. The scope change does not remove failure cases or lower test, coverage or security expectations. Each increment includes its own correctness/negative tests; later increments extend supported behavior and accumulated regression coverage.

## Crosswalk from P1-r1

| Former PR | Revised PRs | Responsibility retained |
|---|---|---|
| P1-01 | P1-01, P1-01A | Locked Python package, repeatable quality/CI and dedicated security tooling before features |
| P1-02 | P1-02, P1-03, P1-04 | Source/asset/signal identity and authority, evidence and delivery contracts, versioned validation and normalization |
| P1-03 | P1-05, P1-06, P1-07, P1-08 | Genuine isolated PostgreSQL qualification, durable evidence/outcome transactions, idempotency and concurrent retries, quarantine and audited reprocessing |
| P1-04 | P1-09, P1-10, P1-11 | Common read-only lifecycle, capture provenance and controlled/isolated replay |
| P1-05 | P1-12, P1-13 | Modbus configured register/coil reads and decode, polling/failure/reconnect |
| P1-06 | P1-14, P1-15, P1-16 | OPC UA browse/read, subscriptions/reconnect, configured security qualification |
| P1-07 | P1-17, P1-18 | MQTT subscription/contract and real broker; QoS, retained inputs, session recovery and identity limits |
| P1-08 | P1-19, P1-20, P1-21 | BACnet/IP known-device reads, discovery/fallback, conditional real COV qualification |
| P1-09 | P1-22, P1-23 | Validated CSV and XLSX fallback with source provenance and row/sheet contracts |
| P1-10 | P1-24 | Read-only historian/SQL acquisition against separate source database |
| P1-11 | P1-25 | Bounded read-only REST acquisition and validation |
| P1-12 | P1-26, P1-27 | Ignition qualification script and setup, then actual isolated gateway qualification |
| P1-13 | P1-28 | Complete Phase 1 evidence-backed local demonstration and independent exit qualification |

Previous identifiers in this table are historical planning identifiers. Only the [P1-r3 execution roadmap](ROADMAP.md) is configured for Codegrinder. P1-r3 retains the P1-r2 slice structure and adds the mandatory stored-function-only persistence contract. All previous PRs were proposed and unexecuted; the expanded roadmap retains the same product phases.

## Acceptance crosswalk

This table connects the revised slices to the [Phase 1 Core acceptance plan](../CORE_ACCEPTANCE.md). It is a planning trace, not proof of implementation. Exact test IDs and recorded evidence are added by the corresponding detailed plans and implementation PRs; P1-28 reconciles them with every Phase 1 criterion.

| Required capability / failure family | Primary slices |
|---|---|
| Repeatable local setup, locked dependencies, Ruff, strict Mypy, unit-only minimum 85% coverage and real hosted quality/security success | P1-01, P1-01A; all subsequent slices |
| Stable canonical/native identities, configurable mappings and versioned fact/context authority; no domain semantics | P1-02, P1-03, P1-06; all acquisition slices |
| Original evidence, raw/native vs normalized values, unknown time/unit/quality, versioned validation, invalid input and schema drift | P1-03, P1-04, P1-06, P1-08; P1-12–25 |
| Real durable PostgreSQL, migration, rollback/restart and isolated fixture CI | P1-05, P1-06, P1-07 |
| Stored-function-only persistence, typed repositories, runtime privilege denial and automated boundary check | P1-06; all subsequent persistence slices |
| Duplicate deliveries vs distinct identical samples, concurrent/conflicting retries, incomplete identity and coverage | P1-03, P1-07, P1-11, P1-13, P1-15, P1-18, P1-21–25 |
| Failed input quarantine with original evidence, reason and audited reprocessing without historical loss | P1-04, P1-06, P1-08, P1-22–25 |
| Shared lifecycle/health, explicit capability/error states, unreachable endpoint and disconnect/reconnect behavior | P1-09, P1-12–21, P1-24, P1-25 |
| Capture/replay of fixed evidence/configuration versions, clocks, delayed and missing data, isolation and no live effects | P1-10, P1-11, P1-12–25, P1-27, P1-28 |
| Modbus TCP read/decode, polling, exception and missing timestamp | P1-12, P1-13 |
| OPC UA browse/read/subscription, NodeId/status/timestamp and trust/credentials | P1-14, P1-15, P1-16 |
| MQTT payload and real broker, QoS/retained/session/reconnect | P1-17, P1-18 |
| BACnet/IP real reads, known device/discovery fallback and COV where supported | P1-19, P1-20, P1-21 |
| Generic CSV and Excel validation and provenance; changed schema/sheet/invalid rows | P1-22, P1-23 |
| Generic historian/SQL and REST; paging, bounded acquisition, errors, contract drift and read-only enforcement | P1-24, P1-25 |
| Safe read-only operation and attempted unsupported writes, isolated fixtures and redacted credentials | P1-01A, P1-09, all protocol/acquisition and replay slices |
| Actual Ignition interoperability while Indral remains independent of Ignition | P1-26, P1-27, P1-28 |
| Complete Phase 1 human-verifiable walkthrough and evidence mapping, with honest limits | P1-28 |

## Verification boundaries

- P1-01 establishes the Python quality and unit coverage gate. P1-01A completes the independent real security scanner gate before any functional slice. Every PR needs both required hosted checks to pass.
- P1-05 establishes and exercises the genuine temporary PostgreSQL host verification gate and CI equivalent. P1-06 onwards run the accumulated real integration gate; each introduced external resource requires concrete isolated tests in its own PR. No deferred basic correctness.
- P1-26 prepares and verifies the Ignition command with generic isolated test fixtures. P1-27 is the mandatory first real gateway qualification, and P1-28 repeats it. The local gateway is operator-provisioned, read-only, isolated and needed at these two gates only.
- The later product historian, general durable store-and-forward, event/alarm processing, full operator UI, temporal graph, bitemporal reconstruction, cross-system resolution and domain applications remain in their original subsequent phases.
