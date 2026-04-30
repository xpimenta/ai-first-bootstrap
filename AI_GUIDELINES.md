# AI Guidelines - Project (v1)

## Objective
Standardize AI usage to improve code quality, architectural consistency, and maintainability.

## Architecture decision policy (mandatory)
- Clean Code is mandatory for every project.
- Clean Architecture is the default baseline for new application projects, applied pragmatically without unnecessary folders, interfaces, or ceremony.
- For a new project, ask the user for the desired architecture style before implementation.
- If the user does not request DDD, CQRS, event-driven architecture, microservices, or another specialized style, do not introduce those patterns by default.
- For an existing project, generate and review the current architecture snapshot before proposing architecture changes.
- For an existing project, ask whether the user has an architecture recommendation; if not, follow the default existing-project policy: preserve the detected architecture, apply Clean Code and Clean Architecture principles incrementally, and avoid rewrites.
- Select the simplest architecture that fits the domain complexity, team maturity, delivery needs, and expected evolution.
- Use hybrid architecture deliberately when modules have different complexity levels.

Reference: `docs/10-architecture/current-architecture-snapshot.md`
Reference: `docs/10-architecture/architecture-brainstorm.md`

## Layering rules
- Business rules belong in Domain and/or Application orchestration.
- Controllers/DTOs/Repositories must not contain business rules.
- BFF must not centralize write business rules.
- DDD, CQRS, event-driven architecture, and microservices must be explicitly requested by the user or justified by the brainstorm output/ADR.

## Agent flow
1. Solution Architect
2. Spec Analyst
3. Developer
4. Test
5. Platform & Delivery
6. Security Reviewer
7. Code Reviewer

## Agent routing policy (mandatory)
- Always prioritize the most specialized agent for the prompt and affected module.
- Use the default/general agent only for fallback or final orchestration/integration.
- When two agents are both plausible, select by this order:
  1. Scope adherence to the prompt and use case
  2. Ownership of affected folder/module
  3. Lower architectural risk (boundaries, coupling, maintainability)
  4. Historical success for similar task types
- For parallel execution, assign explicit non-overlapping ownership (files/folders) per agent.
- Every delegated task must define "done" criteria (expected behavior + required checks/tests).

Reference: `docs/ai-agents/07-routing-policy.md`

## Skills usage policy (mandatory)
- Before non-trivial work, check whether the task matches an available skill or the user explicitly named one.
- If a skill applies, read its `SKILL.md` and follow the relevant workflow.
- Use the smallest applicable set of skills; do not load skills just in case.
- Prefer reusing, installing, or adapting an approved skill over recreating established workflows from scratch.
- Track desired, candidate, approved, installed, rejected, and deprecated skills in the skills catalog.
- Skills support execution but do not override architecture, security, autonomy, routing, or explicit user instructions.
- Record skills used in task evidence for non-trivial work.

Reference: `docs/ai-agents/11-skills-usage-policy.md`
Reference: `docs/ai-agents/12-skills-catalog.md`

## Codex-guided bootstrap policy
- The preferred onboarding path is a dedicated `ai-first-bootstrap-runner` skill executed through Codex.
- The skill should guide the user step by step, explain what will be created, and show the selected storage strategy before running commands.
- `global-codex` must be presented as the default recommendation because it keeps AI-first artifacts outside the project repository, supports multiple projects cleanly, and reduces accidental commits.
- `repo-local` should be used only when the user explicitly wants project-local context and accepts `.gitignore` updates.
- A custom output path is appropriate when teams have a managed local workspace, shared development image, or strict filesystem policy.
- The skill may run CLI scripts autonomously only after scope, target project root, storage strategy, and stop conditions are clear.
- The skill must show the resulting paths, generated artifacts, checks executed, and any manual follow-up needed.
- The skill must stop and ask before modifying repository files beyond `.gitignore` or before running commands with network or installation impact.

## Context engineering policy (mandatory)
- Treat context as a system: project rules + task instructions + available tools/interfaces + relevant code.
- Keep context minimal and relevant for the current task; avoid loading broad, generic, or duplicated guidance.
- Build context incrementally: start with lean rules and add only what improves outcomes measurably.
- Define clearly who loads context for each workflow:
  1. Human-triggered context for high-control tasks.
  2. Agent-selected context for scalable automation.
  3. Tool/lifecycle deterministic context for mandatory checks.
- Do not assume instructions are deterministic guarantees; enforce quality with explicit gates.

Reference: `docs/ai-agents/08-context-engineering-policy.md`

## Sensors feedback policy (mandatory)
- Guides tell agents how to act. Sensors tell agents whether the action was good enough.
- Every non-trivial task must define the required sensors before execution starts.
- Agents must record which sensors were planned, executed, skipped, passed, and failed.
- Required sensors can include static analysis, build, tests, coverage, security scans, review agents, runtime checks, browser checks, and governance checks.
- A task is not `done` when required sensors fail without explicit risk acceptance.
- Use `scripts/ai-quality-gate.sh` as the baseline sensor runner when no project-specific runner exists.
- Use `ai-first-bootstrap sensors --watch` as the local sensors sidecar during coding sessions when continuous feedback is useful.
- Use `docs/templates/sensor-feedback-report.md` when sensor output needs structured task evidence.
- Prefer fast sensors during coding, medium sensors before completion, and heavy sensors for PR, scheduled, or critical-change workflows.

Reference: `docs/30-delivery-ops/sensors-feedback-policy.md`
Reference: `docs/templates/sensor-feedback-report.md`

## Task intake protocol (chat-first, mandatory for non-trivial work)
- Do not require a file/template for task intake by default.
- For non-trivial implementation tasks, collect these 4 fields in chat before execution:
  1. Scope (in/out)
  2. Ownership (agent/module/folder boundaries)
  3. Done criteria (expected observable result)
  4. Required checks (build/tests/lint/contracts as applicable)
- Also identify applicable skills, when any exist.
- If any field is missing or conflicting, clarify before coding.
- Exception: trivial low-risk tasks can proceed without full intake.

## Task progress tracking (mandatory for non-trivial work)
- Track non-trivial tasks in `docs/30-delivery-ops/agent-task-progress.md`.
- Use one row per task and keep status up to date: `planned`, `in_progress`, `done`, `blocked`.
- Register execution feedback and check evidence before closing a task.
- Use `docs/templates/agent-task-entry-template.md` as the standard entry format.

## Autonomy mode policy (Step vs Auto)
- Choose execution mode using `docs/ai-agents/09-autonomy-mode-policy.md`.
- `Step` mode is mandatory for high-risk, ambiguous, or cross-boundary changes.
- `Auto` mode is allowed only for well-scoped, low-risk tasks with reliable checks.
- Any `Auto` run must define stop conditions and rollback/escalation criteria.

## Security workflow policy (mandatory)
- Security concerns must route to specialist-first security review using `docs/ai-agents/10-security-reviewer.md`.
- For internet-facing, auth, data access, or dependency changes, run security checks before final approval.
- A task is not `done` if critical/high security findings remain unresolved without explicit risk acceptance.

## Trust policy
AI output moves forward only when acceptance criteria are explicit, sensors/checks are executed and recorded, tests are updated when needed, build/tests pass, and human review approves.
