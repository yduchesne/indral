"""Validate the versioned planning inputs before the first application PR."""
from pathlib import Path
import subprocess
import tomllib

ROOT = Path(__file__).resolve().parents[1]
PROMPT_DIR = ROOT / ".codegrinder" / "prompts"
SEEDS = (
    "pr_planning_authoring_guide.md",
    "plan/general.prompt.txt",
    "plan/replan/general.prompt.txt",
    "review/general.prompt.txt",
    "blocker/general.prompt.txt",
)


def tracked(path: Path) -> None:
    if not path.is_file() or not path.stat().st_size:
        raise SystemExit(f"Missing or empty planning input: {path.relative_to(ROOT)}")
    relative = path.relative_to(ROOT).as_posix()
    result = subprocess.run(
        ["git", "ls-files", "--error-unmatch", "--", relative],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode:
        raise SystemExit(f"Planning input is not tracked: {relative}")


def main() -> None:
    config_file = ROOT / "grind.toml"
    tracked(config_file)
    with config_file.open("rb") as stream:
        config = tomllib.load(stream)
    roadmap = ROOT / config["plan"]["roadmap"]["path"]
    if not roadmap.resolve().is_relative_to(ROOT):
        raise SystemExit("Configure a repository-local roadmap")
    tracked(roadmap)
    if config["prompts"]["directory"] != ".codegrinder/prompts":
        raise SystemExit("Unexpected prompt directory")
    for name in SEEDS:
        tracked(PROMPT_DIR / name)
    metadata = roadmap.read_text(encoding="utf-8").split("\n## ", 1)[0]
    checks_start = metadata.find("\nrequired-checks:\n")
    required_checks = {"- indral-ci", "- indral-security"}
    if checks_start < 0 or not required_checks.issubset(metadata[checks_start:].splitlines()):
        raise SystemExit("Configured roadmap must require indral-ci and indral-security")
    tracked(ROOT / "AGENTS.md")
    tracked(ROOT / ".github" / "workflows" / "ci.yml")
    print(f"Planning inputs verified: {roadmap.relative_to(ROOT)} and {len(SEEDS)} prompt/guide files")


if __name__ == "__main__":
    main()
