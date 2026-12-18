# Indral roadmap — planning sequence

**Baseline:** 2026-10-31. **Revision:** 2026-12-18 (operational data integrity). **Status:** product-level phases; implementation PR specifications follow.

## Dependency overview

```mermaid
flowchart LR
    P1["1. Connectivity / ingestion integrity"] --> P2["2. Operational data / event processing"]
    P2 --> P3["3. Temporal intelligence / reconciliation"]
    P3 --> P4["4. Manufacturing / MES"]
    P3 --> P5["5. Smart Buildings / BAS (optional)"]
    P4 --> P6["6. Hardening / local-AWS parity"]
    P3 --> P6
    P6 --> P8["8. Agentic investigation (later)"]
    P4 --> P8
    P6 --> P7["7. Quervant integration (when ready)"]
```

Phases 1–3 are **Core**. Phase 4 is the first domain. Phase 5 is optional and **does not gate Phase 6, 7 or 8**. Phase 7 does not gate Phase 8, and vice versa. Phase 6 can also harden the optional building module when that module exists, but its baseline exit targets Core and Manufacturing.

## Phases and deliverables

| Phase | Outcome | Major features | Evidence of completion |
|---|---|---|---|
| **1 — Connectivity and ingestion integrity** | Trustworthy, reproducible OT and operational data acquisition | Four protocol adapters, source registry, authority declarations, versioned contracts, validation, provenance, quarantine, replay, generic file/API/SQL intake | All four protocol fixtures and bounded non-protocol inputs work; malformed or drifted inputs cannot silently become accepted facts |
| **2 — Operational data platform and event processing** | Usable local monitoring and reliable operational history | PostgreSQL historian, durable store-and-forward, freshness/quality, state transitions, events, alarms, notifications, operator UI | Historical and live views across adapters; duplicate, noisy, late and missing input handled visibly; recovery and alarm tests pass |
| **3 — Temporal intelligence and operational reconciliation** | Standalone evidence-grounded Indral Core | Bitemporal asset/edge history, versioned reconciliation, conflicting evidence, incident timelines, historical graph, Operational Time Travel | Deterministic T/K reconstruction including discrepancies, late data, rules and corrections; historical investigation explains why a fact was selected or remains uncertain |
| **4 — Manufacturing** | MES-adjacent operational application | ISA-95-informed equipment/production context, orders, OEE/downtime, quality, lot genealogy, MES/CMMS and ERP integration, material/count reconciliation | End-to-end manufacturing execution and evidence-backed production or inventory discrepancy investigation |
| **5 — Smart Buildings (optional)** | Separate BAS-oriented domain | Spaces/zones and equipment, BAS semantics, HVAC/energy/comfort scenario, facility maintenance, building investigations and signal reconciliation | Standalone building scenario reuses unmodified Core semantics |
| **6 — Production-oriented hardening and deployment** | Reliable local + AWS-hosted application | OT network security, RBAC/credentials, monitoring, integrity controls, backup/restore, replay isolation, fault injection, safe edge/cloud connectivity, deployment parity | Baseline Core + Manufacturing pass equivalent local/AWS end-to-end tests including evidence-preserving recovery |
| **7 — Quervant (deferred)** | Search and future ontology augmentation | Indexed event/asset/maintenance retrieval, source-consistent projection, semantic alignment and inference as Quervant matures | Improved retrieval with a PostgreSQL-only fall-back and preserved temporal/evidence semantics |
| **8 — Agentic investigation (deferred)** | AI-assisted, evidence-grounded workflows | Bedrock, AgentCore, LangGraph; Strands evaluation; read-only tools, evaluation, human review | Repeatable investigations, verified evidence citations, uncertainty and unresolved disagreements surfaced |

## Operational data integrity as a core architectural concern

Operational data integrity is the ability to establish whether operational information is reliable and explain how that information was obtained, interpreted and corrected. Indral preserves received evidence and its provenance, records validation outcomes, distinguishes observations from derived facts, and retains competing assertions and corrections. This applies across manufacturing, smart buildings, utilities and other industrial environments.

Operational integrity complements Operational Time Travel. Reconstructing a historical state requires knowing what evidence was available, its quality, which rules were in force and how disagreements were evaluated. See [ADR-0002](../decisions/ADR-0002-operational-data-integrity.md) and the [operational data integrity architecture](../architecture/OPERATIONAL_DATA_INTEGRITY.md).

## Core phase scope and exit criteria

### Phase 1 — Connectivity and ingestion integrity

**Objective:** reliably acquire heterogeneous operational data and make its origins, validity and limitations explicit.

