# Indral architecture

**Status:** Accepted design baseline; implementation is forthcoming. This document records the architectural contracts, not a claim of implemented capabilities. Detailed designs and phase-specific implementation plans refine these contracts without relaxing mandatory requirements.

## Architectural overview

Indral is a local-first, read-only, domain-independent industrial intelligence platform. The non-agentic Core comprises connectivity and ingestion integrity, operational data processing, and temporal intelligence. Manufacturing and optional Smart Buildings are separate applications built on Core. PostgreSQL is authoritative; Quervant and agentic AI are later optional extensions.

| Layer | Responsibility |
|---|---|
| Integration | Read-only Modbus, OPC UA, MQTT and BACnet adapters; validated files, external historian/SQL and REST inputs; optional Ignition integration. |
| Operational data integrity | Source identity and authority, versioned contracts, validation, immutable evidence, quarantine, idempotency and deterministic replay. |
| Operational data and temporal intelligence | Historian, events, alarms, bitemporal assets and relationships, reconciliation and Operational Time Travel. |
| Application / presentation | Typed services and repository interfaces; FastAPI with Jinja2, htmx, ECharts and Cytoscape.js. |
| Persistence | PostgreSQL, accessed exclusively through typed repository implementations invoking versioned stored functions. |

Detailed architecture: [Core boundaries](architecture/CORE_BOUNDARIES.md), [connectivity](architecture/CONNECTIVITY.md), [operational data integrity](architecture/OPERATIONAL_DATA_INTEGRITY.md), [temporal model](architecture/TEMPORAL_MODEL.md), [reference scenarios](architecture/REFERENCE_SCENARIOS.md), and [Core acceptance](roadmap/CORE_ACCEPTANCE.md). The [overall roadmap](roadmap/ROADMAP.md) governs phase sequencing.

## Persistence architecture

**Mandatory for all Indral-owned PostgreSQL application data, both queries and mutations, across all phases.** This decision follows the Agentic Threat Investigator persistence model and is recorded in [ADR-0003](decisions/ADR-0003-stored-function-persistence.md). The [coding-agent instructions](../AGENTS.md) make compliance a non-negotiable quality gate.

```mermaid
flowchart TD
    A["Application / domain service"] --> B["Typed abstract repository interface"]
    B --> C["Concrete PostgreSQL repository"]
    C -->|"Fixed parameterized function invocation"| D["Versioned PostgreSQL stored functions"]
    D --> E[("Indral-owned tables, indexes and constraints")]
    M["Versioned SQL migrations"] --> D
    M --> E
```

### Responsibilities and dependency boundaries

| Component | Owns | Must not do |
|---|---|---|
| Domain models and application services | Domain rules, orchestration, typed contracts, transaction intent and repository dependencies | Depend on SQL, PostgreSQL connections, driver results or database schema internals. |
| Abstract repository interfaces | Domain-oriented typed methods and documented failure/transaction contracts | Expose generic query execution or database-specific types to services. |
| Concrete PostgreSQL repositories | Parameter binding, invoking approved stored functions, mapping returned results/errors to typed objects | Contain application queries, generate SQL, use an ORM/query builder, or reproduce database persistence/query logic in Python. |
| PostgreSQL stored functions | All application queries and DML, filtering, aggregation, joins, graph traversals and persistence operations; enforce atomicity with database constraints | Expose arbitrary SQL or silently overwrite original evidence/history. |
| SQL migrations | Versioned DDL, functions, constraints, indexes and grants; reproducible schema upgrades | Embed schema or application SQL in Python or rely on undocumented manual schema changes. |

The only inline SQL permitted in production Python for Indral persistence is the fixed, parameterized invocation of a named stored function, e.g. the minimal driver-required `SELECT schema.function_name(...)` syntax. Bind arguments rather than interpolate them. This is not permission to perform application filtering, projection, joins, CTEs, DML or arbitrary SQL in the invocation. All such logic must reside in stored functions. There is no exception for read-only application queries or reporting.

Choose function signatures, data types, schema names, transaction ownership, error contracts and the migration tool during the relevant implementation plans. Keep functions and schema upgrades compatible with the repository contracts. Explicit transactional operations must preserve evidence/outcome consistency, rollback on failure and idempotency under concurrent delivery. Application/domain policy may remain in services; database-level persistence and query logic does not move to Python.

### Security and permissions

- Use separate migration and application runtime roles. Grant each runtime role execution of the approved functions it requires, without granting direct access to application tables. Restrict privilege-elevated functions to narrowly scoped, securely configured and reviewed operations.
- Credential handling, connection configuration and diagnostic redaction follow the mandatory OT and application security rules. Runtime paths must not use migration/admin credentials.
- Review SQL migration and stored-function definitions for safe parameter handling, least privilege, correct transaction behavior and preservation of audit/evidence lineage. Verify the real runtime role cannot read or mutate application tables directly.

### External SQL and non-production SQL

Indral must also read external historian and SQL sources. This is an **acquisition** boundary, not an alternate Indral repository. The external adapter executes explicitly configured, reviewed, bounded read-only source queries kept in SQL files/configuration outside Python source using separate read-only credentials. It feeds common ingestion and validation. It must not use the source connection for Indral-owned persistence or accept unrestricted SQL.

Isolated test/fixture/diagnostic code may execute versioned SQL files for setup, seed, teardown, EXPLAIN or assertion queries. Production behavior must be qualified through the actual repositories and stored functions. Migration tooling executes versioned SQL migration files; it is not a runtime data-access path.

### Verification and rollout

- P1-05 establishes isolated real PostgreSQL integration fixtures; no application persistence is introduced.
- P1-06 establishes the first typed repository/stored-function contracts, versioned migrations, runtime and migration roles, and mandatory automated persistence-boundary check in the canonical CI/quality gate. Include negative regression cases for inline application SQL, ORM/query-builder and direct database access outside the approved boundary.
- Real integration tests use production repository/function paths and prove runtime-role direct table access is denied. Test atomic writes and rollback, read-back, restart and error handling. P1-07 extends concurrency/idempotency tests; P1-08 extends audited quarantine and reprocessing tests.
- All subsequent phases use the same boundary and preserve the automated enforcement and real integration tests. Independent review checks actual Python, SQL and database permissions; automated checks are complementary, not a waiver.
- Any inability to comply requires an explicit architecture decision before proceeding. A coding agent may not weaken the rule, create an unapproved exception or substitute a different persistence architecture.

This approach does not require a particular PostgreSQL function language, ORM, additional database, or deployment topology. It applies to local and AWS-backed deployments.
