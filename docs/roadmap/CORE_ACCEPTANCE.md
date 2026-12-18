# Core Phases 1–3 — acceptance plan

**Purpose:** define falsifiable exit criteria and prevent generic-platform scope drift. This is **not yet** a detailed coding-agent instruction set.

## Shared quality gates (every phase)

- Repeatable setup, deterministic test fixtures and documented test commands.
- Unit, integration and end-to-end tests for each new vertical slice; security and fault cases relevant to that slice. Minimum 85% unit-test statement coverage across the production package, Ruff and strict Mypy; real integration remains independent. Both `indral-ci` and `indral-security` are required hosted gates. See [AGENTS.md](../../AGENTS.md) for concrete commands, security scans and exception policy.
- Explicit schemas/contracts, migrations, API error responses and version compatibility expectations.
- Source provenance, validation outcomes, quality, mapping and rule versions retained wherever data is transformed.
- Record ids and explicit retention/access rules preserve traceability; historical corrections and reprocessing keep prior outcomes discoverable.
- Replay uses controlled inputs and clocks in an isolated environment, with no real operational writes or outbound notifications.
- No uncontrolled device writes. No secret values in logs, traces, screenshots or example configurations.
- Human-verifiable local demonstration; do not claim completed functionality solely because docs describe it.

## Phase 1 — Connectivity and ingestion integrity

**Functional acceptance**
- [ ] Core asset identity and native source identity are stored distinctly, with configurable mappings.
- [ ] Modbus TCP acquisition works against a deterministic fixture, including decode and exception handling.
- [ ] OPC UA browse/read/subscribe works against a deterministic fixture; preserve NodeId, timestamps and status where provided.
- [ ] MQTT subscribe/decode works against a local broker and demonstrates expected QoS/reconnect behavior.
- [ ] BACnet/IP read/discovery works against a synthetic device, with known-device fallback and COV when fixture supports it.
- [ ] Each adapter exposes its actual capabilities, diagnostics and lifecycle states.
- [ ] Cross-adapter normalization does not invent time, engineering units or quality.
- [ ] No HVAC, production-order or business process types are required in Core.
- [ ] Ignition can exchange/observe planned data for supported interoperability paths, while Indral also starts without Ignition.

- [ ] Source registry declares authority per fact type/context and records mapping/contract versions and source health expectations.
- [ ] Locally reproducible CSV/Excel, read-only historian/SQL and REST inputs use the common ingestion/evidence contract; no vendor-specific domain API is needed.
- [ ] Validation detects missing/renamed columns or fields, invalid types/units/ranges and malformed inputs; invalid records are quarantined with original evidence or durable reference and explicit rejection reason. A bad input never appears as an accepted fact.
- [ ] Retried deliveries do not create duplicate accepted records; independently captured equal-valued samples remain distinct. Indeterminate identity or coverage is visible.
- [ ] Capture and replay a historical fixture with fixed payloads, order, clocks and configuration versions. Repeated runs yield equivalent accepted/rejected outcomes and cannot modify live history or send notifications.

**Negative tests:** unreachable endpoints; malformed data; duplicate native names; corrupted payload; missing source timestamp; disconnect/reconnect; attempted unsupported write; renamed/missing spreadsheet field; incompatible unit; repeated delivery versus distinct identical samples; replay side-effect isolation.

## Phase 2 — Operational data platform and event processing

**Functional acceptance**
- [ ] Values, native source references, timestamps, quality and ingestion state persist to PostgreSQL.
- [ ] All Indral-owned PostgreSQL reads/writes use typed repository implementations invoking versioned stored functions. Mandatory boundary checks, real repository integration tests and runtime-role denial of direct table access pass ([ADR-0003](../decisions/ADR-0003-stored-function-persistence.md)).
- [ ] Historical query and trend view show data from all four adapters consistently.
- [ ] Generic events, alarms, acknowledgment state and device/connection health are queryable.
- [ ] FastAPI/Jinja2/htmx UI provides live/current asset views, alarms, history and operational status; ECharts powers timelines.
- [ ] Buffer/retry and dedup behavior is specified, exercised and observable; missing intervals are visible.
- [ ] No assumption that devices provide perfect clocks, ordered delivery or complete samples.