- Preserve the four required read-oriented protocol adapters: Modbus TCP, OPC UA, MQTT and BACnet/IP. Validate optional Ignition interoperability.
- Establish a source registry with stable source/asset/signal identities, native locators, configurable mappings, freshness expectations, capabilities and declarations of which fact types each source owns in a given context. Phase 3 implements cross-source resolution.
- Add representative read-side integration paths for CSV and Excel exports, historian/SQL queries and REST APIs through the same domain-neutral intake contract. Use bounded local examples; defer vendor-specific ERP, MES, CMMS, BAS and fleet integrations to domain work. Prefer direct operational feeds where available. File fallback is explicitly identified and validated.
- Define versioned contracts for expected schema, required fields, types, units, time formats, record cardinality and applicable ranges. Detect drift, preserve source quality and unknown timestamps/units, and record validation results.
- Preserve original payloads or durable references, native field/row/point identifiers, source and received times, normalization/mapping versions and accepted/rejected outcomes. Quarantine invalid data with reason codes and retain it for diagnosis under explicit retention/access policies.
- Establish idempotent intake with stable delivery/record identity and documented limits where sources lack reliable IDs. Preserve distinct legitimate observations, even if values repeat.
- Capture deterministic fixtures and historical datasets, including malformed files, schema drift, duplicate delivery, disconnected sources and delayed observations. Support isolated replay with captured order, timestamps, configuration versions and a controlled clock. Persist replay outputs separately from live history; no external notifications or control.
- Provide safe read-only access, credential handling, bounded discovery and connection/error auditing from the first adapter.

**Exit:** local fixtures demonstrate traceable, validated ingestion, rejection/quarantine and deterministic replay. Adapter write/control paths remain excluded. Phase 1 requires sufficient durable intake evidence for these tests; the full historian and production-oriented recovery follow in Phase 2.

### Phase 2 — Operational data platform and event processing

**Objective:** turn accepted operational evidence into reliable, visible history and actionable operational awareness.

- Build the PostgreSQL historian and generic asset/state/event/alarm records. Define query, aggregation, retention, quality, missing interval and late/out-of-order policies.
- Complete durable buffering, retry, store-and-forward, restart recovery and idempotent ingestion into the historian. Detect and surface source staleness, gaps and validation failures.
- Distinguish raw observations, state assertions, derived events, alarms, notifications and incidents. Preserve evidence links and rule versions for derived results.
- Implement configurable generic state-transition processing, deduplication, time windows, debounce, hysteresis, dwell times and correlation. Define how late inputs change historical results without turning historical replay into live alerts.
- Model alarm lifecycle, severity, acknowledgment, suppression/shelving, flood detection and notification policy. Keep alarm state and operator action history; suppress repetitive delivery without discarding evidence. Notifications can be demonstrated using a local sink.
- Expose ingestion health, quality, contract violations, quarantine inspection and controlled reprocessing; make source timestamps and quality/freshness visible.
- Deliver FastAPI, Jinja2, htmx and ECharts views for live/history, events, alarms and integrity diagnostics. Demonstrate correctness of the ingestion and processing pipeline before relying on dashboards.

**Exit:** duplicates, retries, boundary noise, late evidence and input failures give predictable outcomes. The operator UI reflects incomplete or suspect data, and repeated replay of the same fixture and versions gives equivalent derived records with no live side effects.

### Phase 3 — Temporal intelligence and operational reconciliation

**Objective:** reconstruct operational reality across systems and time with explicit evidence, disagreement and uncertainty.

- Implement bitemporal entity, relationship and fact history in PostgreSQL, with valid time T and durable knowledge time K. Corrections and versions of mappings, contracts, authority and processing rules remain historically queryable.
- Resolve cross-system identities using explicit, auditable mappings. Use versioned reconciliation rules with fact-specific source authority, quality/freshness eligibility, unit compatibility, measurement tolerance and temporal matching windows.
- Detect and retain contradictory evidence, gaps and unresolved discrepancies. Expose selected facts and alternatives with their evidence and applied policy; absent authority or insufficient data yields unresolved/unknown status.
- Provide controlled manual resolution with actor, time, rationale and evidence. New assertions and corrections preserve earlier knowledge states; no destructive modification of source evidence.
- Deliver historical state and graph traversal, incident timelines, discrepancy investigations, comparison of knowledge cutoffs, and explanation of derived facts. Use Cytoscape.js for graphs and ECharts for timelines.
- Support isolated historical rule evaluation against a chosen evidence set and rule/configuration version. Label counterfactual results separately from the decisions actually made at K.

**Exit:** a generic multi-source fixture reconstructs what was asserted at T, what Indral knew at K, why a value was selected or remained unresolved, and how new evidence or corrections changed the interpretation. No MES, BAS, Quervant or AI dependency.

## Phase gate design

### Stage A — Core (Phases 1–3)

