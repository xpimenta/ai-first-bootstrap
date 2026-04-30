# Agent Task Progress

Central tracker for non-trivial tasks executed with coding agents.

Status legend:
- `planned`: scoped but not started
- `in_progress`: currently being executed
- `done`: completed with checks/evidence
- `blocked`: waiting for dependency/decision

## Task board

| task_id | title | specialist_agent | scope_owner | status | done_criteria_met | checks | sensors | feedback | updated_at |
|---|---|---|---|---|---|---|---|---|---|
| TASK-20260429-01 | Bootstrap agent governance policies | solution-architect | docs/ai-agents, AI_GUIDELINES.md | done | yes | docs review | policy approved by user | 2026-04-29 |
| TASK-20260429-02 | Add autonomy mode + security specialist workflow | solution-architect | docs/ai-agents, docs/30-delivery-ops, AI_GUIDELINES.md | done | yes | docs review | approved for trial | 2026-04-29 |
| TASK-20260429-03 | Add initial architecture brainstorm workflow | solution-architect | docs/10-architecture, AI_GUIDELINES.md, bootstrap generator | done | yes | CLI smoke + gate + temp bootstrap | requested by user | 2026-04-29 |
| TASK-20260429-04 | Add current architecture snapshot for existing projects | solution-architect | docs/10-architecture, CLI architecture command, quality gate | done | yes | CLI smoke + gate + temp bootstrap | requested by user | 2026-04-29 |
| TASK-20260429-05 | Clarify new vs existing architecture defaults | solution-architect | AI_GUIDELINES.md, docs/10-architecture, bootstrap generator | done | yes | py_compile + gate + temp bootstrap | requested by user | 2026-04-29 |
| TASK-20260429-06 | Add reusable skills policy and catalog | solution-architect | docs/ai-agents, AI_GUIDELINES.md, bootstrap generator | done | yes | py_compile + gate + temp bootstrap | requested by user | 2026-04-29 |

## Task details

### TASK-20260429-01
- Intake reference:
  - Scope (in): define specialist-first routing + context engineering + chat-first intake policy
  - Scope (out): pipeline automation and CI hooks
  - Ownership: documentation files only
  - Done criteria: policies explicit in project docs and linked from main guidelines
  - Required checks: internal consistency across docs
- Execution notes:
  - Added routing policy and context engineering policy.
  - Added chat-first intake rule for non-trivial work.
- Feedback and evidence:
  - Outcome: accepted by requestor during session.
  - Evidence: `AI_GUIDELINES.md`, `docs/ai-agents/07-routing-policy.md`, `docs/ai-agents/08-context-engineering-policy.md`.
  - Follow-up: add CI/automation checks for policy compliance.

## How to use
1. Add a new row in the task board when a non-trivial task is accepted.
2. Update status during execution (`planned` -> `in_progress` -> `done`/`blocked`).
3. Fill the task detail section before marking as `done`.
4. Capture objective feedback and check evidence.

### TASK-20260429-02
- Intake reference:
  - Scope (in): define Step vs Auto policy and a security-specialist workflow
  - Scope (out): CI automation and tool-specific scanners
  - Ownership: governance docs only
  - Done criteria: policies documented and linked from AI guidelines
  - Required checks: internal consistency and non-conflicting rules
- Execution notes:
  - Added autonomy mode matrix and stop/escalation conditions.
  - Added Security Reviewer specialist with checklist and severity exit criteria.
- Feedback and evidence:
  - Outcome: accepted for use and iterative tuning.
  - Evidence: `AI_GUIDELINES.md`, `docs/ai-agents/09-autonomy-mode-policy.md`, `docs/ai-agents/10-security-reviewer.md`.
  - Follow-up: connect to scanner/tooling in CI.

### TASK-20260429-03
- Intake reference:
  - Scope (in): add an initial architecture brainstorm workflow and references area; update current docs, bootstrap generator, and quality gate.
  - Scope (out): implement project-specific architecture enforcement rules or ADR automation.
  - Ownership: documentation files, `src/ai_first_bootstrap/cli.py`, and `scripts/ai-quality-gate.sh`.
  - Done criteria: brainstorm is documented, linked from main guidelines, generated for future bootstraps, and checked by the gate.
  - Required checks: CLI smoke test and quality gate.
- Execution notes:
  - Added architecture brainstorm workflow with decision inputs, candidate styles, required output, escalation triggers, and references area.
  - Updated bootstrap generator so new projects receive the same workflow.
  - Fixed `cmd_all` ordering so inventory runs after generated docs are created.
- Feedback and evidence:
  - Outcome: completed.
  - Evidence: `PYTHONPATH=src python3 -m ai_first_bootstrap.cli help`, `bash scripts/ai-quality-gate.sh`, `PYTHONPATH=src python3 -m ai_first_bootstrap.cli all --root /private/tmp/ai-first-bootstrap-verification-clean-20260429-001`, `bash /private/tmp/ai-first-bootstrap-verification-clean-20260429-001/scripts/ai-quality-gate.sh`.

