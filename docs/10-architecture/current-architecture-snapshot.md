# Current Architecture Snapshot

## Objective
Capture the current structure of an existing project before selecting or changing the architecture.

This file is generated evidence. It is not the final architecture decision.

## Generated Metadata
- Generated at: 2026-04-29
- Project root: `/Users/xpimenta/Projects/ai-first-bootstrap`
- Total scanned files: 29
- Ignored directories: .angular, .git, .idea, .next, .pytest_cache, .terraform, .venv, .vscode, __pycache__, bin, build, coverage, dist, node_modules, obj

## Detected Stack Signals
- `Python`
- `Project documentation`

## Top-Level Structure
- `AI_GUIDELINES.md`
- `README.md`
- `docs/`
- `pyproject.toml`
- `scripts/`
- `src/`
- `tests/`

## Project and Configuration Files

### .NET Solutions
None detected.

### .NET Projects
None detected.

### Node Packages
None detected.

### Docker Files
None detected.

### Other Relevant Config
- `pyproject.toml`

## Source File Sample
- `src/ai_first_bootstrap/__init__.py`
- `src/ai_first_bootstrap/cli.py`

## .NET Project References
| Source project | Referenced project |
|---|---|
| None detected | None detected |

## Architecture Signals From Paths
These are structural hints only. The AI must inspect code behavior before making a final judgment.

| Signal | Examples |
|---|---|
| Automated tests | `tests/test_smoke.md` |

## AI Analysis Step
Before proposing target architecture, ask the AI/Solution Architect to analyze this snapshot and the relevant code.

Recommended prompt:

```text
Analyze the current project structure using `docs/10-architecture/current-architecture-snapshot.md` and the relevant source files.

First describe the architecture that is actually implemented today. Identify layers, modules, boundaries, dependencies, read/write separation, domain model signals, infrastructure coupling, and test coverage signals.

Then classify the current architecture using pragmatic terms such as simple layered architecture, Clean Architecture, modular monolith, DDD tactical patterns, CQRS, event-driven architecture, microservices, or hybrid.

After the analysis, ask the user whether they have an architecture recommendation or whether the default existing-project policy should be followed.

Default existing-project policy: preserve the detected architecture, apply Clean Code and Clean Architecture principles incrementally, and avoid rewrites unless explicitly approved.

Do not recommend a target architecture until you have explained the current architecture, risks, trade-offs, evidence from the codebase, and the user's architecture recommendation/default choice.

End with: current architecture classification, evidence, risks, gaps, and whether a new architecture brainstorm/ADR is required.
```

## Human Confirmation
Use this section after the AI analysis.

| Field | Answer |
|---|---|
| Current architecture accepted by user? | TBD |
| User architecture recommendation | TBD |
| Follow default existing-project policy? | TBD |
| Target architecture change needed? | TBD |
| ADR required? | TBD |
| Reference links added? | TBD |

## References and Knowledge Base
Add existing project links, repositories, documentation, diagrams, or articles that should influence the analysis.

| Reference | Link | Type | Why it matters | Notes |
|---|---|---|---|---|
| TBD | TBD | Existing project / docs / article / repo | TBD | TBD |

---
Last generated: 2026-04-29
Owner: Solution Architect
Status: Generated
