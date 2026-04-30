# 11 Skills Usage Policy

## Objective
Ensure agents reuse available skills and install approved skills when they materially improve execution quality, while preserving project architecture, security, and delivery policies.

Skills are reusable knowledge/workflow packages. They help agents avoid recreating established methods from scratch, for example brainstorm facilitation, DDD modeling, CQRS design, event storming, security review, GitHub workflows, or artifact-specific work.

Skills do not replace specialist routing, architecture decisions, security review, tests, or human approval.

## Mandatory Rules
- Before non-trivial work, check whether the user explicitly named a skill or whether the task clearly matches an available skill description.
- If a skill applies, read its `SKILL.md` before execution and follow only the relevant workflow.
- Prefer project-specific or domain-specific skills over generic skills when both apply.
- Use the smallest set of skills that covers the task; do not load skills just in case.
- Announce which skills are being used and why.
- If a relevant skill is missing, unavailable, or blocked, state that and continue with the best fallback.
- If a repeated capability gap appears, propose adding a skill to `docs/ai-agents/12-skills-catalog.md`.
- Before creating a custom workflow from scratch, check whether an existing skill can be reused, installed, or adapted.
- Skills must not override `AI_GUIDELINES.md`, architecture decisions, security rules, autonomy mode, or explicit user instructions.
- When skill guidance conflicts with project policy, follow the stricter project policy or escalate before changing direction.

## Selection Order
1. Explicit user request for a named skill.
2. Project/domain skill that matches the affected module or technology.
3. Workflow skill that matches the artifact type, such as documents, presentations, spreadsheets, images, browser testing, GitHub, or transcription.
4. Candidate skill from the skills catalog or trusted external source.
5. Generic fallback with no skill when no relevant skill exists.

## Skill Sourcing Protocol
Use this protocol when the task would benefit from a skill that is not currently available.

1. Identify the capability gap clearly, such as brainstorm, DDD modeling, CQRS design, or event storming.
2. Search existing installed skills first.
3. Search trusted curated/internal sources next.
4. Search external repositories only when the source, license, maintenance state, and content are acceptable.
5. Prefer installing or adapting a focused skill over writing a large generic prompt.
6. Add candidate, installed, rejected, or desired skills to `docs/ai-agents/12-skills-catalog.md`.
7. For skills that execute scripts or tools, review commands and security implications before use.

## Execution Protocol
1. Classify the task and route to the specialist agent.
2. Select applicable skills after routing.
3. Read only the required `SKILL.md` files and directly referenced resources needed for the task.
4. Apply the skill workflow within the task scope and ownership boundaries.
5. Run required checks and collect evidence.
6. Record skills used in task tracking for non-trivial work.

## Codex-Guided Bootstrap Skill

The recommended onboarding path is a dedicated `ai-first-bootstrap-runner` skill.

This skill should be specialized in this repository's CLI and scripts. Its job is to guide the user through configuration, run the bootstrap safely through Codex, and explain each meaningful choice.

Required behavior:

- Explain the target project root and selected output strategy before running commands.
- Recommend `global-codex` by default because it keeps generated AI-first artifacts outside the repository, supports multiple projects cleanly, and avoids accidental commits.
- Offer `repo-local` only when the user explicitly wants project-local context and accepts `.gitignore` updates.
- Offer `custom-output-root` for managed local workspaces or strict filesystem policies.
- Run `ai-first-bootstrap` commands only after the project root and storage strategy are clear.
- Show the generated context path, project id, key files, checks run, and next recommended action.
- Stop before repository changes beyond `.gitignore`, network installation, destructive commands, or unclear permissions.

Suggested skill flow:

1. Detect or ask for the target project root.
2. Explain storage options and recommend `global-codex`.
3. Verify Python and CLI availability.
4. Install or locate `ai-first-bootstrap` if needed.
5. Run `ai-first-bootstrap all --project-root <project-root>`.
6. Validate generated artifacts and run available checks.
7. Summarize paths, artifacts, and next steps.

## Skill Lifecycle
- `desired`: capability gap identified, skill not selected yet.
- `candidate`: skill found but not reviewed or installed.
- `approved`: reviewed and allowed for project use.
- `installed`: available in the agent runtime.
- `deprecated`: should no longer be used.
- `rejected`: evaluated and intentionally not used.

## Anti-Patterns
- Loading every available skill as generic context.
- Treating a skill as permission to bypass architecture or security review.
- Using a broad generic skill when a project-specific skill exists.
- Applying a skill workflow outside its artifact type or technology.
- Hiding skill failures or silently falling back without telling the user.

## Required Output for Non-Trivial Work
Include these fields in the task evidence:

| Field | Content |
|---|---|
| Skills considered | Relevant available skills and why they did or did not apply. |
| Skills used | Exact skill names used. |
| Skills installed/adapted | New skills added for the task, if any. |
| Skill evidence | `SKILL.md` workflow followed, scripts/tools used, and checks run. |
| Sensors used | Sensors planned, executed, skipped, passed, and failed while applying the skill. |
| Conflicts | Any conflict with project policy and how it was resolved. |

---
Last validation: 2026-04-29
Owner: Solution Architect
Status: Active
