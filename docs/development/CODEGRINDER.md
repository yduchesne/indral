# Implementing Indral with Codegrinder

Indral's [product roadmap](../roadmap/ROADMAP.md) describes phases and product outcomes. The first executable [Phase 1 roadmap](../roadmap/phase-01/ROADMAP.md) uses Codegrinder's version 2 format. It contains 29 pending PR cycles (28 capability slices plus the separate security-tooling baseline) from the Python foundation through Core connectivity and ingestion-integrity qualification.

## Configuration

- [grind.toml](../../grind.toml) points to the Phase 1 roadmap. Paths resolve against the repository root when running from that directory.
- `.codegrinder/prompts/` contains the plan, replan, review and blocker prompt overrides plus the detailed PR planning authoring guide. Seeds come from [Codegrinder commit d5c5945d5397](https://github.com/yduchesne/codegrinder/tree/d5c5945d53971d3275af802190fa3739ebaca4f9); the guide has an Indral-specific appendix and the config selects this roadmap, automatic merge and extra-high planning reasoning. Keep these files in Git. The coding step uses Pi / DeepSeek with no Codex coding override. Review and blocker use Codegrinder's configured/inherited defaults.
- `indral-ci` and `indral-security` are the stable required hosted checks. The bootstrap runs the real configuration and Gitleaks scans. P1-01 establishes locked Ruff, strict Mypy and 85% minimum **unit-only** coverage; P1-01A adds Python security and dependency scans; P1-05 adds mandatory real integration. Do not rename or bypass these checks. See [AGENTS.md](../../AGENTS.md) for the authoritative quality and security policy. Branch protection is not managed here.
- Workflow state and logs use Codegrinder's default local state directory, separate from the repository.

## Before the first execution

Merge the planning/bootstrap PR and work from an up-to-date clean checkout on main. Install a Codegrinder version compatible with the seeded v2 format and host-only checks. Configure the referenced Codex planning/review and Pi/DeepSeek coding CLIs and GitHub CLI authentication on the host. The selected model IDs must be available. Adjust local provider configuration deliberately if needed; never commit credentials.

Run the read-only inspection first:

```bash
bash scripts/check.sh
grind explain
grind explain -c roadmap -d
grind explain -c prompts -d
```

Confirm that the configured roadmap is `docs/roadmap/phase-01/ROADMAP.md`, the next PR is `P1-01`, the prompt directory is repository-local and the merge policy is the one intended. When ready to begin implementation:

```bash
grind run
```

The configured automatic merge policy lets Codegrinder proceed after independent review and the required hosted quality and security checks pass. For a manually reviewed merge policy use `grind run --merge-mode manual` or update `[workflow].merge_mode` in `grind.toml`. The implementation roadmap is not the same document as the higher-level product roadmap. Subsequent phases get separate executable roadmaps under `docs/roadmap/phase-<NN>/ROADMAP.md`, using two-digit zero-padded phase numbers. Update `grind.toml` to select the next phase's entry point after the previous phase is complete.

## Verification progression

| PRs | Mandatory checks | Additional host prerequisites |
|---|---|---|
| P1-01 | `bash scripts/check.sh`, `git diff --check`, hosted `indral-ci` and `indral-security` | Python 3.12, uv, dependency packages. P1-01 adds the locked package, Ruff, strict Mypy and pytest-cov (85% unit-only minimum). Gitleaks runs in security CI. |
| P1-01A–04 | Same required local and hosted checks | P1-01A extends `indral-security` with Bandit, Semgrep, Safety and pip-audit. CI needs approved tool/dependency and advisory/rule feed access; local full feeds are not required for the normal unit-quality gate. |
| P1-05–26 | Previous checks plus `host-only: bash scripts/check-integration.sh` | Non-root Linux host with supported native PostgreSQL binaries (`initdb`, `pg_ctl`, client tools) and isolated local networking; later fixtures add only documented requirements for the real local protocol servers/broker. No production credentials or container runtime required by this roadmap. P1-26 prepares and tests the Ignition qualification command with generic fixtures. |
| P1-27–28 | Previous checks plus `host-only: bash scripts/qualify-ignition.sh` | A real operator-provisioned isolated Ignition gateway, configured for the supported read-side OPC UA test. Normal hosted CI remains independent of Ignition. |

The host-only checks are implemented as deliverables of the corresponding PRs. Codegrinder runs them during independent VERIFY from its managed worktree. P1-05 and later hosted CI runs the generally reproducible integration gate as well. A missing fixture, dependency, or failed gate is not a passing test. The scripts will manage temporary test resources and teardown, use bounded waits, and document native prerequisites. No production connection or live notification is required to develop or test Phase 1.

Ignition may need vendor-specific setup and license/trial acceptance by the operator. Arrange an isolated local gateway before P1-27 qualification; the implementation will document exact supported version, endpoint, read-only trust and test-tag configuration. The gateway is not needed for P1-01 through P1-26. Keep its credentials out of Git and use only the explicitly configured local test endpoint. If the gateway is not ready, stop before P1-27 qualification rather than claiming interoperability from a simulated replacement. Indral's normal local operation is independent of Ignition.

Use Codegrinder's [documentation](https://github.com/yduchesne/codegrinder/blob/d5c5945d53971d3275af802190fa3739ebaca4f9/docs/GETTING_STARTED.md) for recovery, manual merging and roadmap amendments. Do not edit a pinned active PR contract in a managed worktree.

## Security verification

`indral-security` must pass on the candidate just like `indral-ci`. The bootstrap already runs Gitleaks against reachable Git history. P1-01A adds `bash scripts/check-security.sh` with real Bandit, Semgrep, Safety and pip-audit scans of the source/locked environment. Those scans are mandatory in CI from P1-01A onward before any product slice merges. No security tool or rule finding is silently skipped. Use the narrowly documented exception policy in [AGENTS.md](../../AGENTS.md); do not copy ATI's project-specific vulnerability suppressions. Normal local quality checks do not need feeds; if the dedicated security scan is run locally, an unavailable required tool or feed is a real failure.

## Learning and implementation

Use the [learning guide](../learning/RESOURCES.md) and [OT Security track](../learning/OT_SECURITY.md) alongside the appropriate slice. Review the [Core acceptance plan](../roadmap/CORE_ACCEPTANCE.md) and [integrity architecture](../architecture/OPERATIONAL_DATA_INTEGRITY.md) before the first detailed PR plan. Phase 2 and Phase 3 remain subsequent roadmaps; no application features have been implemented by this initialization.