- Uses no domain-only tables or model vocabulary to deliver its generic workflows.
- Does not depend on Quervant, Bedrock, or remote AWS managed services.
- Contains deterministic fixtures, automated evidence-correctness and failure-mode tests. See [Core acceptance criteria](CORE_ACCEPTANCE.md).

### Stage B — first usable industrial product (Phase 4)

- A realistic factory process (including failure) goes from protocol signal to historian, production execution context, maintenance integration and historical investigation.
- OEE and material lineage calculations are reproducible from test facts. Material/count reconciliation distinguishes physical measurements from business transactions and preserves the authority and lineage of each.
- Manufacturing semantics remain in its domain module.

### Stage C — maturity (Phase 6)

- Prove recovery, security, data integrity, and local/AWS parity before describing the platform as deployment-ready.
- Demonstrate restore of original evidence, validation history, authority/rule versions and bitemporal results, including quarantine, recovery and replay isolation.
- Phase 5 is independently optional.

## Cross-cutting requirements from the first PR

Read-only industrial access; deterministic test data; safe replay isolation; explicit error/quality reporting; source and time provenance; traceable transformations; visible loss/gaps and rejected observations; repeatable local deployment; no React; explicit migrations; security and graceful recovery. Domain-specific workflows, including manufacturing orders, HVAC schedules, GPS routes and geofences, remain outside Core. Operational data integrity and basic OT security begin in Phase 1.

## Learning progression (reference topics)

See the **[curated learning-resource guide](../learning/RESOURCES.md)** for phase-by-phase free and affordable courses, tutorials, training providers, specific skills, descriptions and practice exercises. **OT Security is cross-cutting from Phase 1**: the [dedicated OT Security curriculum](../learning/OT_SECURITY.md) covers CISA/INL courses, ISA/IEC 62443, protocol security/PKI, MITRE ATT&CK for ICS, detection and incident response. Phase 6 completes integrated hardening.

- **P1:** industrial networking, Modbus, OPC UA, MQTT, BACnet, ISA-95 equipment/system boundaries, source authority, data contracts, data validation, file/API/SQL intake, lineage and deterministic replay.
- **P2:** SCADA/historian concepts, alarm and event management, signal quality, event-time processing, deduplication, hysteresis, durable recovery and Ignition.
- **P3:** valid vs knowledge time, temporal graph, provenance, cross-source identity and reconciliation, historical rule evaluation and incident reconstruction.
- **P4:** ISA-95/MES/MOM, production execution, OEE/six big losses, genealogy, quality, ERP/MES/CMMS integration and reconciliation.
- **P5:** BAS fundamentals, Brick/Haystack models, HVAC systems, energy and facility maintenance.
- **P6:** NIST OT security guidance, edge/cloud operations, observability, integrity and resilience.
- **P7:** Quervant graph and ontology design docs, semantic indexing.
- **P8:** AWS Certified Generative AI Developer – Professional domains, Bedrock/AgentCore and agent evaluations.

Listed resources are educational and do not prescribe implementation dependencies.

## First executable roadmap

[Phase 1 — Codegrinder v2 roadmap](phase-01/ROADMAP.md) defines 29 dependency-ordered, independently reviewable implementation PRs for connectivity and ingestion integrity (28 capability slices plus an early security-tooling baseline). See the [decomposition and acceptance crosswalk](phase-01/DECOMPOSITION.md). See [Codegrinder setup and execution](../development/CODEGRINDER.md) for the configured workflow, local checks and host prerequisites. Phases 2–8 retain the product-level scope here and receive separate execution roadmaps as their designs mature. Keep each phase's execution roadmap and related phase-specific planning artifacts in `docs/roadmap/phase-<NN>/` using a zero-padded two-digit phase number, with `ROADMAP.md` as the Codegrinder entry point (for example, `docs/roadmap/phase-02/ROADMAP.md`). This overall roadmap and the shared Core acceptance plan remain at `docs/roadmap/`.

## Initial next PRs — implementation sequencing overview

1. P1 quality/security foundation and technical contracts: establish the package, minimum 85% unit coverage, CI/security gates, canonical IDs, source registry/authority declarations, observation/evidence models, versioned intake contracts and error/quality states.
2. Real PostgreSQL test infrastructure; minimal durable intake, idempotency and quarantine; common adapter lifecycle and deterministic capture/replay; first vertical protocol slice.
3. Remaining protocol slices, each with native metadata and fault tests; bounded file, historian/SQL and REST examples with drift tests and replay coverage.
4. P2 historian and durable recovery; generic event processing, alarm lifecycle, quality diagnostics and UI.
5. P3 bitemporal schema, conflict/reconciliation model, historical reconstruction, rule evaluation and investigation UI.

Each implementation PR needs explicit interfaces, migration steps and acceptance tests. Exact schemas, libraries, rule syntax and connector implementation choices remain detailed-design decisions.
