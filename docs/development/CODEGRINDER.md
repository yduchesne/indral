# Implementing Indral with Codegrinder

Indral's [product roadmap](../roadmap/ROADMAP.md) describes phases and product outcomes. The first executable [Phase 1 roadmap](../roadmap/phase-01/ROADMAP.md) uses Codegrinder's version 2 format. It contains 13 pending PR cycles from the Python foundation through Core connectivity and ingestion-integrity qualification.

## Configuration

- [grind.toml](../../grind.toml) points to the Phase 1 roadmap. Paths resolve against the repository root when running from that directory.
- `.codegrinder/prompts/` contains the plan, replan, review and blocker prompt overrides plus the detailed PR planning authoring guide. Seeds come from [Codegrinder commit d5c5945d5397](https://github.com/yduchesne/codegrinder/tree/d5c5945d53971d3275af802190fa3739ebaca4f9); the guide has an Indral-specific appendix and the config selects this roadmap, automatic merge and extra-high planning reasoning. Keep these files in Git. The coding step uses Pi / DeepSeek with no Codex coding override. Review and blocker use Codegrinder's configured/inherited defaults.
- `indral-ci` is the stable required hosted check. This planning/bootstrap PR establishes it with a real configuration check. P1-01 extends it to unit tests and lint, and P1-03 extends it to mandatory real integration checks. Do not rename or bypass it. Branch protection is not managed here.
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

The configured automatic merge policy lets Codegrinder proceed after independent review and the required hosted check pass. For a manually reviewed merge policy use `grind run --merge-mode manual` or update `[workflow].merge_mode` in `grind.toml`. The implementation roadmap is not the same document as the higher-level product roadmap. Subsequent phases get separate executable roadmaps under `docs/roadmap/phase-<NN>/ROADMAP.md`, using two-digit zero-padded phase numbers. Update `grind.toml` to select the next phase's entry point after the previous phase is complete.

## Verification progression

| PRs | Mandatory checks | Additional host prerequisites |
|---|---|---|
| P1-01–02 | `bash scripts/check.sh`, `git diff --check` and hosted `indral-ci` | Python 3.12, uv, access to dependency packages. P1-01 adds the locked Python package and test/lint commands. |
| P1-03–11 | Previous checks plus `host-only: bash scripts/check-integration.sh` | Non-root Linux host with supported native PostgreSQL binaries (`initdb`, `pg_ctl`, client tools) and isolated local networking; later fixtures add only documented requirements for the real local protocol servers/broker. No production credentials or container runtime required by this roadmap. |
| P1-12–13 | Previous checks plus `host-only: bash scripts/qualify-ignition.sh` | A real operator-provisioned isolated Ignition gateway, configured for the supported read-side OPC UA test. Normal hosted CI remains independent of Ignition. |

The host-only checks are implemented as deliverables of the corresponding PRs. Codegrinder runs them during independent VERIFY from its managed worktree. P1-03 and later hosted CI runs the generally reproducible integration gate as well. A missing fixture, dependency, or failed gate is not a passing test. The scripts will manage temporary test resources and teardown, use bounded waits, and document native prerequisites. No production connection or live notification is required to develop or test Phase 1.

Ignition may need vendor-specific setup and license/trial acceptance by the operator. Arrange an isolated local gateway before P1-12 qualification; the implementation will document exact supported version, endpoint, read-only trust and test-tag configuration. The gateway is not needed for P1-01–11. Keep its credentials out of Git and use only the explicitly configured local test endpoint. If the gateway is not ready, stop before P1-12 qualification rather than claiming interoperability from a simulated replacement. Indral's normal local operation is independent of Ignition.

Use Codegrinder's [documentation](https://github.com/yduchesne/codegrinder/blob/d5c5945d53971d3275af802190fa3739ebaca4f9/docs/GETTING_STARTED.md) for recovery, manual merging and roadmap amendments. Do not edit a pinned active PR contract in a managed worktree.

## Learning and implementation

Use the [learning guide](../learning/RESOURCES.md) and [OT Security track](../learning/OT_SECURITY.md) alongside the appropriate slice. Review the [Core acceptance plan](../roadmap/CORE_ACCEPTANCE.md) and [integrity architecture](../architecture/OPERATIONAL_DATA_INTEGRITY.md) before the first detailed PR plan. Phase 2 and Phase 3 remain subsequent roadmaps; no application features have been implemented by this initialization.
