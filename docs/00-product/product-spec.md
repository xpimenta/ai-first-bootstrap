# Product Specification: AI-First Technical Standards System

## 1. Vision

`ai-first-bootstrap` helps software teams keep technical standards, architecture decisions, delivery discipline, and AI-agent execution consistent across projects.

The goal is not just to use AI to write code. The goal is to create a practical layer of technical memory and execution guidance that understands how a team works, which standards matter, which decisions were already made, and how a request should move from idea to specification, implementation, testing, review, and learning.

The first user is an individual maintainer validating the flow in real projects. Over time, the same system should help teams onboard developers, especially juniors, by making implicit technical standards explicit and easy to follow.

## 2. Problem

Development teams often lose consistency because standards live in scattered places: conversations, pull request comments, personal memory, old examples, or undocumented architectural choices.

This creates recurring problems:

- inconsistent architecture across projects
- code that does not follow team standards
- slow onboarding for new developers
- weak or ambiguous specifications before implementation
- technical decisions that are hard to find later
- review rework caused by preventable misunderstandings
- difficulty keeping several projects at the same quality level

This project reduces those problems by generating a local AI-first operating layer for each project: standards, architecture context, agent roles, task evidence, quality gates, and curated learning.

## 3. Product Objective

Create a spec-driven system for software projects, powered by local project context and specialist AI agents, capable of:

- turning vague ideas into clear technical specs
- consulting team and project standards before planning or coding
- guiding specialist agents through explicit responsibilities
- supporting Codex as the code execution environment
- reviewing implementation against specs and standards
- preserving useful knowledge between tasks and projects
- making onboarding easier through explicit standards and examples
- keeping local AI artifacts outside the source repository by default

## 4. Product Thesis

The value of the system is not an agent that writes code.

The value is a repeatable technical standards system that:

- understands the team's standards
- turns those standards into actionable instructions
- guides agents before they act
- verifies whether the result followed the intended standard
- improves the knowledge base as real projects evolve

In short, `ai-first-bootstrap` should behave like a technical standards operating layer for teams using AI-assisted development.

## 5. Core Principles

- Standards must be explicit, not hidden in someone's memory.
- Specs are work contracts.
- Agents must consult standards before acting.
- Review must compare intent, implementation, tests, and standards.
- Memory must be curated, not merely accumulated.
- Automation comes after clarity.
- Humans continue approving important product, architecture, and risk decisions.
- Runtime AI context should live in the user's local `.codex` area by default.
- Repository changes should be intentional and limited to project code or deliberately exported standards.

## 6. External Inspiration Policy

Articles, tools, frameworks, and external case studies can influence the product, but they are inputs, not anchors.

An external idea should be added only when it clearly improves one of the product's core goals:

- better specs
- better standards adherence
- better agent role clarity
- better review quality
- better local context management
- better curated memory
- better multi-project operation

External ideas should not be adopted when they mainly add dashboard complexity, orchestration ceremony, vendor lock-in, or behavior that does not help the first MVP.

## 7. Scope

Initial scope:

- project context bootstrap
- technical standards documentation
- architecture snapshot and architecture decision workflow
- spec-driven task intake
- specialist agent guidance
- test and review guidance
- quality gate scaffolding
- curated knowledge and skills catalog
- multi-project local context management

Out of scope for the initial product:

- training foundation models
- replacing human technical approval
- running business/customer operations
- autonomous web browsing as a core feature
- building a full agent dashboard/control-plane product
- forcing every project to commit generated AI artifacts

## 8. Runtime Context Model

The default model is local-first.

Generated AI-first artifacts should live in the user's Codex workspace, not inside the target project repository:

```text
~/.codex/
└─ ai-first/
   ├─ projects-index.json
   └─ projects/
      └─ <project-id>/
         ├─ project-context.json
         ├─ AI_GUIDELINES.md
         ├─ docs/
         │  ├─ 00-index/
         │  ├─ 10-architecture/
         │  ├─ 30-delivery-ops/
         │  ├─ ai-agents/
         │  └─ templates/
         └─ scripts/
```

