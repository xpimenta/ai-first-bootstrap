# 09 Autonomy Mode Policy (Step vs Auto)

## Objective
Control agent autonomy by risk level, preserving velocity without sacrificing architecture and reliability.

## Modes
- `Step`: execute one bounded unit at a time with human confirmation between units.
- `Auto`: execute multiple units autonomously until stop conditions are reached.

## Mode selection matrix

| criterion | Step (required) | Auto (allowed) |
|---|---|---|
| Requirement clarity | ambiguous/incomplete | explicit and testable |
| Architectural impact | cross-domain or boundary changes | local, contained module |
| Security/data risk | auth, secrets, PII, permissions, internet-facing | no sensitive surface touched |
| Blast radius | medium/high | low |
| Check reliability | weak/partial automation | strong automated checks |
| Rollback complexity | difficult rollback | easy rollback |

## Operating rules
1. Default to `Step` when two modes look equally plausible.
2. `Auto` requires explicit:
   - scope boundary,
   - done criteria,
   - required checks,
   - stop conditions.
3. `Auto` must stop and escalate to `Step` when:
   - repeated failing checks,
   - conflicting requirements,
   - architectural boundary uncertainty,
   - security concern above low severity.
4. Keep specialist-first routing from `07-routing-policy.md` in both modes.

## Definition of done by mode
- `Step`: each unit accepted with intermediate evidence.
- `Auto`: final output includes consolidated evidence of all required checks and any deviations.
