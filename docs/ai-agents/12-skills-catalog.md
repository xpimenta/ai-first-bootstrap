# 12 Skills Catalog

## Objective
Track reusable skills that can accelerate agent work and reduce custom prompt/workflow creation from scratch.

Use this catalog for skills already installed, skills to research, and skills rejected after review.

## Catalog

| Skill need | Skill name/source | Status | Link/source | Applies to | Why it matters | Review notes |
|---|---|---|---|---|---|---|
| Codex-guided project bootstrap | ai-first-bootstrap-runner | desired | This repository | First-time setup, multi-project context creation, storage strategy selection | Lets Codex guide the user through setup, recommend `global-codex`, run scripts, validate artifacts, and explain next steps. | Should stop before repository changes beyond `.gitignore`, network installation, destructive commands, or unclear permissions. |
| Sensor execution and feedback | sensor-runner | desired | This repository | Running quality gates, sidecar mode, collecting sensor feedback, preparing correction loops | Turns checks into structured feedback so agents can correct work before final review. | May start as part of `ai-first-bootstrap-runner`; should avoid installing tools without explicit approval. |
| Architecture brainstorm facilitation | TBD | desired | TBD | Initial discovery, architecture choice, trade-off mapping | Avoids recreating brainstorm steps and prompts manually. | Search curated/internal skills first. |
| DDD modeling | TBD | desired | TBD | Bounded contexts, aggregates, ubiquitous language, invariants | Reuses established DDD discovery and modeling workflows. | Must not force DDD into CRUD modules. |
| CQRS design | TBD | desired | TBD | Read/write separation, command/query handlers, projections | Helps decide when CQRS is justified and how to keep it scoped. | Must require business/technical justification. |
| Event storming / event-driven design | TBD | desired | TBD | Domain events, workflows, integration boundaries | Supports collaborative workflow discovery and async design. | Must include operational risk checks. |
| ADR writing | TBD | desired | TBD | Architecture decision records | Keeps decisions concise, comparable, and traceable. | Should integrate with `docs/90-adr`. |
| Clean Architecture for .NET | TBD | desired | TBD | New .NET apps, refactors, dependency boundaries | Provides pragmatic project structure and dependency rules. | Must avoid unnecessary abstractions. |

## Review Checklist
- Source is trusted enough for project use.
- License allows use.
- Skill is focused and not a broad prompt dump.
- Skill instructions are compatible with `AI_GUIDELINES.md`.
- Skill does not bypass security, architecture, or testing policies.
- Scripts/tools referenced by the skill are reviewed before execution.
- Skill has clear trigger conditions and expected output.

## How to Update
1. Add a row when a capability gap is identified.
2. Move status from `desired` to `candidate` when a concrete skill/source is found.
3. Move to `approved` or `rejected` after review.
4. Move to `installed` only when the skill is available in the agent runtime.
5. Add evidence or notes when a skill is used in a non-trivial task.

---
Last validation: 2026-04-29
Owner: Solution Architect
Status: Active