Optional modes:

- `repo-local`: create artifacts inside `<project-root>/.codex/ai-first/`
- `custom-output-root`: create artifacts in a user-provided path
- future export: copy selected, reviewed standards into the repository when the team wants them versioned

When artifacts are generated inside a repository, the CLI must ensure `.gitignore` prevents accidental versioning.

## 9. Multi-Project Model

Each project receives a stable `project_id` based on the project name and path hash.

The global index stores:

- project id
- project root
- output root
- storage strategy
- last update timestamp

This allows one user to run `ai-first-bootstrap` across many repositories while keeping each project's context isolated.

Cross-project learning should be deliberate. A future version may support shared team standards, but project-specific context must remain separate by default.

## 10. Specialist Agents

### Product / Spec Analyst

Turns an unclear request into a clear spec.

Responsibilities:

- clarify business and user context
- define scope and non-scope
- write acceptance criteria
- identify ambiguity
- define expected behavior

### Solution Architect

Turns the spec into a technical approach.

Responsibilities:

- inspect current architecture
- consult project standards
- identify affected modules
- propose the smallest viable architecture change
- list trade-offs, risks, and open questions

### Developer

Implements the approved spec.

Responsibilities:

- follow the spec and architecture guidance
- keep changes incremental
- respect existing project patterns
- avoid unrelated refactors
- record relevant implementation decisions

### Test Agent

Validates behavior and regression risk.

Responsibilities:

- propose test scenarios
- create or update tests
- run required checks
- identify coverage gaps
- validate acceptance criteria

### Security Reviewer

Reviews security-sensitive changes.

Responsibilities:

- inspect authentication, authorization, data access, dependencies, and input handling
- identify critical/high risks before completion
- require explicit risk acceptance for unresolved severe findings

### Code Reviewer

Reviews adherence to spec and standards.

Responsibilities:

- compare implementation against the spec
- compare implementation against standards and architecture rules
- identify inconsistencies and missing tests
- block completion when objective criteria fail

### Knowledge Curator

Turns useful outcomes into reusable knowledge.

Responsibilities:

- record architectural decisions
- extract recurring patterns
- maintain examples and learning notes
- suggest standards updates
- keep memory useful and concise

## 11. Spec-Driven Workflow

Recommended flow for non-trivial work:

1. Human describes the request.
2. Product / Spec Analyst turns the request into a clear spec.
3. Solution Architect proposes the technical approach.
4. Human approves or adjusts the spec and approach.
5. Developer implements the change.
6. Test Agent creates or updates tests.
7. Security Reviewer checks security-sensitive changes.
8. Code Reviewer validates adherence to spec and standards.
9. Human reviews the final result.
10. Knowledge Curator records useful learning.

Important rule: meaningful implementation should not start without a minimally clear spec, scope, ownership, done criteria, and required checks.

## 12. Blocking Criteria

A task should not be marked done when:

- acceptance criteria are undefined or unmet
- required checks were not run without explanation
- tests are missing for changed behavior without justification
- architecture boundaries were changed without approval
- business rules moved into the wrong layer
- security critical/high findings remain unresolved without explicit risk acceptance
- implementation includes unrelated refactors or hidden scope expansion
- generated local artifacts would be accidentally committed

## 13. Sensors And Feedback

Guides tell agents how to act. Sensors tell agents whether the action was good enough.

`ai-first-bootstrap` should generate not only instructions, but also feedback mechanisms that help agents correct work before it reaches human review or production.

Baseline sensors should include:

- governance checks for required AI-first files
- static checks such as build, lint, typecheck, analyzers, gitleaks, or Semgrep
- test checks such as unit tests, integration tests, coverage, or mutation testing
- review checks through specialist agents
- runtime checks through logs, smoke tests, and health checks
- browser checks for user-facing flows when applicable

