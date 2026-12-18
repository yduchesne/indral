# ADR-0002 — Operational data integrity across Core

- **Status:** Planning decision proposed for baseline revision (2026-12-18)
- **Applies to:** Core Phases 1–3 and consuming domains
- **Extends:** [ADR-0001](ADR-0001-foundation.md); its phase dependencies and technology constraints remain in force

## Context

An industrial integration practitioner described several recurring problems: conflicting source ownership, fragile spreadsheet exports, duplicate or noisy transitions, gaps in data and unreliable notifications. These also arise in manufacturing, smart buildings, utilities and similar environments. A platform that combines independent sources must establish the provenance, quality, semantics and authority of its operational information.

## Decision

1. Operational data integrity is a defining architectural concern spanning all three Core phases, alongside connectivity, operational data management and temporal intelligence.
2. Phase 1 establishes source identity and authority declarations, versioned contracts, validation, quarantine, provenance, idempotent ingestion, bounded generic non-protocol inputs and isolated deterministic replay.
3. Phase 2 builds durable history and processing, state transition and alarm semantics, notification policies, quality visibility and audited recovery/reprocessing.
4. Phase 3 implements bitemporal conflict management and reconciliation, versioned authority/rules, historical evidence and correction lineage, and Operational Time Travel with explicit uncertainty.
5. Source evidence, derived claims, conflict resolutions and notifications are distinguishable. Original source evidence is preserved under explicit retention/access policies; a correction is recorded at a new knowledge time.
6. Domain modules supply business semantics and source authority configuration. Core remains generic. Manufacturing is Phase 4; optional Smart Buildings is Phase 5. Logistics-specific entities and workflows are outside initial Core and no logistics phase is scheduled by this decision.
7. No new control/write capability, mandatory ontology, AI service, React UI or distributed streaming service is introduced by this decision. PostgreSQL remains the authoritative Indral store.

## Consequences

- The core completion gates include demonstrable integrity, replay and reconciliation, not just acquisition and visualization.
- Core must preserve input and decision lineage, track versions and expose unresolved information. This increases fixture, storage/retention and processing design work.
- Implementation should proceed in slices, beginning with a common intake/evidence contract. Domain-specific rule libraries, connectors and business workflows follow independently.
- The first three phases retain their original dependencies and require local operation, industrial read-only safety and OT security throughout.

Further requirements are in the [operational data integrity architecture](../architecture/OPERATIONAL_DATA_INTEGRITY.md) and [revised roadmap](../roadmap/ROADMAP.md).
