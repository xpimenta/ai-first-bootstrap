#!/usr/bin/env bash
set -euo pipefail

echo "[1/4] governance docs"
test -f AI_GUIDELINES.md
test -f docs/10-architecture/current-architecture-snapshot.md
test -f docs/10-architecture/architecture-brainstorm.md
test -f docs/ai-agents/07-routing-policy.md
test -f docs/ai-agents/08-context-engineering-policy.md
test -f docs/ai-agents/09-autonomy-mode-policy.md
test -f docs/ai-agents/10-security-reviewer.md
test -f docs/ai-agents/11-skills-usage-policy.md
test -f docs/ai-agents/12-skills-catalog.md
test -f docs/30-delivery-ops/agent-task-progress.md
test -f docs/templates/agent-task-entry-template.md
echo "OK: governance docs present"

if command -v dotnet >/dev/null 2>&1 && (ls ./*.sln ./*/*.csproj >/dev/null 2>&1); then
  echo "[2/4] dotnet build"
  dotnet build

  echo "[3/4] dotnet test"
  dotnet test
else
  echo "[2/4] dotnet build - skipped (dotnet not installed or no .NET project found)"
  echo "[3/4] dotnet test  - skipped (dotnet not installed or no .NET project found)"
fi

echo "[4/4] architecture checks"
echo "TODO: add project-specific layer dependency checks"
