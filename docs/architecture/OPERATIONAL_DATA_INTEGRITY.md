# Operational data integrity

**Status:** Core planning contract for Phases 1–3. Exact interfaces, persistence schema, configuration syntax and libraries are subject to detailed design.

## Objective and boundaries

Indral should enable users to assess the trustworthiness of operational information and explain its history across independently operated sources. Reliability of acquisition, semantic meaning, freshness, completeness, validation and authority all affect whether a fact can be used. OT security protects systems and data against unauthorized actions and tampering, while these integrity mechanisms also address routine errors, schema drift and contradictory information.

PostgreSQL remains the authority for Indral's recorded evidence and history. A source can be authoritative for a particular operational assertion without being authoritative for every assertion about the corresponding asset. Core provides the mechanisms; domain modules define business meaning, mappings and reconciliation policies. No ontology or AI service is required.

## Conceptual information model

| Concept | Responsibility |
|---|---|
| Source | Stable identity, native connection/locator information, owner/contact reference, capabilities and expected freshness/coverage |
| Source authority | Versioned declaration of which source is authoritative for a fact type, entity or context and under which eligibility conditions; retain alternatives and policy history |
| Data contract | Version and expected fields, types, units, timestamps, required values, shape, quality and applicable constraints |
| Received evidence | Original input or durable reference, native identity, reported source time, reception/commit time and source status; includes rejected and suspect inputs subject to access and retention policies |
| Observation | Normalized value and semantic identity with source/native references, transformation/contract version, units, timestamps and quality |
| State or fact | Asserted or derived operational value for an entity and valid time; carries evidence and decision status |
| Event | Identified occurrence or state transition, with triggering observations and rule version where derived |
| Alarm | Condition requiring operator attention, with severity, lifecycle and acknowledgment history |
| Notification | Delivery attempt/outcome for a selected alarm or event; distinct from alarm state and actual human awareness |
| Discrepancy | Unmatched, conflicting or insufficient evidence for comparable assertions; includes candidate facts, tolerances, status and provenance |
| Resolution/correction | Subsequent assertion with rationale, authority/rule version, evidence, actor if manual, valid and knowledge time |
| Incident | Related events, observations, alarms and discrepancies assembled into an evidence-backed investigation |

An explicit identity, time basis and provenance must survive each transformation. Unknown values and quality stay explicit. If an adapter provides no reliable source event identifier, document the deduplication strategy and its limitations. Equal values alone are insufficient to decide that two observations are duplicates.

## Phase 1 — evidence intake

- Use the same ingestion contract for protocol adapters and bounded generic file, API and historian/SQL sources. Prefer direct acquisition where available. A fallback file identifies its origin and is subject to schema, row-count/shape and semantic checks.
- Keep a traceable original representation, or a durable reference to it. Preserve its native ID, quality, units and times as supplied, alongside normalized data and the transform/version used. A failed validation creates a visible outcome with diagnostic reason and quarantine reference. It cannot become a trusted measurement.
- Keep mapping and contract changes versioned. Schema drift requires explicit handling and approved/mapped contract evolution. Do not automatically treat an unexpected column, missing unit or unknown clock as equivalent to previously validated data.
- Record retry and duplicate-delivery outcomes. Preserve distinct observations when a repeated value represents a new sample. Expose missing coverage, especially during disconnects.
- Build reproducible replay into the first ingestion slice. Use captured source data, ordering, time progression, mapping/contract versions, and controlled seeds/clocks. Keep runs and outputs identifiable and separate from live data, with outbound notifications disabled and no equipment write/control access.

## Phase 2 — reliable processing

- Persist accepted history and validation outcomes in PostgreSQL, with bounded buffering, retry/restart semantics and visible missing intervals.
- Separate observation quality, data freshness and device/process alarm conditions. Distinguish duplicate deliveries from genuine state changes; evaluate generic windows, debounce, hysteresis and minimum dwell times with recorded rule versions.
- Retain input and alarm history through suppression, acknowledgment or shelving; record notification outcomes separately. Late or replayed inputs must follow an explicit historical-processing policy with no unintended live notifications.
- Provide ingestion and source-health visibility, idempotent recovery at the delivery boundary, quarantine inspection and audited reprocessing. Reprocessing produces traceable new outcomes and keeps previous outcomes discoverable.

## Phase 3 — reconcile and reconstruct

- Match assertions only after resolving identity, fact meaning, units and relevant operational time. For example, a physical quantity measurement and a booked transaction can represent different facts even when both refer to the same equipment.
- Apply explicit versioned source-authority policies, quality/freshness eligibility, time windows and tolerances. Preserve all comparable candidates, distinguish agreement from unresolved conflict, and expose the selection or absence of one and its rationale. Do not infer that the newest arrival or majority source is always correct.
- Record conflicting evidence and subsequent corrections or manual adjudications as historical assertions. A manual decision requires actor identity, evidence, reason and recorded knowledge time. A source declaration, mapping change or later correction cannot rewrite what Indral actually knew in the past.
- Historical queries at T/K use the evidence and applicable recorded rule/configuration versions available at K. Counterfactual evaluation using alternative rules or later evidence is a separate replay/evaluation result. Clearly distinguish actual historical record, retrospective reconstruction and hypothetical analysis.
- Display candidate evidence, quality, timestamp provenance, versions, resolution history and missing data in investigations. Correlation by itself does not establish causality or operator awareness.

## Worked domain-neutral example

Two sources report the same calibrated measurement for A-101 at the same valid time. Source A reports 40 and source B reports 44. The configured tolerance is 1. A is preferred when its quality is good and freshness criteria are met; B supplies corroborating or fallback evidence according to the configured policy.

At K1 only A is recorded. At K2 B arrives, showing a discrepancy. At K3 A issues a correction to 44 for the original valid time. The investigation at fixed T must show the distinct knowledge states and preserve the original values, their evidence and the versions of the rules applied. If A was stale or the policy did not identify an eligible authority at K2, show uncertainty or the explicitly permitted fallback, with reason. Later correction must not change the historical K2 result.

A facility energy-meter discrepancy, machine counter mismatch or delivery quantity dispute can all use this mechanism. The domain supplies measurement semantics, tolerance and authority rules; Core supplies evidence, reconciliation and temporal reconstruction.

## Validation and design work

See the [Core acceptance plan](../roadmap/CORE_ACCEPTANCE.md) and [reference scenarios](REFERENCE_SCENARIOS.md). Detailed work must define record/delivery identity, time ordering and consistency, data contracts and parser limits, retention/privacy, replay isolation and determinism, notification side-effect isolation, versioning, reconciliation rule syntax, conflict handling and operator permissions. Each implementation slice requires deterministic negative and recovery tests.