### TASK-20260429-04
- Intake reference:
  - Scope (in): add a generated current architecture snapshot for existing projects and make AI analysis of the current structure an explicit step before target architecture decisions.
  - Scope (out): full semantic code analysis, automated ADR authoring, and project-specific dependency enforcement.
  - Ownership: `src/ai_first_bootstrap/cli.py`, architecture docs, README, quality gate, and generated snapshot.
  - Done criteria: CLI exposes an `architecture` command, `all` generates the snapshot, docs require AI analysis of the current structure, and gate validates the snapshot exists.
  - Required checks: CLI smoke test, current-project gate, clean temp bootstrap, temp-project gate.
- Execution notes:
  - Added `docs/10-architecture/current-architecture-snapshot.md` as generated evidence.
  - Added deterministic scanning for stack signals, project files, source file samples, .NET project references, architecture path signals, and an AI analysis prompt.
  - Updated the brainstorm flow so existing projects start by classifying the architecture already implemented.
- Feedback and evidence:
  - Outcome: completed.
  - Evidence: `PYTHONPATH=src python3 -m ai_first_bootstrap.cli architecture --root .`, `PYTHONPATH=src python3 -m ai_first_bootstrap.cli help`, `bash scripts/ai-quality-gate.sh`, `PYTHONPATH=src python3 -m ai_first_bootstrap.cli all --root /private/tmp/ai-first-bootstrap-architecture-existing-20260429-001`, `bash /private/tmp/ai-first-bootstrap-architecture-existing-20260429-001/scripts/ai-quality-gate.sh`.

### TASK-20260429-05
- Intake reference:
  - Scope (in): clarify default architecture behavior for new vs existing projects.
  - Scope (out): change generated project code structure or add interactive CLI prompts.
  - Ownership: architecture governance docs, generated snapshot prompt, README, and bootstrap generator templates.
  - Done criteria: docs state Clean Code baseline, pragmatic Clean Architecture default for new application projects, opt-in specialized styles, and preserve-detected-architecture default for existing projects.
  - Required checks: Python compile check, quality gate, clean temp bootstrap, and content verification.
- Execution notes:
  - Updated policy so DDD, CQRS, event-driven, and microservices require explicit user request or documented justification.
  - Updated existing-project flow to ask for user recommendation before applying any target architecture.
  - Updated new-project flow to ask for desired architecture and default to Clean Code + pragmatic Clean Architecture.
- Feedback and evidence:
  - Outcome: completed.
  - Evidence: `PYTHONPYCACHEPREFIX=/private/tmp/ai-first-bootstrap-pycache PYTHONPATH=src python3 -m py_compile src/ai_first_bootstrap/cli.py`, `bash scripts/ai-quality-gate.sh`, `PYTHONPATH=src python3 -m ai_first_bootstrap.cli all --root /private/tmp/ai-first-bootstrap-new-existing-flow-20260429-001`, `bash /private/tmp/ai-first-bootstrap-new-existing-flow-20260429-001/scripts/ai-quality-gate.sh`.

### TASK-20260429-06
- Intake reference:
  - Scope (in): add policy and catalog for using, researching, approving, and installing reusable skills.
  - Scope (out): actually install external skills or validate third-party skill repositories.
  - Ownership: `AI_GUIDELINES.md`, `docs/ai-agents`, task template, index/catalog docs, quality gate, and bootstrap generator.
  - Done criteria: agents are instructed to reuse skills before creating workflows from scratch, missing skill needs are tracked, and bootstrapped projects include the policy/catalog.
  - Required checks: Python compile check, quality gate, clean temp bootstrap, and content verification.
- Execution notes:
  - Added `11-skills-usage-policy.md` with selection, sourcing, lifecycle, and evidence rules.
  - Added `12-skills-catalog.md` with initial desired skills for brainstorm, DDD, CQRS, event storming, ADR, and Clean Architecture for .NET.
  - Updated task intake/evidence to record skills considered, used, installed/adapted, and skill evidence.
- Feedback and evidence:
  - Outcome: completed.
  - Evidence: `PYTHONPYCACHEPREFIX=/private/tmp/ai-first-bootstrap-pycache PYTHONPATH=src python3 -m py_compile src/ai_first_bootstrap/cli.py`, `bash scripts/ai-quality-gate.sh`, `PYTHONPATH=src python3 -m ai_first_bootstrap.cli all --root /private/tmp/ai-first-bootstrap-skills-flow-20260429-001`, `bash /private/tmp/ai-first-bootstrap-skills-flow-20260429-001/scripts/ai-quality-gate.sh`.
