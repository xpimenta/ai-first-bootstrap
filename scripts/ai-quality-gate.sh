#!/usr/bin/env bash
set -uo pipefail

PROJECT_ROOT="${AI_FIRST_PROJECT_ROOT:-$(pwd)}"
ARTIFACT_ROOT="${AI_FIRST_ARTIFACT_ROOT:-$(pwd)}"
REPORT_PATH="${AI_FIRST_SENSOR_REPORT:-${ARTIFACT_ROOT}/docs/30-delivery-ops/sensor-feedback-report.generated.md}"

failures=0

mkdir -p "$(dirname "${REPORT_PATH}")"

cat >"${REPORT_PATH}" <<EOF
# Sensor Feedback Report

## Metadata

- Date: $(date -u +"%Y-%m-%dT%H:%M:%SZ")
- Project root: ${PROJECT_ROOT}
- Artifact root: ${ARTIFACT_ROOT}
- Sensor runner: scripts/ai-quality-gate.sh

## Sensors Executed

| Sensor | Type | Required | Result | Evidence |
|---|---|---|---|---|
EOF

append_result() {
  local name="$1"
  local type="$2"
  local required="$3"
  local result="$4"
  local evidence="$5"

  evidence="${evidence//$'\n'/<br>}"
  evidence="${evidence//|/\\|}"
  printf '| %s | %s | %s | %s | %s |\n' "${name}" "${type}" "${required}" "${result}" "${evidence}" >>"${REPORT_PATH}"
}

run_sensor() {
  local name="$1"
  local type="$2"
  local required="$3"
  local command="$4"
  local output

  echo "[sensor] ${name}"
  if output="$(bash -lc "${command}" 2>&1)"; then
    append_result "${name}" "${type}" "${required}" "passed" "${output:-OK}"
  else
    append_result "${name}" "${type}" "${required}" "failed" "${output:-Command failed}"
    if [ "${required}" = "yes" ]; then
      failures=$((failures + 1))
    fi
  fi
}

skip_sensor() {
  local name="$1"
  local type="$2"
  local reason="$3"
  append_result "${name}" "${type}" "no" "skipped" "${reason}"
}

require_file() {
  local path="$1"
  local name="$2"

  if [ -f "${path}" ]; then
    append_result "${name}" "governance" "yes" "passed" "${path}"
  else
    append_result "${name}" "governance" "yes" "failed" "Missing ${path}"
    failures=$((failures + 1))
  fi
}

echo "[1/5] governance sensors"
require_file "${ARTIFACT_ROOT}/AI_GUIDELINES.md" "AI guidelines present"
require_file "${ARTIFACT_ROOT}/docs/10-architecture/current-architecture-snapshot.md" "Architecture snapshot present"
require_file "${ARTIFACT_ROOT}/docs/10-architecture/architecture-brainstorm.md" "Architecture brainstorm present"
require_file "${ARTIFACT_ROOT}/docs/30-delivery-ops/sensors-feedback-policy.md" "Sensors policy present"
require_file "${ARTIFACT_ROOT}/docs/30-delivery-ops/agent-task-progress.md" "Task tracker present"
require_file "${ARTIFACT_ROOT}/docs/templates/agent-task-entry-template.md" "Task template present"
require_file "${ARTIFACT_ROOT}/docs/templates/sensor-feedback-report.md" "Sensor report template present"
require_file "${ARTIFACT_ROOT}/docs/ai-agents/07-routing-policy.md" "Routing policy present"
require_file "${ARTIFACT_ROOT}/docs/ai-agents/08-context-engineering-policy.md" "Context policy present"
require_file "${ARTIFACT_ROOT}/docs/ai-agents/09-autonomy-mode-policy.md" "Autonomy policy present"
require_file "${ARTIFACT_ROOT}/docs/ai-agents/10-security-reviewer.md" "Security reviewer present"
require_file "${ARTIFACT_ROOT}/docs/ai-agents/11-skills-usage-policy.md" "Skills policy present"
require_file "${ARTIFACT_ROOT}/docs/ai-agents/12-skills-catalog.md" "Skills catalog present"

echo "[2/5] security sensors"
if command -v gitleaks >/dev/null 2>&1; then
  run_sensor "gitleaks secret scan" "security" "yes" "cd \"${PROJECT_ROOT}\" && gitleaks detect --source . --redact"
else
  skip_sensor "gitleaks secret scan" "security" "gitleaks not installed"
fi

echo "[3/5] .NET sensors"
if command -v dotnet >/dev/null 2>&1 && find "${PROJECT_ROOT}" -maxdepth 3 \( -name "*.sln" -o -name "*.csproj" \) | grep -q .; then
  run_sensor ".NET build" "static/build" "yes" "cd \"${PROJECT_ROOT}\" && dotnet build"
  run_sensor ".NET tests" "test" "yes" "cd \"${PROJECT_ROOT}\" && dotnet test"
else
  skip_sensor ".NET build" "static/build" "dotnet not installed or no .NET project found"
  skip_sensor ".NET tests" "test" "dotnet not installed or no .NET project found"
fi

echo "[4/5] Node/TypeScript sensors"
if command -v npm >/dev/null 2>&1 && [ -f "${PROJECT_ROOT}/package.json" ]; then
  run_sensor "npm typecheck" "static/typecheck" "yes" "cd \"${PROJECT_ROOT}\" && npm run typecheck --if-present"
  run_sensor "npm tests" "test" "yes" "cd \"${PROJECT_ROOT}\" && npm test --if-present"
else
  skip_sensor "npm typecheck" "static/typecheck" "npm not installed or package.json not found"
  skip_sensor "npm tests" "test" "npm not installed or package.json not found"
fi

echo "[5/5] summary"
cat >>"${REPORT_PATH}" <<EOF

## Final Status

- Status: $([ "${failures}" -eq 0 ] && echo "passed" || echo "failed")
- Blocking failures: ${failures}
EOF

echo "Sensor feedback report: ${REPORT_PATH}"

if [ "${failures}" -ne 0 ]; then
  echo "FAILED: ${failures} required sensor(s) failed"
  exit 1
fi

echo "OK: all required sensors passed"
