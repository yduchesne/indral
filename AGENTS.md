# Indral — Coding agent instructions

Engineering, testing and security practices are adapted from [Agentic Threat Investigator's coding-agent instructions](https://github.com/yduchesne/agentic-threat-investigator/blob/fb8f35074d46fb414e403a0be6bca97957320f5b/AGENTS.md) for Indral's domain-independent industrial platform. Indral's own architecture and phase boundaries remain authoritative.

## Source of truth and execution scope

- Read the [product definition](docs/PRODUCT.md), [overall roadmap](docs/roadmap/ROADMAP.md), [Core acceptance plan](docs/roadmap/CORE_ACCEPTANCE.md), relevant architecture/decision documents and the active execution roadmap selected by [grind.toml](grind.toml).
- Execution roadmaps live under `docs/roadmap/phase-<NN>/ROADMAP.md`. Follow the current PR's goal, allowed paths, acceptance, dependencies and checks. Use the repository-local Codegrinder authoring guide for detailed plans. Build one independently verifiable capability per PR.
- Do not silently replace an architectural decision or change the pinned scope/checks of an active PR. Use Codegrinder's roadmap amendment procedure when scope genuinely needs to change. Codegrinder owns PR completion/merge state; do not add ad hoc completion markers.
- Update relevant authoritative documentation and reproducible test commands in the same PR as an intentionally changed contract. Do not prematurely document planned features as implemented.
- **All project documentation must live under `docs/`.** The root `README.md` is the only exception for project documentation and provides a short summary and links into `docs/`. Keep `AGENTS.md` at the root as required agent instructions, and keep tool-required configuration/instructions (including `.codegrinder` assets) in their designated locations; neither is a location for general project documentation. Do not create standalone documentation in source, test, fixture, script or repository-root directories. Code comments and docstrings remain with their code. Keep `docs/README.md` as the navigation index and `docs/ARCHITECTURE.md` as the authoritative architecture entry point; put detailed specifications, decisions, development guides, learning references and roadmaps in their respective `docs/` subdirectories.

## Architectural and operational invariants

- Phases 1–3 are domain-independent, local-first, non-agentic Core. Keep manufacturing, BAS/HVAC, fleet and application-specific semantics outside Core. Quervant and AI are later optional extensions. Use the selected stack and phase boundaries. No React.
- Keep domain data models independent of protocol, HTTP, web and persistence implementations. Define typed abstract interfaces for replaceable adapters, repositories and clients (use `abc.ABC` where an abstract class is appropriate). Application/intake services own persistence and invariants through the repository boundary; adapters acquire and normalize source inputs and must not embed unrelated business or reconciliation logic.
- Industrial protocol access is read-only. No production device writes, PLC/SCADA control, actuator commands, arbitrary device methods, management calls or command publication. Acquisition, discovery, retry, paging and parser work must be bounded and scoped to configured authorized sources. Test against owned isolated fixtures only.
- PostgreSQL is the authoritative Indral evidence/history store. Use explicit schema migrations, parameterized safe access and documented transaction boundaries. Never overwrite original evidence or erase correction/reprocessing lineage. Preserve native and canonical identities, mapping/contract/rule version, validation/quality, source/received/recorded time and explicit unknown or missing coverage.
- Separate delivery identity from observation identity. Equal values alone cannot decide duplication. Preserve source authority declarations and alternatives; reconciliation rules belong to the designated phase. Invalid or untrusted records must not silently enter accepted facts.
- Deterministic capture/replay uses explicit inputs, order, controlled clocks and configuration versions. Replay runs and outputs are separate from live operational history. No real control or live notification side effects.
- Keep credentials and secret references outside committed configuration. Resolve credentials at configuration/composition boundaries and inject into adapters/infrastructure as appropriate; do not log or persist resolved secret values or put them in artifact URIs. Sanitize diagnostic output and retain only evidence necessary under documented access/retention policies.

## Mandatory persistence architecture

**All Indral-owned PostgreSQL application SQL must be implemented in versioned PostgreSQL stored functions. This is non-negotiable and applies to reads and writes in every phase, including Core, domain applications, query services, temporal graph queries and future AI integrations.** See [the persistence architecture](docs/ARCHITECTURE.md#persistence-architecture) and [ADR-0003](docs/decisions/ADR-0003-stored-function-persistence.md).

- Define typed repository interfaces (use `abc.ABC` for abstract repositories) and corresponding concrete implementations. Domain/application services, protocol adapters, APIs, UI and background workers must use those interfaces; they must not access PostgreSQL connections or execute SQL directly.
- Repository implementations may bind parameters to a fixed stored-function invocation, execute that invocation and map its results to typed objects. The minimal driver syntax required to invoke a named function (for example, a parameterized `SELECT schema.function_name(...)`) is the only inline SQL permitted for Indral persistence in production Python. No application SELECT queries, INSERT/UPDATE/DELETE, joins, filters, ordering, aggregation, recursive traversal, CTEs, dynamic SQL, ORM-generated queries or query builders in Python. Do not fetch rows and move database query or transactional persistence logic into Python to evade this rule.
- Store schema DDL, function definitions, constraints, indexes, grants and upgrades in version-controlled SQL migration files; migration infrastructure executes those files, not inline SQL. Keep transaction boundaries explicit. Application/domain rules may remain in services; set-oriented persistence operations, database-enforced invariants and atomic history changes must reside in the database.
- Use separate migration and least-privilege runtime roles. Grant the runtime role access to approved functions, not direct access to application tables; do not expose unrestricted function execution. Any privilege-elevated function must be narrowly scoped, securely configured and reviewed. Integration tests must exercise the real functions through the production repositories and prove direct table access is denied to the runtime role.
- P1-06 establishes a mandatory persistence-boundary check in the canonical quality command and CI, including regression tests that reject direct production SQL and access outside the repository boundary. Subsequent changes must preserve it. Review the actual source and database privileges in addition to the automated check; a green scanner cannot waive this architecture.
- Isolated non-production fixture and diagnostic SQL (setup, seed, teardown, EXPLAIN and assertion queries) may be kept in versioned SQL files and executed by test support. It must not be embedded as application SQL in Python or used to bypass production repository/function paths when testing application behavior.
- P1-24's external historian/SQL acquisition is a distinct read-only source boundary, not Indral persistence. It may execute explicitly configured, reviewed, bounded source queries from external SQL files/configuration with separate read-only credentials; it must not embed queries in Python source, accept unrestricted SQL, or use the source connection to access Indral-owned tables.
- If a proposed change cannot comply, **STOP and obtain an explicit architecture decision**. No agent may introduce an exception, reinterpret the rule for read paths, or bypass enforcement to complete a PR.

## Python engineering

- Use Python 3.12, `uv`, committed `pyproject.toml` and `uv.lock`. Add dependencies only for a demonstrated need and keep the lockfile up to date. Keep generated Python bytecode, package builds, virtual environments, caches and actual secrets out of version control.
- Use Ruff as the authoritative formatter, linter and import sorter. Use explicit rule codes for any narrow, justified local suppression. No bare `# noqa` or broad file/global disables to avoid a finding.
- Use type hints throughout production and test code; enforce strict Mypy on `src` and `tests`. For untyped libraries, use narrowly scoped, justified third-party import exceptions and typed boundaries, not blanket untyped Indral code. Classes, modules, interfaces and public functions/methods need useful docstrings; an override documents its specific behavior without duplicating the parent contract.
- Use async I/O for concurrent acquisition and application I/O where the chosen framework/library supports it; isolate blocking calls behind bounded interfaces. Test both asynchronous and synchronous interfaces as appropriate. Do not gratuitously convert pure normalization/domain logic to asynchronous code.

## Mandatory quality gates

Before reporting an implementation PR ready, run the canonical `bash scripts/check.sh` and `git diff --check`, plus every applicable roadmap check. During the planning-only bootstrap the script validates tracked planning files; P1-01 establishes the locked application toolchain and enforces the following actual commands:

```bash
uv lock --check
uv run --locked ruff check src tests
uv run --locked ruff format --check src tests
uv run --locked mypy src tests
uv run --locked pytest tests/unit --cov=indral --cov-report=term-missing --cov-fail-under=85
```

- Configure the coverage source as the complete `indral` package. **Minimum unit-test statement coverage is 85%.** Measure it from `tests/unit` alone across the production package. Real integration tests are a separate correctness gate and cannot contribute to meeting the 85% threshold. Never narrow the covered source, omit uncovered modules, delete tests, remove assertions, reduce the threshold or introduce unjustified skips to make a check pass. No tests collected is a failure.
- Test the changed behavior, relevant failure and boundary cases, and regression invariants, including negative and recovery behavior. Coverage is a minimum, not a substitute for meaningful assertions. Tests must be reproducible, deterministic and independent of production credentials/services; use controlled clocks and seeds and bounded waits.
- The stable GitHub check `indral-ci` must pass before merge. It runs the canonical checks and, from P1-05 onward, the real integration gate. Do not change quality tooling or test configuration merely to achieve a passing status; fix findings or justify a narrowly scoped change on its merits.

## Integration and qualification

- Keep `tests/unit` independent of external systems. Add real-boundary integration tests for every introduced real resource, protocol or acquisition path. P1-05 introduces `bash scripts/check-integration.sh` with isolated temporary real PostgreSQL; each later slice adds the real relevant tests and preserves all previous ones. The integration script must execute the intended checks (including negative cases), fail if required tests or dependencies are unavailable, and own resource setup, bounded readiness/retry and cleanup.
- Never use a developer's persistent or production database, production OT network, or publicly writable broker. Use isolated local simulators for all protocol paths and documented exact supported capabilities. Fakes can test behavior away from the boundary; they do not count as real external-boundary qualification.
- Codegrinder runs explicitly marked host-only commands during independent VERIFY. Implement and unit-test their scripts, record their status honestly and leave the authorized host check to the orchestrator when unavailable in the coding sandbox. Do not request bypassing sandbox or substituting a mock for a required real test.
- P1-26 introduces the separate Ignition qualification command. P1-27 and P1-28 require a real operator-provisioned isolated test gateway through `bash scripts/qualify-ignition.sh`. A generic OPC UA simulator cannot qualify Ignition. Normal application startup and hosted CI remain independent of Ignition. No connection to production equipment.

## Mandatory security checks

The dedicated `indral-security` check is a required Codegrinder/GitHub CI gate on each PR. It runs in parallel with `indral-ci`. Security findings and unavailable mandatory scan evidence are merge-blocking.

| Check | Purpose |
|---|---|
| Gitleaks | Scan reachable Git history for committed credentials and secrets; redact sensitive output. |
| Bandit | Python static security analysis for production sources. |
| Semgrep | Static analysis with reviewed, pinned or otherwise reproducibly selected security rules. |
| Safety | Dependency vulnerability audit of the locked project environment. |
| pip-audit | Independent dependency vulnerability audit of the locked project environment. |

- This planning/bootstrap PR enables the real Gitleaks CI scan. P1-01A establishes `bash scripts/check-security.sh`, the four Python/dependency scans and required hosted execution immediately after the tooling-only P1-01 and before any product feature PR. Keep all five security checks mandatory thereafter; preserve both required check names. Follow [the Codegrinder execution guide](docs/development/CODEGRINDER.md).
- Full Python security scans are not required for every local coding iteration (as in ATI); run the security script locally when working on the scan tooling or security-related code as feasible, and require its real hosted CI result for every published PR. Feed access and tool versions must be explicit and errors must fail the real gate. Never report a skipped or simulated scan as passing.
- Resolve findings at the source. A precise false-positive exclusion or a project-authorized accepted-risk exception must document the scanner rule/advisory, affected location or dependency, rationale, supporting evidence and applicable expiry/review conditions. No blanket suppressions, permissive exit codes, global `# nosec`/ignore lists, or inherited exceptions from another repository. Do not waive vulnerabilities merely to get a green gate.
- Do not store secrets in source, fixtures, logs or artifacts. Keep CI credentials minimally scoped; use isolated fixtures and negative security tests for read-only capabilities, configured endpoint trust, authentication failures, malformed data, bounded parsing/network behavior, and replay isolation. Scanners complement these tests; OT safety and data integrity are tested with actual supported fixtures.

## Completion

Run and preserve the evidence for every applicable mandatory check. Report failures or unavailable prerequisites precisely. Do not represent planning scaffolding, skipped cases, old CI evidence or simulated scans as completed implementation. Do not merge until Codegrinder's required independent review, verification and hosted quality/security gates succeed.
