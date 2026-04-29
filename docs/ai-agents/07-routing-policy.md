# 07 Agent Routing Policy

## Objective
Guarantee intelligent agent selection, prioritizing specialized knowledge over general execution.

## Mandatory rules
- Select the specialist agent first whenever the prompt clearly matches a domain/scope specialist.
- Use the default/general agent only as fallback or as final coordinator for integration.
- Do not choose agents by convenience when a clear specialist exists.
- After selecting the agent, check applicable skills using `11-skills-usage-policy.md`.

## Tie-breaker criteria (in order)
1. Prompt and use-case adherence.
2. Ownership of affected module/folder.
3. Lower architectural risk (boundary violations, coupling, accidental complexity).
4. Historical success for similar tasks.

## Parallel execution rules
- Split work with explicit non-overlapping ownership per agent.
- Avoid overlapping write scopes to reduce merge conflicts.
- Delegate only bounded tasks with objective done criteria.

## Definition of done for delegated tasks
- Expected behavior is explicit.
- Required checks are explicit (build/test/lint/contract checks as applicable).
- Architectural boundaries remain preserved (Domain/Application/Infrastructure/API/BFF responsibilities).
- Skills used, if any, are recorded with evidence.
