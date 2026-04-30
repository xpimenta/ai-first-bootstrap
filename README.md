# ai-first-bootstrap

`ai-first-bootstrap` is a Python CLI that bootstraps AI governance documentation and execution rails for software projects, with strong support for .NET codebases.

It helps teams adopt an AI-first workflow without losing architectural quality, delivery discipline, or security checks.

The product direction is documented in [docs/00-product/product-spec.md](./docs/00-product/product-spec.md).

## Why This Project Exists

Many teams using AI in software delivery face the same issues:

- inconsistent prompts and guidance across contributors
- architecture drift caused by ad-hoc AI-generated changes
- weak task traceability and unclear ownership
- missing quality/security gates before shipping

This project solves that by creating a reusable governance baseline: canonical docs, role-based agent guidance, architecture analysis artifacts, progress tracking, and a quality gate script.

## What It Generates

When you run the bootstrap commands, the tool creates or updates (inside the configured output folder):

- `AI_GUIDELINES.md` with operating policies
- `docs/10-architecture/current-architecture-snapshot.md` (generated architecture evidence)
- `docs/10-architecture/architecture-brainstorm.md` (decision framework)
- `docs/ai-agents/` specialist agent role files and routing/security/autonomy/skills policies
- `docs/30-delivery-ops/agent-task-progress.md` task tracker
- `docs/30-delivery-ops/sensors-feedback-policy.md` feedback loop policy
- `docs/templates/agent-task-entry-template.md` task evidence template
- `docs/templates/sensor-feedback-report.md` sensor feedback template
- `docs/00-index/*` documentation index and inventory artifacts
- `scripts/ai-quality-gate.sh` baseline sensor runner / quality gate
- `project-context.json` (project/output metadata)

For multi-project usage, the CLI also maintains a global index at `~/.codex/ai-first/projects-index.json`.

The tool is non-destructive by default: files that already exist are preserved when using creation-oriented commands.

## Core Principles

- Clean Code is always required
- Clean Architecture is the default baseline for new projects (pragmatic, not ceremonial)
- Existing projects should be analyzed first, then improved incrementally
- Specialized styles (DDD, CQRS, event-driven, microservices) are opt-in by need, not default
- Security and quality checks are part of completion, not optional afterthoughts
- Guides tell agents how to act; sensors tell agents whether the action was good enough

## CLI Commands

- `ai-first-bootstrap help`
- `ai-first-bootstrap init`
- `ai-first-bootstrap inventory`
- `ai-first-bootstrap architecture`
- `ai-first-bootstrap index`
- `ai-first-bootstrap agents`
- `ai-first-bootstrap gate`
- `ai-first-bootstrap sensors`
- `ai-first-bootstrap all`

## Installation

### Requirements

- Python 3.10+

### Development Install

```bash
pip install -e .
ai-first-bootstrap help
```

## Usage

### Storage Strategy

By default, this tool keeps generated artifacts outside your repository:

- default (`--storage global-codex`):
  - `~/.codex/ai-first/projects/<project-id>/...`
- local (`--storage repo-local`):
  - `<project-root>/.codex/ai-first/...`
- custom (`--output-root <path>`):
  - any path you choose

This means you can run AI-first on many repositories without polluting source roots.

Important: no `.codex` runtime structure is committed by this project. The folders are created only when the user runs the CLI on their own machine.

When the output path is inside the repository (for example `--storage repo-local`), the CLI automatically updates the target project's `.gitignore` to avoid versioning AI-first artifacts.

### Run Full Bootstrap

```bash
ai-first-bootstrap all --project-root /path/to/target-project
```

### Run Specific Steps

```bash
ai-first-bootstrap architecture --project-root /path/to/target-project
ai-first-bootstrap gate --project-root /path/to/target-project
ai-first-bootstrap sensors --project-root /path/to/target-project
ai-first-bootstrap inventory --project-root /path/to/target-project
```

### Sensors Sidecar

Run sensors once:

```bash
ai-first-bootstrap sensors --project-root /path/to/target-project
```

Keep sensors running during a coding session:

```bash
ai-first-bootstrap sensors --project-root /path/to/target-project --watch
```

The sidecar reports runners such as `tests`, `lint`, `typecheck`, `semgrep`, `structure`, `cov`, and `secrets` when those tools or scripts exist in the target project. It writes a local status file under the configured AI-first output folder.

### Multi-Project Examples

```bash
# Default: separate folder per project in ~/.codex
ai-first-bootstrap all --project-root /projects/api-a --storage global-codex
ai-first-bootstrap all --project-root /projects/api-b --storage global-codex

# Keep artifacts inside repository (local only)
ai-first-bootstrap all --project-root /projects/api-a --storage repo-local

# Force custom path
ai-first-bootstrap all --project-root /projects/api-a --output-root /tmp/ai-first/api-a
```

### Module Invocation

```bash
python -m ai_first_bootstrap.cli all --project-root /path/to/target-project
```

## Recommended Workflow

### For Existing Projects

1. Run `all` (or at least `architecture`).
2. Review `docs/10-architecture/current-architecture-snapshot.md`.
3. Ask for architecture analysis before proposing structural changes.
4. Preserve the detected architecture by default; improve incrementally.

### For New Projects

1. Confirm desired architecture style with stakeholders.
2. If no specialized style is required, adopt pragmatic Clean Architecture.
3. Keep boundaries clear and add complexity only when justified.

## Open Source Contributing Standard

Contributions are welcome and expected to follow open source collaboration norms:

- keep changes focused and reviewable
- document behavior changes in relevant docs
- preserve backward compatibility when possible
- include validation evidence for non-trivial changes
- discuss architectural shifts before large refactors

If you propose new governance rules, include the rationale and expected impact.

## License

This project is licensed under the Apache License 2.0.

See [LICENSE](./LICENSE) for full terms.

## Roadmap Ideas

- richer architecture signal detection for more stacks
- optional machine-readable output (JSON reports)
- stronger policy linting in quality gate
- CI templates for governance enforcement
