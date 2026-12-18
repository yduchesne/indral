# ADR-0003 — Stored-function-only PostgreSQL persistence

- **Status:** Accepted architectural requirement (2026-12-18)
- **Applies to:** All Indral-owned PostgreSQL persistence, every phase and domain module

## Context

Indral requires authoritative, provenance-preserving storage, atomic evidence and outcome recording, idempotency under concurrent delivery, temporal queries and audited correction history. The user has mandated the persistence architecture used by Agentic Threat Investigator: PostgreSQL stored functions exposed through typed repository abstractions. The [coding-agent instructions](../../AGENTS.md) are binding. The [architecture document](../ARCHITECTURE.md#persistence-architecture) provides the component responsibilities and verification contract.

## Decision

1. All production PostgreSQL persistence and query SQL for Indral-owned data resides inside versioned stored functions. Reads, writes and temporal/graph queries follow the same rule. No inline application SQL, ORM-generated queries, SQL query builders or equivalent bypasses in Python.
2. Application services depend on typed abstract repository interfaces and typed models. Concrete PostgreSQL repositories bind parameters, invoke approved named functions and map returned results; the fixed parameterized invocation syntax is not an application query. The repository boundary is the exclusive runtime path to Indral-owned PostgreSQL.
3. Version-controlled SQL migrations define and upgrade schema objects, functions, constraints, indexes and permissions. Migration roles are separate from least-privilege runtime roles; runtime roles may execute approved functions but cannot access application tables directly. Explicit transaction contracts and database constraints/functions preserve atomicity and concurrency invariants. Privilege-elevated functions require narrow, securely configured execution boundaries.
4. P1-06 introduces an automated persistence-boundary check in the canonical CI/quality gate, negative regression tests, and real PostgreSQL tests using the production repository/function path and verifying direct table access is denied. All later work preserves these gates. Review database grants and actual code as well as scan results.
5. Isolated non-production test setup/diagnostics may execute SQL kept in versioned SQL files; production behavior is tested through the production path. External historian/SQL acquisition (P1-24) may execute explicitly configured, bounded, read-only source queries kept outside Python code using separate read-only credentials. Neither case permits an alternative path to Indral persistence.
6. If an implementation cannot meet this requirement, stop and obtain an explicit architectural decision. There is no read-path exception.

## Consequences

- A stable, typed repository boundary isolates services from SQL and schema evolution. Stored functions encapsulate set-oriented access, temporal queries and atomic database operations; migrations and integration tests qualify both schema and function contracts.
- Additional database migration, permission, function-contract and testing work is intentional. Domain business rules need not move into PostgreSQL merely because persistence uses stored functions.
- This decision does not introduce another database, defer the non-agentic platform, or prescribe a particular migration tool or function language. P1-06 selects implementation details within this contract.