- [ ] Durable store-and-forward survives a simulated failure and restart, retaining receipt, validation and delivery lineage; the UI identifies gaps and stale/unknown sources.
- [ ] A noisy generic threshold fixture produces the expected transitions and alarm lifecycle using configured debounce, hysteresis, time windows and minimum dwell, while raw observations remain available.
- [ ] Events, alarms, notifications and acknowledgment histories have distinct identities. Suppression, shelving and flood policies reduce repeat deliveries while preserving alarm/observation evidence.
- [ ] Late inputs and reprocessing follow explicit policies; earlier outputs remain traceable and historical replay does not emit live notifications.
- [ ] Operator views/API expose data quality, validation failures, source health, quarantine inspection and authorized, audited reprocessing.

**Negative tests:** simulated outage, out-of-order observations, replay, database restart, inconsistent device/source status, invalid schema, stale data, threshold flapping, duplicate event deliveries, notification flood, unsuccessful or unauthorized reprocessing.

## Phase 3 — Temporal intelligence, reconciliation and Core completion

**Functional acceptance**
- [ ] Asset and relationship history persists valid-time and knowledge-time independently.
- [ ] Add, end, reassign and retroactively correct edges while preserving historical assertions.
- [ ] A reconstruction query accepts T (valid) and K (known); results identify query cutoffs and evidence references.
- [ ] Late delivery produces the expected difference between contemporaneous and retrospective knowledge states.
- [ ] Incidents combine asset relations, measurements, generic events and alarms into an evidence-backed timeline.
- [ ] Cytoscape.js displays the historical graph; ECharts displays temporal observations.
- [ ] Domain-neutral fixture is sufficient for full Core demonstration; no MES, BAS, Quervant or AI required.
- [ ] Unknown/incomplete results, source-clock uncertainty and query-budget failures are surfaced, not presented as definitive absence or causality.

- [ ] At one valid time, comparable facts from two sources disagree. Apply documented, versioned rules for source authority, eligibility, unit/tolerance and temporal matching; show the chosen fact or an unresolved discrepancy with all candidates and rationale.
- [ ] Incompatible semantics/units, absent authority and insufficient evidence cannot silently resolve to a definitive value.
- [ ] A later source correction or audited manual resolution records the evidence, actor (where applicable), rationale, applicable rule version and new knowledge time; querying the earlier K yields the former state unchanged.
- [ ] Versioned authority, mapping and rule changes can be reconstructed at K; historical reevaluation uses an explicit evidence/version selection and its outputs remain separate from the recorded history. Earlier knowledge excludes later evidence.
- [ ] Investigation UI and APIs display quality, evidence provenance, conflicts, resolution/correction history and incompleteness alongside the temporal graph and timeline.

**Negative tests:** retroactive correction; relationship reparenting; simultaneous competing assertions; incomplete event stream; no operator-awareness evidence; budget exhaustion; missing authority; incomparable facts; stale preferred source; rule/configuration change; later manual adjudication; replay isolation.

## Exit rule

A phase is complete only after automated tests, reproducible documented local setup and a reviewer-verifiable demonstration succeed. Remaining constraints must be recorded as explicit limitations, not silently waived.

## Design-work still required

Protocol-specific Python library/version evaluation; authoritative source ID format; versioned contract, provenance and quarantine schema; schema and partitioning; durable intake and replay semantics; event identity and late-data rules; notification safety; source authority/reconciliation and manual resolution policy; graph traversal interface; event/correction identity; time consistency and clock policy; test topology; app modularity; deployment. Resolve applicable decisions in the detailed implementation plan or an earlier scoped contract PR before implementing the corresponding capability. Future-phase decisions remain deferred until their own execution roadmaps.
