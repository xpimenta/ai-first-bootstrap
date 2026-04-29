# 08 Context Engineering Policy

## Objective
Improve coding-agent outcomes by curating context intentionally, with low noise and explicit quality controls.

## Core principles
- Context is not only a prompt; it includes rules, task instructions, tools/interfaces, workspace files, and conversation state.
- Better context is usually smaller context: only load what is relevant for the active task.
- Context setup must evolve incrementally and be reviewed regularly; avoid large upfront rule packs.

## Context loading strategy
1. Human-loaded context
- Use for high-risk or ambiguous tasks that require strict control.
- Examples: architecture decisions, critical data migrations, sensitive production changes.

2. Agent-selected context
- Use for scalable execution when task classification is clear and specialist routing is in place.
- Examples: bounded feature implementation, test creation, local refactors.

3. Deterministic tool/lifecycle context
- Use mandatory hooks/checks to reduce reliance on model interpretation.
- Examples: lint, tests, contract checks, build verification.

## Mandatory operating rules
- Before execution, define:
  1. task scope,
  2. affected modules/files,
  3. done criteria,
  4. required checks.
- Default intake is chat-first (no mandatory task file).
- For non-trivial tasks, execution starts only after the 4 fields above are explicit in chat.
- For trivial low-risk tasks, lightweight execution without full intake is allowed.
- Prefer scoped rules by folder/module over broad global instructions.
- Remove or rewrite duplicated/contradictory guidance when detected.
- Keep specialist-first routing aligned with `07-routing-policy.md`.

## Quality gates (required)
- Acceptance criteria are explicit.
- Relevant tests are created/updated.
- Build and test suites pass for impacted scope.
- Human review validates architectural boundaries and trade-offs.

## Anti-patterns to avoid
- Context bloat: adding large generic instructions "just in case".
- Illusion of control: assuming rules guarantee behavior without verification.
- Conflicting guidance across files/agents.
- Delegation without explicit ownership or done criteria.

## Review cadence
- Review context/rules at least monthly or after major delivery incidents.
- Keep what demonstrably improves outcomes; remove stale or low-value guidance.
