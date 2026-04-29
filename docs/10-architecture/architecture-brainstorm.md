# Initial Architecture Brainstorm

## Objective
Ensure the first architecture conversation chooses the right architecture style for the project context instead of assuming a specialized model.

The goal is to select the simplest architecture that preserves maintainability, testability, clear boundaries, and room for evolution.

## Baseline Policy
- Clean Code is mandatory for every project.
- Clean Architecture is the default baseline for new application projects, applied pragmatically.
- DDD, CQRS, event-driven architecture, microservices, and other specialized styles are opt-in for new projects unless there is a clear documented force.
- Existing projects should not be rewritten to the default architecture automatically.
- For existing projects, preserve the detected architecture by default and improve boundaries incrementally.

## When to Use
- New project bootstrap.
- Existing project bootstrap after reviewing `docs/10-architecture/current-architecture-snapshot.md`.
- Major feature or module with uncertain boundaries.
- Refactor that changes ownership, dependencies, persistence, integration, or deployment shape.
- Any request where the user mentions architecture, DDD, CQRS, Clean Architecture, layering, modularity, microservices, BFF, or bounded contexts.

## Conversation Flow
1. Identify whether this is a new project or an existing project.
2. For an existing project, generate `docs/10-architecture/current-architecture-snapshot.md`.
3. For an existing project, ask the AI/Solution Architect to analyze the current structure and classify the architecture that exists today.
4. For an existing project, ask the user: "Do you have an architecture recommendation, or should we follow the default existing-project policy?"
5. For a new project, ask the user for the desired architecture style before implementation.
6. If the user gives no specialized style for a new project, use Clean Code + pragmatic Clean Architecture as the default.
7. Clarify the product and business goal.
8. Identify the expected complexity of the domain rules.
9. Map main actors, workflows, and data ownership.
10. Identify read/write differences, reporting needs, and consistency requirements.
11. Surface operational constraints: team size, delivery speed, deployment, observability, and hosting.
12. Review existing systems, links, codebases, and documentation that should influence the decision.
13. Compare candidate architecture styles and reject unnecessary complexity explicitly.
14. Record the selected architecture style, trade-offs, and open risks.

## Decision Inputs
Capture these points before recommending an architecture:

| Area | Questions |
|---|---|
| Domain complexity | Are business rules rich, changing, or safety-critical? |
| Workflow shape | Are use cases mostly CRUD, process-heavy, collaborative, or integration-heavy? |
| Read/write model | Do reads need different projections, performance, denormalization, or composition? |
| Consistency | Is eventual consistency acceptable, or is strong transactional consistency required? |
| Boundaries | Are there clear subdomains, bounded contexts, or ownership boundaries? |
| Team and delivery | Who will maintain it, and how much architecture ceremony can the team sustain? |
| Existing references | Which existing projects, docs, and links should be used as knowledge base? |

## Default Decisions

| Scenario | Default |
|---|---|
| New application project, no specialized architecture requested | Clean Code + pragmatic Clean Architecture. |
| New project with explicit DDD/CQRS/Event-driven/Microservices request | Use the requested style only where it is justified by business/domain forces. |
| Existing project, no architecture recommendation from user | Preserve detected architecture, improve incrementally, and avoid rewrites. |
| Existing project with user recommendation | Compare recommendation against current architecture, risk, cost, and migration path before applying. |

## Candidate Styles

| Style | Good fit | Avoid when |
|---|---|---|
| Simple layered architecture | CRUD-heavy apps, small teams, low domain complexity, fast delivery needs. | Domain rules are spread across workflows and likely to grow. |
| Clean Architecture / ports and adapters | Need clear dependency direction, testability, replaceable infrastructure, and use-case orchestration. | It creates folders, interfaces, and indirection without real boundary pressure. |
| Modular monolith | Multiple business areas need boundaries, but one deployable unit is still enough. | Teams require independent deployment or scaling per module now. |
| DDD tactical patterns | Aggregates, invariants, domain language, and lifecycle rules matter. | The system is mostly CRUD or terminology is not yet understood. |
| CQRS | Read and write needs are materially different, or projections/reporting require separate models. | Reads and writes are simple enough to share the same model safely. |
| Event-driven architecture | Cross-boundary workflows, integrations, auditability, and asynchronous reactions are core. | The team cannot operate messaging, retries, idempotency, and observability well. |
| Microservices | Independent deployment, scaling, ownership, and failure isolation are already necessary. | The real problem is code organization inside one product. |

## Recommendation Rules
- Start from the least complex viable style and add structure only when a real force requires it.
- DDD is a modeling choice driven by domain complexity, not a default folder structure.
- CQRS is justified by different read/write needs, not by preference.
- Clean Architecture is useful when dependency direction and testability matter; it should not become ceremony.
- A BFF may compose reads for the UI, but it must not become the owner of write business rules.
- Architecture can be hybrid: for example, layered CRUD for simple modules and DDD/CQRS only for complex modules.

## Required Output
The brainstorm must end with:

| Field | Content |
|---|---|
| Project mode | New project or existing project. |
| User recommendation | Desired architecture or "default". |
| Current architecture | What exists today, based on the generated snapshot and code review. |
| Selected style | Example: layered, modular monolith, Clean Architecture, DDD, CQRS, hybrid. |
| Reasoning | Why this style fits the current project forces. |
| Explicit non-goals | Patterns intentionally not used yet. |
| Boundaries | Modules, contexts, layers, dependencies, and ownership. |
| Read/write approach | Shared model, separate read models, projections, or BFF composition. |
| Risks and trade-offs | Complexity, team learning curve, deployment, consistency, maintainability. |
| Validation | Tests, architecture checks, review criteria, and future decision triggers. |

## References and Knowledge Base
Reserve this section for external links, existing projects, documentation, and examples used to guide the decision.

| Reference | Link | Type | Why it matters | Notes |
|---|---|---|---|---|
| TBD | TBD | Existing project / docs / article / repo | TBD | TBD |

## Escalation Triggers
Reopen the architecture decision when:

- Business rules become harder to keep in one model.
- Reads need projections, denormalization, or cross-module composition.
- Modules start changing for unrelated reasons.
- Tests become expensive because boundaries are unclear.
- Infrastructure concerns leak into use cases or domain logic.
- A new reference project or documentation link changes the decision context materially.

---
Last validation: 2026-04-29
Owner: Solution Architect
Status: Active