The first implementation is `scripts/ai-quality-gate.sh`, which acts as a baseline sensor runner and produces a sensor feedback report.

The next implementation is Sensors Sidecar Mode:

```bash
ai-first-bootstrap sensors --project-root <project-root> --watch
```

Sidecar mode runs lightweight feedback continuously during a coding session. It should show current status for available project sensors such as tests, lint, typecheck, Semgrep, dependency structure checks, coverage, and secret scanning.

The sidecar is not the product's core orchestrator. It is a local feedback companion that makes sensor results visible while Codex or a developer is changing code.

## 14. Knowledge And Skills

Skills are reusable workflows for recurring work such as architecture review, ADR writing, security review, test strategy, release notes, or stack-specific implementation guidance.

The skills system should:

- keep project-specific skills separate from generic skills
- prefer explicit `SKILL.md` workflows over large ad-hoc prompts
- record which skills were considered and used
- avoid loading every skill as generic context
- allow future shared team skills when enough repeated value exists

The first strategic skill should be `ai-first-bootstrap-runner`.

This skill should act as a Codex-guided onboarding assistant for the CLI:

- explain what the bootstrap will create
- recommend `global-codex` as the default storage strategy
- help the user choose `repo-local` or a custom output path only when appropriate
- run the bootstrap scripts through Codex
- validate generated artifacts
- explain resulting paths and next steps

This keeps setup approachable for users while preserving the local-first product model.

Knowledge should be curated through:

- architecture decisions
- task evidence
- examples of good and bad patterns
- retrospective notes
- standards updates

## 15. MVP Plan

### Phase 1: Local Context Bootstrap

Generate the local `.codex/ai-first` project context, architecture snapshot, agent docs, templates, task tracker, and quality gate.

Success signal: Codex can find and use the generated context without adding generated artifacts to the target repository.

### Phase 2: Manual Assisted Flow

Run the workflow manually on real tasks.

Success signal: specs improve, reviews are clearer, and fewer implementation details are rediscovered in chat.

### Phase 3: Stable Specialist Roles

Refine agent instructions and output contracts.

Success signal: each role produces predictable, reviewable outputs.

### Phase 4: Skills And Checks

Add project-specific skills and stronger quality checks.

Success signal: repeated tasks become faster without reducing review quality, and sensor feedback catches issues before final review.

### Phase 5: Shared Team Memory

Introduce optional shared standards and curated cross-project learning.

Success signal: knowledge transfers between projects without leaking irrelevant context.

## 16. Success Metrics

The system is useful if it:

- reduces onboarding time
- improves spec clarity
- reduces repeated PR feedback
- improves consistency across projects
- makes technical decisions easier to find
- increases relevant test coverage
- helps agents follow team standards
- keeps repositories clean from local AI artifacts
- turns sensor feedback into concrete corrections before final handoff

## 17. Risks And Mitigations

| Risk | Mitigation |
|---|---|
| Too much documentation, too little execution | Keep the MVP focused on real task flow and quality gates. |
| Too many agents too early | Start with clear roles and manual orchestration. |
| Low-quality memory accumulation | Curate learning notes and keep them short. |
| Hidden repository pollution | Default to global `.codex` storage and update `.gitignore` for repo-local output. |
| Tool dependency lock-in | Keep the core as files, conventions, and CLI behavior. |
| Over-automation | Require human approval for architecture, security, and scope decisions. |
| Sensor noise | Classify sensors by cost and make failures actionable. |

## 18. Next Product Decisions

- Which generated files are runtime-only and which can be exported to a repository?
- What should the first two project-specific skills be?
- What exact output format should each specialist agent produce?
- Which quality gate checks should block completion in the first MVP?
- How should shared team standards be represented without leaking project-specific context?
- Which sensors should be required per stack and task risk level?
