# Sensors Feedback Policy

## Objective

Create an explicit feedback loop for AI-assisted work.

Guides tell agents how to act. Sensors tell agents whether the action was good enough.

## Core Flow

```text
Guides -> Agent executes -> Sensors evaluate -> Agent corrects -> Review finalizes
```

## Sensor Types

| Sensor type | Purpose | Examples |
|---|---|---|
| Static sensors | Find structural, style, type, dependency, and security issues before runtime. | linters, formatters, `tsc`, Roslyn analyzers, Semgrep, gitleaks |
| Test sensors | Validate behavior and regression risk. | unit tests, integration tests, coverage, mutation testing |
| Review sensors | Evaluate design, architecture, standards, and maintainability. | Code Reviewer, Security Reviewer, Solution Architect |
| Runtime sensors | Catch execution failures and operational behavior. | logs, exceptions, smoke tests, health checks |
| Browser sensors | Validate user-visible flows. | Playwright, login flow, form submit, navigation checks |
| Governance sensors | Verify AI-first process discipline. | spec present, done criteria present, required checks run, `.codex` ignored |

## Required Policy

- Every non-trivial task must define which sensors are required before execution starts.
- Agents must record which sensors were used and what each sensor reported.
- A task is not `done` when required sensors fail without explicit risk acceptance.
- Fast sensors should run during coding sessions when available.
- Medium sensors should run before finalizing task work.
- Heavy sensors may run in PR, scheduled, or critical-change workflows.

## Sensor Cost Classes

| Cost | When to run | Examples |
|---|---|---|
| Fast | During coding and before agent handoff. | format check, `tsc --noEmit`, gitleaks, focused lint |
| Medium | Before marking work complete. | build, unit tests, coverage, dependency boundary checks |
| Heavy | PR, nightly, or critical modules. | mutation testing, full Semgrep packs, SonarQube, browser suites |

## First Sensor Runner

`scripts/ai-quality-gate.sh` is the first baseline sensor runner.

It should:

- check governance files
- run available build/test/static sensors without installing new tools
- produce a sensor feedback report
- return a non-zero exit code when required sensors fail
- keep generated reports out of version control unless a team explicitly promotes one as task evidence

## Sensors Sidecar Mode

`ai-first-bootstrap sensors --watch` runs a local sidecar during coding sessions.

The sidecar repeats available sensors on intervals and prints a compact status table:

| Runner | Purpose |
|---|---|
| `tests` | Runs project tests when a test script or .NET project is detected. |
| `lint` | Runs the package lint script when available. |
| `typecheck` | Runs TypeScript type checks when configured. |
| `semgrep` | Runs Semgrep when installed. |
| `structure` | Runs dependency boundary checks when dependency-cruiser is configured. |
| `cov` | Runs coverage when a coverage script exists. |
| `secrets` | Runs gitleaks when installed. |

Sidecar mode is a coding-session feedback loop. It should not install tools automatically. Missing tools or scripts are reported as `skip` with a reason.

## Required Evidence

For non-trivial work, task evidence must include:

- sensors planned
- sensors executed
- passing results
- failing results
- skipped sensors and reason
- blocking findings
- non-blocking findings
- correction taken or next action

---
Last validation: 2026-04-29
Owner: Platform & Delivery
Status: Active
