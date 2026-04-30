from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import time
from dataclasses import dataclass
from datetime import date, datetime, timezone
from pathlib import Path
import re
from typing import Callable
from xml.etree import ElementTree


EXCLUDED_DIRS = {
    ".angular",
    ".git",
    ".idea",
    ".next",
    ".pytest_cache",
    ".terraform",
    ".venv",
    ".vscode",
    "__pycache__",
    "bin",
    "build",
    "coverage",
    "dist",
    "node_modules",
    "obj",
}

ARCHITECTURE_SIGNAL_SEGMENTS = {
    "api": "API / presentation boundary",
    "application": "Application/use-case layer",
    "bff": "BFF/read composition",
    "commands": "CQRS command side",
    "controllers": "API controllers",
    "domain": "Domain model",
    "entities": "Domain entities",
    "features": "Feature/module grouping",
    "handlers": "Use-case or CQRS handlers",
    "infrastructure": "Infrastructure layer",
    "migrations": "Persistence/migrations",
    "modules": "Modular boundaries",
    "persistence": "Persistence implementation",
    "queries": "CQRS query side",
    "repositories": "Repository abstraction/implementation",
    "shared": "Shared/common code",
    "tests": "Automated tests",
    "valueobjects": "DDD value objects",
}

SOURCE_SUFFIXES = {
    ".cs",
    ".cshtml",
    ".css",
    ".fs",
    ".go",
    ".html",
    ".java",
    ".js",
    ".jsx",
    ".kt",
    ".php",
    ".py",
    ".rs",
    ".scss",
    ".ts",
    ".tsx",
    ".vb",
}


def log(msg: str) -> None:
    print(f"[AI-FIRST] {msg}")


@dataclass(frozen=True)
class BootstrapContext:
    project_root: Path
    output_root: Path
    project_id: str
    storage: str


@dataclass(frozen=True)
class SensorSpec:
    name: str
    sensor_type: str
    repeat_seconds: int
    command_factory: Callable[[Path], tuple[str | None, str]]


@dataclass
class SensorState:
    name: str
    sensor_type: str
    repeat_seconds: int
    status: str = "pending"
    trend: str = "-"
    last_run_epoch: float | None = None
    details: str = "waiting"
    next_run_epoch: float = 0


def slugify(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return slug or "project"


def make_project_id(project_root: Path) -> str:
    normalized = str(project_root).replace("\\", "/").lower()
    digest = hashlib.sha1(normalized.encode("utf-8")).hexdigest()[:10]
    return f"{slugify(project_root.name)}-{digest}"


def default_output_root(project_root: Path, storage: str) -> Path:
    if storage == "repo-local":
        return project_root / ".codex" / "ai-first"
    return Path.home() / ".codex" / "ai-first" / "projects" / make_project_id(project_root)


def resolve_context(args: argparse.Namespace) -> BootstrapContext:
    if args.project_root and args.root and args.project_root != args.root:
        raise SystemExit("Use either --project-root or --root (legacy alias), not both with different values.")

    requested_project_root = args.project_root or args.root or "."
    project_root = Path(requested_project_root).expanduser().resolve()
    if not project_root.exists() or not project_root.is_dir():
        raise SystemExit(f"Invalid project root directory: {project_root}")

    effective_storage = args.storage
    if args.output_root:
        output_root = Path(args.output_root).expanduser().resolve()
        effective_storage = "custom-output-root"
        output_root.mkdir(parents=True, exist_ok=True)
    else:
        output_root = default_output_root(project_root, args.storage)
        try:
            output_root.mkdir(parents=True, exist_ok=True)
        except OSError as exc:
            raise SystemExit(
                "Cannot create output root at "
                f"{output_root}: {exc}. "
                "Provide --output-root <path> or explicitly choose --storage repo-local."
            ) from exc

    return BootstrapContext(
        project_root=project_root,
        output_root=output_root,
        project_id=make_project_id(project_root),
        storage=effective_storage,
    )


def persist_project_registry(context: BootstrapContext) -> None:
    now_utc = datetime.now(timezone.utc).isoformat()

    codex_root = Path.home() / ".codex" / "ai-first"
    registry_path = codex_root / "projects-index.json"
    try:
        codex_root.mkdir(parents=True, exist_ok=True)
        try:
            current = json.loads(registry_path.read_text(encoding="utf-8")) if registry_path.exists() else {}
        except json.JSONDecodeError:
            current = {}

        current[context.project_id] = {
            "project_id": context.project_id,
            "project_root": str(context.project_root),
            "output_root": str(context.output_root),
            "storage": context.storage,
            "updated_at_utc": now_utc,
        }
        registry_path.write_text(json.dumps(current, indent=2, sort_keys=True), encoding="utf-8")
    except OSError as exc:
        log(f"Registry update skipped ({registry_path}): {exc}")

    context_metadata = {
        "project_id": context.project_id,
        "project_root": str(context.project_root),
        "output_root": str(context.output_root),
        "storage": context.storage,
        "updated_at_utc": now_utc,
    }
    (context.output_root / "project-context.json").write_text(
        json.dumps(context_metadata, indent=2, sort_keys=True),
        encoding="utf-8",
    )


def is_subpath(path: Path, base: Path) -> bool:
    try:
        path.relative_to(base)
        return True
    except ValueError:
        return False


def ensure_gitignore_entries(context: BootstrapContext) -> None:
    # Only update gitignore when output is inside the project root.
    if not is_subpath(context.output_root, context.project_root):
        return

    relative_output = context.output_root.relative_to(context.project_root).as_posix().strip("/")
    if not relative_output:
        return

    required_entries: list[str] = []
    if relative_output == ".codex" or relative_output.startswith(".codex/"):
        required_entries.append(".codex/")
    else:
        required_entries.append(f"/{relative_output}/")

    gitignore_path = context.project_root / ".gitignore"
    existing_text = gitignore_path.read_text(encoding="utf-8") if gitignore_path.exists() else ""
    existing_lines = existing_text.splitlines()
    normalized_existing = {line.strip() for line in existing_lines if line.strip() and not line.strip().startswith("#")}
    missing = [
        entry
        for entry in required_entries
        if entry not in normalized_existing and not gitignore_entry_covers(entry, normalized_existing)
    ]
    if not missing:
        return

    additions: list[str] = []
    if existing_text and not existing_text.endswith(("\n", "\r")):
        additions.append("")

    if "# Local AI-first artifacts" not in existing_text:
        additions.append("# Local AI-first artifacts")
    additions.extend(missing)

    with gitignore_path.open("a", encoding="utf-8", newline="\n") as handle:
        handle.write("\n".join(additions) + "\n")

    log(f"Updated gitignore with AI-first local artifacts: {', '.join(missing)}")


def gitignore_entry_covers(required_entry: str, existing_entries: set[str]) -> bool:
    required = required_entry.lstrip("/").rstrip("/") + "/"
    for entry in existing_entries:
        normalized = entry.lstrip("/").rstrip("/") + "/"
        if required.startswith(normalized):
            return True
    return False


def package_scripts(project_root: Path) -> dict[str, str]:
    package_json = project_root / "package.json"
    if not package_json.exists():
        return {}
    try:
        data = json.loads(package_json.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {}
    scripts = data.get("scripts")
    return scripts if isinstance(scripts, dict) else {}


def package_script_command(project_root: Path, script_name: str) -> tuple[str | None, str]:
    scripts = package_scripts(project_root)
    if script_name not in scripts:
        return None, f"package.json script '{script_name}' not found"
    if not shutil.which("npm"):
        return None, "npm not installed"
    return f"npm run {script_name}", "configured"


def has_dotnet_project(project_root: Path) -> bool:
    return any(path.suffix in {".sln", ".csproj"} for path in iter_repo_files(project_root))


def tests_command(project_root: Path) -> tuple[str | None, str]:
    command, reason = package_script_command(project_root, "test")
    if command:
        return "npm test --if-present", reason
    if shutil.which("dotnet") and has_dotnet_project(project_root):
        return "dotnet test", "dotnet project detected"
    return None, "no npm test script or .NET project found"


def lint_command(project_root: Path) -> tuple[str | None, str]:
    return package_script_command(project_root, "lint")


def typecheck_command(project_root: Path) -> tuple[str | None, str]:
    command, reason = package_script_command(project_root, "typecheck")
    if command:
        return "npm run typecheck --if-present", reason

    if not (project_root / "tsconfig.json").exists():
        return None, "tsconfig.json not found"

    local_tsc = project_root / "node_modules" / ".bin" / ("tsc.cmd" if os.name == "nt" else "tsc")
    if local_tsc.exists():
        return f'"{local_tsc}" --noEmit', "local TypeScript compiler found"

    return None, "typecheck script not found and local tsc not installed"


def semgrep_command(project_root: Path) -> tuple[str | None, str]:
    if shutil.which("semgrep"):
        return "semgrep scan", "semgrep installed"
    return None, "semgrep not installed"


def structure_command(project_root: Path) -> tuple[str | None, str]:
    for script_name in ("structure", "depcruise", "dep-cruise"):
        command, reason = package_script_command(project_root, script_name)
        if command:
            return f"npm run {script_name}", reason

    local_depcruise = project_root / "node_modules" / ".bin" / ("depcruise.cmd" if os.name == "nt" else "depcruise")
    config_files = [
        project_root / ".dependency-cruiser.cjs",
        project_root / ".dependency-cruiser.js",
        project_root / ".dependency-cruiser.json",
    ]
    config = next((path for path in config_files if path.exists()), None)
    if local_depcruise.exists() and config:
        return f'"{local_depcruise}" src --config "{config}"', "dependency-cruiser config found"

    return None, "dependency-cruiser script/config not found"


def coverage_command(project_root: Path) -> tuple[str | None, str]:
    for script_name in ("coverage", "test:coverage", "cov"):
        command, reason = package_script_command(project_root, script_name)
        if command:
            return f"npm run {script_name}", reason

    return None, "coverage script not found"


def gitleaks_command(project_root: Path) -> tuple[str | None, str]:
    if shutil.which("gitleaks"):
        return "gitleaks detect --source . --redact", "gitleaks installed"
    return None, "gitleaks not installed"


def sensor_specs() -> list[SensorSpec]:
    return [
        SensorSpec("tests", "test", 10, tests_command),
        SensorSpec("lint", "static", 14, lint_command),
        SensorSpec("typecheck", "static", 15, typecheck_command),
        SensorSpec("semgrep", "security", 60, semgrep_command),
        SensorSpec("structure", "architecture", 20, structure_command),
        SensorSpec("cov", "test-confidence", 16, coverage_command),
        SensorSpec("secrets", "security", 60, gitleaks_command),
    ]


def summarize_sensor_output(output: str, status: str) -> str:
    clean_lines = [line.strip() for line in output.splitlines() if line.strip()]
    if not clean_lines:
        return "No output" if status == "ok" else "No details"

    interesting_patterns = (
        "passed",
        "failed",
        "warning",
        "warnings",
        "error",
        "errors",
        "coverage",
        "findings",
        "violations",
        "vulnerab",
    )
    for line in reversed(clean_lines):
        if any(pattern in line.lower() for pattern in interesting_patterns):
            return line[:120]
    return clean_lines[-1][:120]


def run_sensor_command(project_root: Path, command: str, timeout_seconds: int) -> tuple[str, str]:
    try:
        completed = subprocess.run(
            command,
            cwd=project_root,
            shell=True,
            text=True,
            capture_output=True,
            timeout=timeout_seconds,
        )
    except subprocess.TimeoutExpired as exc:
        output = "\n".join(part for part in [exc.stdout or "", exc.stderr or ""] if part)
        detail = summarize_sensor_output(output, "failed")
        return "fail", f"timeout after {timeout_seconds}s; {detail}"

    output = "\n".join(part for part in [completed.stdout, completed.stderr] if part)
    if completed.returncode == 0:
        return "ok", summarize_sensor_output(output, "ok")
    return "fail", summarize_sensor_output(output, "failed")


def run_sensor_once(
    context: BootstrapContext,
    spec: SensorSpec,
    state: SensorState,
    timeout_seconds: int,
    now_epoch: float,
) -> None:
    previous_status = state.status
    command, reason = spec.command_factory(context.project_root)

    if not command:
        state.status = "skip"
        state.details = reason
    else:
        state.status, state.details = run_sensor_command(context.project_root, command, timeout_seconds)

    state.trend = trend_for(previous_status, state.status)
    state.last_run_epoch = now_epoch
    state.next_run_epoch = now_epoch + spec.repeat_seconds


def trend_for(previous_status: str, current_status: str) -> str:
    if previous_status == "pending":
        return "new"
    if previous_status == current_status:
        return "flat"
    if current_status == "ok":
        return "up"
    if current_status == "fail":
        return "down"
    return "change"


def format_age(last_run_epoch: float | None, now_epoch: float) -> str:
    if last_run_epoch is None:
        return "never"
    seconds = max(0, int(now_epoch - last_run_epoch))
    if seconds < 60:
        return f"{seconds}s ago"
    minutes = seconds // 60
    return f"{minutes}m ago"


def render_sidecar_table(states: list[SensorState]) -> str:
    now_epoch = time.time()
    rows = [
        [
            state.name,
            f"{state.repeat_seconds}s",
            state.status,
            state.trend,
            format_age(state.last_run_epoch, now_epoch),
            state.details,
        ]
        for state in states
    ]
    headers = ["Runner", "Repeat", "St", "Trend", "Last Run", "Details"]
    widths = [10, 8, 7, 8, 12, 60]
    lines = []
    lines.append(" | ".join(header.ljust(width) for header, width in zip(headers, widths)))
    lines.append("-+-".join("-" * width for width in widths))
    for row in rows:
        clipped = [value[:width].ljust(width) for value, width in zip(row, widths)]
        lines.append(" | ".join(clipped))
    return "\n".join(lines)


def write_sidecar_status(context: BootstrapContext, states: list[SensorState]) -> Path:
    out = context.output_root / "docs" / "30-delivery-ops" / "sensors-sidecar-status.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    now = datetime.now(timezone.utc).isoformat()
    rows = [
        f"| {state.name} | {state.sensor_type} | {state.repeat_seconds}s | {state.status} | "
        f"{state.trend} | {format_age(state.last_run_epoch, time.time())} | {state.details.replace('|', '/')} |"
        for state in states
    ]
    content = f"""# Sensors Sidecar Status

Generated at: {now}

| Runner | Type | Repeat | Status | Trend | Last Run | Details |
|---|---|---|---|---|---|---|
{chr(10).join(rows)}
"""
    out.write_text(content, encoding="utf-8")
    return out


def cmd_sensors(
    context: BootstrapContext,
    watch: bool,
    iterations: int | None,
    tick_seconds: int,
    timeout_seconds: int,
) -> None:
    specs = sensor_specs()
    states = [SensorState(spec.name, spec.sensor_type, spec.repeat_seconds) for spec in specs]

    if not watch:
        for spec, state in zip(specs, states):
            run_sensor_once(context, spec, state, timeout_seconds, time.time())
        status_path = write_sidecar_status(context, states)
        print(render_sidecar_table(states))
        print(f"\nStatus report: {status_path}")
        return

    remaining = iterations
    while True:
        now_epoch = time.time()
        for spec, state in zip(specs, states):
            if state.next_run_epoch <= now_epoch:
                run_sensor_once(context, spec, state, timeout_seconds, now_epoch)

        status_path = write_sidecar_status(context, states)
        print("\nSensors sidecar")
        print(render_sidecar_table(states))
        print(f"\nStatus report: {status_path}")

        if remaining is not None:
            remaining -= 1
            if remaining <= 0:
                return

        try:
            time.sleep(max(1, tick_seconds))
        except KeyboardInterrupt:
            print("\nSensors sidecar stopped.")
            return


def ensure_dirs(root: Path) -> dict[str, Path]:
    docs = root / "docs"
    out = {
        "root": root,
        "docs": docs,
        "index": docs / "00-index",
        "agents": docs / "ai-agents",
        "templates": docs / "templates",
        "scripts": root / "scripts",
    }
    for p in [
        out["index"],
        docs / "10-architecture",
        docs / "20-domain",
        docs / "30-delivery-ops",
        docs / "40-api",
        docs / "50-testing",
        docs / "90-adr",
        docs / "99-legacy",
        out["agents"],
        out["templates"],
        out["scripts"],
    ]:
        p.mkdir(parents=True, exist_ok=True)
    return out


def write_if_missing(path: Path, content: str) -> None:
    if path.exists():
        log(f"{path} already exists (kept as-is)")
        return
    path.write_text(content, encoding="utf-8")
    log(f"Created {path}")


def append_if_missing(path: Path, marker: str, content: str) -> None:
    existing = path.read_text(encoding="utf-8") if path.exists() else ""
    if marker in existing:
        return
    separator = "\n\n" if existing and not existing.endswith("\n") else "\n"
    path.write_text(existing + separator + content.lstrip("\n"), encoding="utf-8")
    log(f"Updated {path}")


def iter_repo_files(root: Path) -> list[Path]:
    files: list[Path] = []
    for current_dir, dir_names, file_names in os.walk(root):
        dir_names[:] = [name for name in dir_names if name not in EXCLUDED_DIRS]
        current_path = Path(current_dir)
        for file_name in file_names:
            files.append(current_path / file_name)
    return sorted(files)


def rel(path: Path, root: Path) -> str:
    return str(path.relative_to(root))


def format_path_list(paths: list[str], empty: str = "None detected.", limit: int = 80) -> str:
    if not paths:
        return empty
    visible = paths[:limit]
    lines = [f"- `{path}`" for path in visible]
    if len(paths) > limit:
        lines.append(f"- ... {len(paths) - limit} more")
    return "\n".join(lines)


def detect_stack(root: Path, files: list[Path]) -> list[str]:
    names = {path.name for path in files}
    suffixes = {path.suffix.lower() for path in files}
    signals: list[str] = []

    if ".sln" in suffixes or ".csproj" in suffixes:
        signals.append(".NET")
    if "package.json" in names:
        signals.append("Node.js / frontend")
    if "angular.json" in names:
        signals.append("Angular")
    if "vite.config.ts" in names or "vite.config.js" in names:
        signals.append("Vite")
    if "pyproject.toml" in names:
        signals.append("Python")
    if "Dockerfile" in names:
        signals.append("Docker")
    if "docker-compose.yml" in names or "docker-compose.yaml" in names:
        signals.append("Docker Compose")
    if (root / "docs").exists():
        signals.append("Project documentation")

    return signals


def parse_project_references(root: Path, csproj_files: list[Path]) -> list[tuple[str, str]]:
    references: list[tuple[str, str]] = []
    for csproj in csproj_files:
        try:
            xml_root = ElementTree.parse(csproj).getroot()
        except ElementTree.ParseError:
            continue

        for item in xml_root.iter():
            if not item.tag.endswith("ProjectReference"):
                continue
            include = item.attrib.get("Include")
            if include:
                references.append((rel(csproj, root), include))
    return references


def read_package_summaries(root: Path, package_files: list[Path]) -> list[str]:
    summaries: list[str] = []
    for package_file in package_files[:20]:
        try:
            data = json.loads(package_file.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            continue

        name = data.get("name", "(unnamed)")
        scripts = data.get("scripts") or {}
        script_names = ", ".join(sorted(scripts.keys())[:12]) if isinstance(scripts, dict) else ""
        suffix = f"; scripts: {script_names}" if script_names else ""
        summaries.append(f"- `{rel(package_file, root)}`: {name}{suffix}")
    return summaries


def detect_architecture_signals(root: Path, files: list[Path]) -> list[tuple[str, list[str]]]:
    grouped: dict[str, list[str]] = {}

    for path in files:
        relative_parts = [part.lower().replace("-", "").replace("_", "") for part in path.relative_to(root).parts]
        for segment, label in ARCHITECTURE_SIGNAL_SEGMENTS.items():
            if segment in relative_parts:
                grouped.setdefault(label, []).append(rel(path, root))

    return sorted((label, examples[:8]) for label, examples in grouped.items())


def render_architecture_snapshot(root: Path) -> str:
    files = iter_repo_files(root)
    top_level = sorted(
        path.name + ("/" if path.is_dir() else "")
        for path in root.iterdir()
        if path.name not in EXCLUDED_DIRS
    )

    sln_files = [rel(path, root) for path in files if path.suffix == ".sln"]
    csproj_files = [path for path in files if path.suffix == ".csproj"]
    package_files = [path for path in files if path.name == "package.json"]
    docker_files = [rel(path, root) for path in files if path.name == "Dockerfile" or path.name.startswith("docker-compose")]
    source_files = [
        rel(path, root)
        for path in files
        if path.suffix.lower() in SOURCE_SUFFIXES and not rel(path, root).startswith("docs/")
    ]
    config_files = [
        rel(path, root)
        for path in files
        if path.name
        in {
            "angular.json",
            "pyproject.toml",
            "Directory.Build.props",
            "Directory.Packages.props",
            "global.json",
            "vite.config.js",
            "vite.config.ts",
        }
    ]

    project_references = parse_project_references(root, csproj_files)
    package_summaries = read_package_summaries(root, package_files)
    architecture_signals = detect_architecture_signals(root, files)

    references_table = "\n".join(
        f"| `{source}` | `{target}` |" for source, target in project_references[:80]
    )
    if not references_table:
        references_table = "| None detected | None detected |"

    signal_lines = []
    for label, examples in architecture_signals:
        joined_examples = "<br>".join(f"`{example}`" for example in examples)
        signal_lines.append(f"| {label} | {joined_examples} |")
    if not signal_lines:
        signal_lines.append("| None detected | None detected |")

    return f"""# Current Architecture Snapshot

## Objective
Capture the current structure of an existing project before selecting or changing the architecture.

This file is generated evidence. It is not the final architecture decision.

## Generated Metadata
- Generated at: {date.today().isoformat()}
- Project root: `{root}`
- Total scanned files: {len(files)}
- Ignored directories: {", ".join(sorted(EXCLUDED_DIRS))}

## Detected Stack Signals
{format_path_list(detect_stack(root, files))}

## Top-Level Structure
{format_path_list(top_level)}

## Project and Configuration Files

### .NET Solutions
{format_path_list(sln_files)}

### .NET Projects
{format_path_list([rel(path, root) for path in csproj_files])}

### Node Packages
{chr(10).join(package_summaries) if package_summaries else "None detected."}

### Docker Files
{format_path_list(docker_files)}

### Other Relevant Config
{format_path_list(config_files)}

## Source File Sample
{format_path_list(source_files, limit=120)}

## .NET Project References
| Source project | Referenced project |
|---|---|
{references_table}

## Architecture Signals From Paths
These are structural hints only. The AI must inspect code behavior before making a final judgment.

| Signal | Examples |
|---|---|
{chr(10).join(signal_lines)}

## AI Analysis Step
Before proposing target architecture, ask the AI/Solution Architect to analyze this snapshot and the relevant code.

Recommended prompt:

```text
Analyze the current project structure using `docs/10-architecture/current-architecture-snapshot.md` and the relevant source files.

First describe the architecture that is actually implemented today. Identify layers, modules, boundaries, dependencies, read/write separation, domain model signals, infrastructure coupling, and test coverage signals.

Then classify the current architecture using pragmatic terms such as simple layered architecture, Clean Architecture, modular monolith, DDD tactical patterns, CQRS, event-driven architecture, microservices, or hybrid.

After the analysis, ask the user whether they have an architecture recommendation or whether the default existing-project policy should be followed.

Default existing-project policy: preserve the detected architecture, apply Clean Code and Clean Architecture principles incrementally, and avoid rewrites unless explicitly approved.

Do not recommend a target architecture until you have explained the current architecture, risks, trade-offs, evidence from the codebase, and the user's architecture recommendation/default choice.

End with: current architecture classification, evidence, risks, gaps, and whether a new architecture brainstorm/ADR is required.
```

## Human Confirmation
Use this section after the AI analysis.

| Field | Answer |
|---|---|
| Current architecture accepted by user? | TBD |
| User architecture recommendation | TBD |
| Follow default existing-project policy? | TBD |
| Target architecture change needed? | TBD |
| ADR required? | TBD |
| Reference links added? | TBD |

## References and Knowledge Base
Add existing project links, repositories, documentation, diagrams, or articles that should influence the analysis.

| Reference | Link | Type | Why it matters | Notes |
|---|---|---|---|---|
| TBD | TBD | Existing project / docs / article / repo | TBD | TBD |

---
Last generated: {date.today().isoformat()}
Owner: Solution Architect
Status: Generated
"""


def cmd_init(context: BootstrapContext) -> None:
    d = ensure_dirs(context.output_root)
    write_if_missing(
        d["root"] / "AI_GUIDELINES.md",
        """# AI Guidelines - Project (v1)\n\n## Objective\nStandardize AI usage to improve code quality, architectural consistency, and maintainability.\n\n## Architecture decision policy (mandatory)\n- Clean Code is mandatory for every project.\n- Clean Architecture is the default baseline for new application projects, applied pragmatically without unnecessary folders, interfaces, or ceremony.\n- For a new project, ask the user for the desired architecture style before implementation.\n- If the user does not request DDD, CQRS, event-driven architecture, microservices, or another specialized style, do not introduce those patterns by default.\n- For an existing project, generate and review the current architecture snapshot before proposing architecture changes.\n- For an existing project, ask whether the user has an architecture recommendation; if not, follow the default existing-project policy: preserve the detected architecture, apply Clean Code and Clean Architecture principles incrementally, and avoid rewrites.\n- Select the simplest architecture that fits the domain complexity, team maturity, delivery needs, and expected evolution.\n- Use hybrid architecture deliberately when modules have different complexity levels.\n\nReference: `docs/10-architecture/current-architecture-snapshot.md`\nReference: `docs/10-architecture/architecture-brainstorm.md`\n\n## Layering rules\n- Business rules belong in Domain and/or Application orchestration.\n- Controllers/DTOs/Repositories must not contain business rules.\n- BFF must not centralize write business rules.\n- DDD, CQRS, event-driven architecture, and microservices must be explicitly requested by the user or justified by the brainstorm output/ADR.\n\n## Agent flow\n1. Solution Architect\n2. Spec Analyst\n3. Developer\n4. Test\n5. Platform & Delivery\n6. Security Reviewer\n7. Code Reviewer\n\n## Agent routing policy (mandatory)\n- Always prioritize the most specialized agent for the prompt and affected module.\n- Use the default/general agent only for fallback or final orchestration/integration.\n- When two agents are both plausible, select by this order:\n  1. Scope adherence to the prompt and use case\n  2. Ownership of affected folder/module\n  3. Lower architectural risk (boundaries, coupling, maintainability)\n  4. Historical success for similar task types\n- For parallel execution, assign explicit non-overlapping ownership (files/folders) per agent.\n- Every delegated task must define \"done\" criteria (expected behavior + required checks/tests).\n\nReference: `docs/ai-agents/07-routing-policy.md`\n\n## Skills usage policy (mandatory)\n- Before non-trivial work, check whether the task matches an available skill or the user explicitly named one.\n- If a skill applies, read its `SKILL.md` and follow the relevant workflow.\n- Use the smallest applicable set of skills; do not load skills just in case.\n- Prefer reusing, installing, or adapting an approved skill over recreating established workflows from scratch.\n- Track desired, candidate, approved, installed, rejected, and deprecated skills in the skills catalog.\n- Skills support execution but do not override architecture, security, autonomy, routing, or explicit user instructions.\n- Record skills used in task evidence for non-trivial work.\n\nReference: `docs/ai-agents/11-skills-usage-policy.md`\nReference: `docs/ai-agents/12-skills-catalog.md`\n\n## Context engineering policy (mandatory)\n- Treat context as a system: project rules + task instructions + available tools/interfaces + relevant code.\n- Keep context minimal and relevant for the current task; avoid loading broad, generic, or duplicated guidance.\n- Build context incrementally: start with lean rules and add only what improves outcomes measurably.\n- Define clearly who loads context for each workflow:\n  1. Human-triggered context for high-control tasks.\n  2. Agent-selected context for scalable automation.\n  3. Tool/lifecycle deterministic context for mandatory checks.\n- Do not assume instructions are deterministic guarantees; enforce quality with explicit gates.\n\nReference: `docs/ai-agents/08-context-engineering-policy.md`\n\n## Task intake protocol (chat-first, mandatory for non-trivial work)\n- Do not require a file/template for task intake by default.\n- For non-trivial implementation tasks, collect these 4 fields in chat before execution:\n  1. Scope (in/out)\n  2. Ownership (agent/module/folder boundaries)\n  3. Done criteria (expected observable result)\n  4. Required checks (build/tests/lint/contracts as applicable)\n- Also identify applicable skills, when any exist.\n- If any field is missing or conflicting, clarify before coding.\n- Exception: trivial low-risk tasks can proceed without full intake.\n\n## Task progress tracking (mandatory for non-trivial work)\n- Track non-trivial tasks in `docs/30-delivery-ops/agent-task-progress.md`.\n- Use one row per task and keep status up to date: `planned`, `in_progress`, `done`, `blocked`.\n- Register execution feedback and check evidence before closing a task.\n- Use `docs/templates/agent-task-entry-template.md` as the standard entry format.\n\n## Autonomy mode policy (Step vs Auto)\n- Choose execution mode using `docs/ai-agents/09-autonomy-mode-policy.md`.\n- `Step` mode is mandatory for high-risk, ambiguous, or cross-boundary changes.\n- `Auto` mode is allowed only for well-scoped, low-risk tasks with reliable checks.\n- Any `Auto` run must define stop conditions and rollback/escalation criteria.\n\n## Security workflow policy (mandatory)\n- Security concerns must route to specialist-first security review using `docs/ai-agents/10-security-reviewer.md`.\n- For internet-facing, auth, data access, or dependency changes, run security checks before final approval.\n- A task is not `done` if critical/high security findings remain unresolved without explicit risk acceptance.\n\n## Trust policy\nAI output moves forward only when acceptance criteria are explicit, tests are updated, build/tests pass, and human review approves.\n""",
    )
    append_if_missing(
        d["root"] / "AI_GUIDELINES.md",
        "## Sensors feedback policy (mandatory)",
        """## Sensors feedback policy (mandatory)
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
""",
    )
    write_if_missing(
        d["docs"] / "10-architecture" / "architecture-brainstorm.md",
        """# Initial Architecture Brainstorm\n\n## Objective\nEnsure the first architecture conversation chooses the right architecture style for the project context instead of assuming a specialized model.\n\nThe goal is to select the simplest architecture that preserves maintainability, testability, clear boundaries, and room for evolution.\n\n## Baseline Policy\n- Clean Code is mandatory for every project.\n- Clean Architecture is the default baseline for new application projects, applied pragmatically.\n- DDD, CQRS, event-driven architecture, microservices, and other specialized styles are opt-in for new projects unless there is a clear documented force.\n- Existing projects should not be rewritten to the default architecture automatically.\n- For existing projects, preserve the detected architecture by default and improve boundaries incrementally.\n\n## When to Use\n- New project bootstrap.\n- Existing project bootstrap after reviewing `docs/10-architecture/current-architecture-snapshot.md`.\n- Major feature or module with uncertain boundaries.\n- Refactor that changes ownership, dependencies, persistence, integration, or deployment shape.\n- Any request where the user mentions architecture, DDD, CQRS, Clean Architecture, layering, modularity, microservices, BFF, or bounded contexts.\n\n## Conversation Flow\n1. Identify whether this is a new project or an existing project.\n2. For an existing project, generate `docs/10-architecture/current-architecture-snapshot.md`.\n3. For an existing project, ask the AI/Solution Architect to analyze the current structure and classify the architecture that exists today.\n4. For an existing project, ask the user: "Do you have an architecture recommendation, or should we follow the default existing-project policy?"\n5. For a new project, ask the user for the desired architecture style before implementation.\n6. If the user gives no specialized style for a new project, use Clean Code + pragmatic Clean Architecture as the default.\n7. Clarify the product and business goal.\n8. Identify the expected complexity of the domain rules.\n9. Map main actors, workflows, and data ownership.\n10. Identify read/write differences, reporting needs, and consistency requirements.\n11. Surface operational constraints: team size, delivery speed, deployment, observability, and hosting.\n12. Review existing systems, links, codebases, and documentation that should influence the decision.\n13. Compare candidate architecture styles and reject unnecessary complexity explicitly.\n14. Record the selected architecture style, trade-offs, and open risks.\n\n## Decision Inputs\nCapture these points before recommending an architecture:\n\n| Area | Questions |\n|---|---|\n| Domain complexity | Are business rules rich, changing, or safety-critical? |\n| Workflow shape | Are use cases mostly CRUD, process-heavy, collaborative, or integration-heavy? |\n| Read/write model | Do reads need different projections, performance, denormalization, or composition? |\n| Consistency | Is eventual consistency acceptable, or is strong transactional consistency required? |\n| Boundaries | Are there clear subdomains, bounded contexts, or ownership boundaries? |\n| Team and delivery | Who will maintain it, and how much architecture ceremony can the team sustain? |\n| Existing references | Which existing projects, docs, and links should be used as knowledge base? |\n\n## Default Decisions\n\n| Scenario | Default |\n|---|---|\n| New application project, no specialized architecture requested | Clean Code + pragmatic Clean Architecture. |\n| New project with explicit DDD/CQRS/Event-driven/Microservices request | Use the requested style only where it is justified by business/domain forces. |\n| Existing project, no architecture recommendation from user | Preserve detected architecture, improve incrementally, and avoid rewrites. |\n| Existing project with user recommendation | Compare recommendation against current architecture, risk, cost, and migration path before applying. |\n\n## Candidate Styles\n\n| Style | Good fit | Avoid when |\n|---|---|---|\n| Simple layered architecture | CRUD-heavy apps, small teams, low domain complexity, fast delivery needs. | Domain rules are spread across workflows and likely to grow. |\n| Clean Architecture / ports and adapters | Need clear dependency direction, testability, replaceable infrastructure, and use-case orchestration. | It creates folders, interfaces, and indirection without real boundary pressure. |\n| Modular monolith | Multiple business areas need boundaries, but one deployable unit is still enough. | Teams require independent deployment or scaling per module now. |\n| DDD tactical patterns | Aggregates, invariants, domain language, and lifecycle rules matter. | The system is mostly CRUD or terminology is not yet understood. |\n| CQRS | Read and write needs are materially different, or projections/reporting require separate models. | Reads and writes are simple enough to share the same model safely. |\n| Event-driven architecture | Cross-boundary workflows, integrations, auditability, and asynchronous reactions are core. | The team cannot operate messaging, retries, idempotency, and observability well. |\n| Microservices | Independent deployment, scaling, ownership, and failure isolation are already necessary. | The real problem is code organization inside one product. |\n\n## Recommendation Rules\n- Start from the least complex viable style and add structure only when a real force requires it.\n- DDD is a modeling choice driven by domain complexity, not a default folder structure.\n- CQRS is justified by different read/write needs, not by preference.\n- Clean Architecture is useful when dependency direction and testability matter; it should not become ceremony.\n- A BFF may compose reads for the UI, but it must not become the owner of write business rules.\n- Architecture can be hybrid: for example, layered CRUD for simple modules and DDD/CQRS only for complex modules.\n\n## Required Output\nThe brainstorm must end with:\n\n| Field | Content |\n|---|---|\n| Project mode | New project or existing project. |\n| User recommendation | Desired architecture or "default". |\n| Current architecture | What exists today, based on the generated snapshot and code review. |\n| Selected style | Example: layered, modular monolith, Clean Architecture, DDD, CQRS, hybrid. |\n| Reasoning | Why this style fits the current project forces. |\n| Explicit non-goals | Patterns intentionally not used yet. |\n| Boundaries | Modules, contexts, layers, dependencies, and ownership. |\n| Read/write approach | Shared model, separate read models, projections, or BFF composition. |\n| Risks and trade-offs | Complexity, team learning curve, deployment, consistency, maintainability. |\n| Validation | Tests, architecture checks, review criteria, and future decision triggers. |\n\n## References and Knowledge Base\nReserve this section for external links, existing projects, documentation, and examples used to guide the decision.\n\n| Reference | Link | Type | Why it matters | Notes |\n|---|---|---|---|---|\n| TBD | TBD | Existing project / docs / article / repo | TBD | TBD |\n\n## Escalation Triggers\nReopen the architecture decision when:\n\n- Business rules become harder to keep in one model.\n- Reads need projections, denormalization, or cross-module composition.\n- Modules start changing for unrelated reasons.\n- Tests become expensive because boundaries are unclear.\n- Infrastructure concerns leak into use cases or domain logic.\n- A new reference project or documentation link changes the decision context materially.\n\n---\nLast validation: <YYYY-MM-DD>\nOwner: Solution Architect\nStatus: Active\n""",
    )
    write_if_missing(
        d["templates"] / "doc-template.md",
        """# <Title>\n\n## Objective\n<what problem this document solves>\n\n## Scope\n<what is in and out>\n\n## Main Content\n<rules, instructions, flows>\n\n## Risks / Trade-offs\n<trade-offs>\n\n## Validation\n<how to validate>\n\n---\nLast validation: <YYYY-MM-DD>\nOwner: <team/person>\nStatus: Draft | Active | Deprecated\n""",
    )
    write_if_missing(
        d["docs"] / "30-delivery-ops" / "sensors-feedback-policy.md",
        """# Sensors Feedback Policy\n\n## Objective\nCreate an explicit feedback loop for AI-assisted work.\n\nGuides tell agents how to act. Sensors tell agents whether the action was good enough.\n\n## Core Flow\n```text\nGuides -> Agent executes -> Sensors evaluate -> Agent corrects -> Review finalizes\n```\n\n## Required Policy\n- Every non-trivial task must define which sensors are required before execution starts.\n- Agents must record which sensors were used and what each sensor reported.\n- A task is not `done` when required sensors fail without explicit risk acceptance.\n- Fast sensors should run during coding sessions when available.\n- Medium sensors should run before finalizing task work.\n- Heavy sensors may run in PR, scheduled, or critical-change workflows.\n\n## First Sensor Runner\n`scripts/ai-quality-gate.sh` is the first baseline sensor runner.\n\nIt should check governance files, run available build/test/static sensors without installing new tools, produce a sensor feedback report, return a non-zero exit code when required sensors fail, and keep generated reports out of version control unless a team explicitly promotes one as task evidence.\n\n## Sensors Sidecar Mode\n`ai-first-bootstrap sensors --watch` runs a local sidecar during coding sessions.\n\nThe sidecar repeats available sensors on intervals and prints a compact status table for runners such as `tests`, `lint`, `typecheck`, `semgrep`, `structure`, `cov`, and `secrets`.\n\nSidecar mode should not install tools automatically. Missing tools or scripts are reported as `skip` with a reason.\n\n---\nLast validation: 2026-04-29\nOwner: Platform & Delivery\nStatus: Active\n""",
    )
    write_if_missing(
        d["templates"] / "sensor-feedback-report.md",
        """# Sensor Feedback Report\n\n## Metadata\n- Task ID:\n- Agent:\n- Date:\n- Project root:\n- Output root:\n- Sensor runner:\n\n## Guides Used\n- AI guidelines:\n- Architecture docs:\n- Agent docs:\n- Skills:\n- Task/spec:\n\n## Sensors Planned\n| Sensor | Type | Required? | Why |\n|---|---|---|---|\n| TBD | TBD | yes/no | TBD |\n\n## Sensors Executed\n| Sensor | Type | Result | Evidence |\n|---|---|---|---|\n| TBD | TBD | passed/failed/skipped | TBD |\n\n## Findings\n\n### Blocking\n- TBD\n\n### Non-Blocking\n- TBD\n\n## Corrections\n- TBD\n\n## Final Status\n- Status: `passed | failed | blocked | needs_human_review`\n- Summary:\n- Next action:\n""",
    )


def cmd_inventory(context: BootstrapContext) -> None:
    d = ensure_dirs(context.output_root)
    md_files = sorted(
        rel(path, context.project_root)
        for path in iter_repo_files(context.project_root)
        if path.suffix.lower() == ".md"
    )
    out = d["index"] / "md-inventory.txt"
    out.write_text("\n".join(md_files) + ("\n" if md_files else ""), encoding="utf-8")
    log(f"Inventory complete: {len(md_files)} markdown files")


def cmd_architecture(context: BootstrapContext) -> None:
    d = ensure_dirs(context.output_root)
    out = d["docs"] / "10-architecture" / "current-architecture-snapshot.md"
    out.write_text(render_architecture_snapshot(context.project_root), encoding="utf-8")
    log(f"Architecture snapshot updated: {out}")
    log("Next step: ask the AI/Solution Architect to analyze this snapshot before selecting or changing architecture.")


def cmd_index(context: BootstrapContext) -> None:
    d = ensure_dirs(context.output_root)
    write_if_missing(
        d["index"] / "README.md",
        """# Technical Docs - Canonical Index\n\n## Usage rules\n- This is the official documentation entry point.\n- Legacy/conflicting docs should be moved to docs/99-legacy.\n\n## Sections\n- 10-architecture\n- 20-domain\n- 30-delivery-ops\n- 40-api\n- 50-testing\n- 90-adr\n- 99-legacy\n\n## Canonical Architecture Docs\n- `docs/10-architecture/current-architecture-snapshot.md`: generated current-state structure snapshot for existing projects.\n- `docs/10-architecture/architecture-brainstorm.md`: initial architecture decision flow and references area.\n\n## Canonical Delivery Docs\n- `docs/30-delivery-ops/sensors-feedback-policy.md`: feedback loop policy for sensors, quality gates, and agent correction.\n\n## Canonical Agent Docs\n- `docs/ai-agents/11-skills-usage-policy.md`: rules for selecting, loading, applying, and recording skills.\n- `docs/ai-agents/12-skills-catalog.md`: desired, candidate, approved, installed, rejected, and deprecated skills.\n""",
    )
    write_if_missing(
        d["index"] / "documentation-catalog.md",
        """# Documentation Catalog\n\n| path | type | status | canonical? | notes |\n|---|---|---|---|---|\n| docs/10-architecture/current-architecture-snapshot.md | generated architecture evidence | Generated | yes | Current project structure snapshot used before selecting or changing architecture. |\n| docs/10-architecture/architecture-brainstorm.md | architecture decision workflow | Active | yes | Initial brainstorm for selecting layered, DDD, CQRS, hybrid, or other architecture styles. |\n| docs/30-delivery-ops/sensors-feedback-policy.md | delivery feedback policy | Active | yes | Defines sensors, cost classes, baseline quality gate behavior, and required evidence. |\n| docs/templates/sensor-feedback-report.md | task evidence template | Active | yes | Standard template for structured sensor feedback reports. |\n| docs/ai-agents/11-skills-usage-policy.md | agent execution policy | Active | yes | Rules for selecting, loading, applying, and recording skills. |\n| docs/ai-agents/12-skills-catalog.md | skills catalog | Active | yes | Tracks reusable skills to research, approve, install, use, reject, or deprecate. |\n""",
    )
    write_if_missing(
        d["index"] / "ai-retrospective-log.md",
        """# AI Retrospective Log\n\nDate:\nChange executed:\nObserved recurring issue:\nRule/prompt/sensor added:\nExpected impact:\n""",
    )


def cmd_agents(context: BootstrapContext) -> None:
    d = ensure_dirs(context.output_root)
    agents = {
        "00-documentation-curator.md": "Inventory, classify, normalize, and maintain canonical technical documentation.",
        "01-solution-architect.md": "Run architecture brainstorms and define decisions/trade-offs aligned with maintainability.",
        "02-spec-analyst.md": "Refine requirements into acceptance criteria and edge cases.",
        "03-developer.md": "Implement changes incrementally while preserving architecture boundaries.",
        "04-test.md": "Design/update tests and expose behavior gaps.",
        "05-platform-delivery.md": "Ensure CI/CD, deploy, observability, and operational reliability.",
        "10-security-reviewer.md": "Identify, prioritize, and drive remediation of common application security risks before completion.",
        "06-code-reviewer.md": "Review PRs with high architectural rigor and bug/performance focus.",
    }
    for filename, mission in agents.items():
        extra_architect_guidance = ""
        if filename == "01-solution-architect.md":
            extra_architect_guidance = "\n## Architecture brainstorm responsibilities\n- For existing projects, require `docs/10-architecture/current-architecture-snapshot.md` and analyze the current architecture before recommending changes.\n- For existing projects, ask whether the user has an architecture recommendation; if not, preserve the detected architecture and improve incrementally by default.\n- Use `docs/10-architecture/architecture-brainstorm.md` when the architecture style is not already decided.\n- For new projects, ask for the desired architecture style; use Clean Code + pragmatic Clean Architecture by default when no specialized style is requested.\n- Compare candidate styles such as layered architecture, Clean Architecture, modular monolith, DDD, CQRS, event-driven architecture, and microservices.\n- Reserve and maintain a references section with links to existing projects, repositories, articles, and documentation used as knowledge base.\n- Record explicit non-goals so the team knows which patterns were intentionally deferred.\n"

        write_if_missing(
            d["agents"] / filename,
            f"""# {filename.replace('-', ' ').replace('.md', '').title()}\n\n## Mission\n{mission}\n\n## Input\n- Relevant context\n- Standards and constraints\n- Existing projects, documentation links, and references when relevant\n\n## Required output\n- Decision/result\n- Risks and trade-offs\n- Actionable next steps\n- References used or missing when relevant\n- Sensors planned/executed/skipped and results\n- Sensor feedback report link when created\n\n## Constraints\n- Respect the selected architecture style and relevant Clean Architecture, DDD, CQRS, and SOLID principles.\n- Do not force patterns without project forces that justify them.\n- Do not move business rules to wrong layers.\n{extra_architect_guidance}""",
        )
    write_if_missing(
        d["agents"] / "07-routing-policy.md",
        """# 07 Agent Routing Policy\n\n## Objective\nGuarantee intelligent agent selection, prioritizing specialized knowledge over general execution.\n\n## Mandatory rules\n- Select the specialist agent first whenever the prompt clearly matches a domain/scope specialist.\n- Use the default/general agent only as fallback or as final coordinator for integration.\n- Do not choose agents by convenience when a clear specialist exists.\n- After selecting the agent, check applicable skills using `11-skills-usage-policy.md`.\n\n## Tie-breaker criteria (in order)\n1. Prompt and use-case adherence.\n2. Ownership of affected module/folder.\n3. Lower architectural risk (boundary violations, coupling, accidental complexity).\n4. Historical success for similar tasks.\n""",
    )
    write_if_missing(
        d["agents"] / "08-context-engineering-policy.md",
        """# 08 Context Engineering Policy\n\n## Objective\nImprove coding-agent outcomes by curating context intentionally, with low noise and explicit quality controls.\n\n## Core principles\n- Context is not only a prompt; it includes rules, task instructions, tools/interfaces, workspace files, and conversation state.\n- Better context is usually smaller context: only load what is relevant for the active task.\n- Context setup must evolve incrementally and be reviewed regularly; avoid large upfront rule packs.\n\n## Mandatory operating rules\n- Before execution, define: scope, ownership, done criteria, and required checks.\n- Default intake is chat-first (no mandatory task file).\n- For non-trivial tasks, execution starts only after those fields are explicit in chat.\n""",
    )
    write_if_missing(
        d["agents"] / "09-autonomy-mode-policy.md",
        """# 09 Autonomy Mode Policy (Step vs Auto)\n\n## Objective\nControl agent autonomy by risk level, preserving velocity without sacrificing architecture and reliability.\n\n## Modes\n- `Step`: execute one bounded unit at a time with human confirmation between units.\n- `Auto`: execute multiple units autonomously until stop conditions are reached.\n\n## Operating rules\n1. Default to `Step` when two modes look equally plausible.\n2. `Auto` requires explicit scope boundary, done criteria, required checks, and stop conditions.\n3. `Auto` must stop and escalate to `Step` on repeated failing checks, ambiguity, architectural uncertainty, or security concerns.\n""",
    )
    write_if_missing(
        d["agents"] / "11-skills-usage-policy.md",
        """# 11 Skills Usage Policy\n\n## Objective\nEnsure agents reuse available skills and install approved skills when they materially improve execution quality, while preserving project architecture, security, and delivery policies.\n\nSkills are reusable knowledge/workflow packages. They help agents avoid recreating established methods from scratch, for example brainstorm facilitation, DDD modeling, CQRS design, event storming, security review, GitHub workflows, or artifact-specific work.\n\nSkills do not replace specialist routing, architecture decisions, security review, tests, or human approval.\n\n## Mandatory Rules\n- Before non-trivial work, check whether the user explicitly named a skill or whether the task clearly matches an available skill description.\n- If a skill applies, read its `SKILL.md` before execution and follow only the relevant workflow.\n- Prefer project-specific or domain-specific skills over generic skills when both apply.\n- Use the smallest set of skills that covers the task; do not load skills just in case.\n- Announce which skills are being used and why.\n- If a relevant skill is missing, unavailable, or blocked, state that and continue with the best fallback.\n- If a repeated capability gap appears, propose adding a skill to `docs/ai-agents/12-skills-catalog.md`.\n- Before creating a custom workflow from scratch, check whether an existing skill can be reused, installed, or adapted.\n- Skills must not override `AI_GUIDELINES.md`, architecture decisions, security rules, autonomy mode, or explicit user instructions.\n- When skill guidance conflicts with project policy, follow the stricter project policy or escalate before changing direction.\n\n## Selection Order\n1. Explicit user request for a named skill.\n2. Project/domain skill that matches the affected module or technology.\n3. Workflow skill that matches the artifact type, such as documents, presentations, spreadsheets, images, browser testing, GitHub, or transcription.\n4. Candidate skill from the skills catalog or trusted external source.\n5. Generic fallback with no skill when no relevant skill exists.\n\n## Skill Sourcing Protocol\nUse this protocol when the task would benefit from a skill that is not currently available.\n\n1. Identify the capability gap clearly, such as brainstorm, DDD modeling, CQRS design, or event storming.\n2. Search existing installed skills first.\n3. Search trusted curated/internal sources next.\n4. Search external repositories only when the source, license, maintenance state, and content are acceptable.\n5. Prefer installing or adapting a focused skill over writing a large generic prompt.\n6. Add candidate, installed, rejected, or desired skills to `docs/ai-agents/12-skills-catalog.md`.\n7. For skills that execute scripts or tools, review commands and security implications before use.\n\n## Execution Protocol\n1. Classify the task and route to the specialist agent.\n2. Select applicable skills after routing.\n3. Read only the required `SKILL.md` files and directly referenced resources needed for the task.\n4. Apply the skill workflow within the task scope and ownership boundaries.\n5. Run required checks and collect evidence.\n6. Record skills used in task tracking for non-trivial work.\n\n## Skill Lifecycle\n- `desired`: capability gap identified, skill not selected yet.\n- `candidate`: skill found but not reviewed or installed.\n- `approved`: reviewed and allowed for project use.\n- `installed`: available in the agent runtime.\n- `deprecated`: should no longer be used.\n- `rejected`: evaluated and intentionally not used.\n\n## Anti-Patterns\n- Loading every available skill as generic context.\n- Treating a skill as permission to bypass architecture or security review.\n- Using a broad generic skill when a project-specific skill exists.\n- Applying a skill workflow outside its artifact type or technology.\n- Hiding skill failures or silently falling back without telling the user.\n\n## Required Output for Non-Trivial Work\nInclude these fields in the task evidence:\n\n| Field | Content |\n|---|---|\n| Skills considered | Relevant available skills and why they did or did not apply. |\n| Skills used | Exact skill names used. |\n| Skills installed/adapted | New skills added for the task, if any. |\n| Skill evidence | `SKILL.md` workflow followed, scripts/tools used, and checks run. |\n| Conflicts | Any conflict with project policy and how it was resolved. |\n""",
    )
    write_if_missing(
        d["agents"] / "12-skills-catalog.md",
        """# 12 Skills Catalog\n\n## Objective\nTrack reusable skills that can accelerate agent work and reduce custom prompt/workflow creation from scratch.\n\nUse this catalog for skills already installed, skills to research, and skills rejected after review.\n\n## Catalog\n\n| Skill need | Skill name/source | Status | Link/source | Applies to | Why it matters | Review notes |\n|---|---|---|---|---|---|---|\n| Codex-guided project bootstrap | ai-first-bootstrap-runner | desired | This repository | First-time setup, multi-project context creation, storage strategy selection | Lets Codex guide the user through setup, recommend `global-codex`, run scripts, validate artifacts, and explain next steps. | Should stop before repository changes beyond `.gitignore`, network installation, destructive commands, or unclear permissions. |\n| Sensor execution and feedback | sensor-runner | desired | This repository | Running quality gates, collecting sensor feedback, preparing correction loops | Turns checks into structured feedback so agents can correct work before final review. | May start as part of `ai-first-bootstrap-runner`; should avoid installing tools without explicit approval. |\n| Architecture brainstorm facilitation | TBD | desired | TBD | Initial discovery, architecture choice, trade-off mapping | Avoids recreating brainstorm steps and prompts manually. | Search curated/internal skills first. |\n| DDD modeling | TBD | desired | TBD | Bounded contexts, aggregates, ubiquitous language, invariants | Reuses established DDD discovery and modeling workflows. | Must not force DDD into CRUD modules. |\n| CQRS design | TBD | desired | TBD | Read/write separation, command/query handlers, projections | Helps decide when CQRS is justified and how to keep it scoped. | Must require business/technical justification. |\n| Event storming / event-driven design | TBD | desired | TBD | Domain events, workflows, integration boundaries | Supports collaborative workflow discovery and async design. | Must include operational risk checks. |\n| ADR writing | TBD | desired | TBD | Architecture decision records | Keeps decisions concise, comparable, and traceable. | Should integrate with `docs/90-adr`. |\n| Clean Architecture for .NET | TBD | desired | TBD | New .NET apps, refactors, dependency boundaries | Provides pragmatic project structure and dependency rules. | Must avoid unnecessary abstractions. |\n\n## Review Checklist\n- Source is trusted enough for project use.\n- License allows use.\n- Skill is focused and not a broad prompt dump.\n- Skill instructions are compatible with `AI_GUIDELINES.md`.\n- Skill does not bypass security, architecture, or testing policies.\n- Scripts/tools referenced by the skill are reviewed before execution.\n- Skill has clear trigger conditions and expected output.\n\n## How to Update\n1. Add a row when a capability gap is identified.\n2. Move status from `desired` to `candidate` when a concrete skill/source is found.\n3. Move to `approved` or `rejected` after review.\n4. Move to `installed` only when the skill is available in the agent runtime.\n5. Add evidence or notes when a skill is used in a non-trivial task.\n""",
    )
    write_if_missing(
        d["templates"] / "agent-task-entry-template.md",
        """# Agent Task Entry Template\n\n## Task metadata\n- Task ID: `TASK-YYYYMMDD-XX`\n- Title:\n- Requestor:\n- Date:\n- Specialist agent:\n- Fallback/coordinator agent:\n- Status: `planned | in_progress | done | blocked`\n\n## Intake (chat-first)\n- Scope (in):\n- Scope (out):\n- Ownership (modules/folders):\n- Done criteria:\n- Required checks:\n- Required sensors:\n- Skills considered:\n- Skills used:\n\n## Feedback and evidence\n- Outcome summary:\n- Check evidence (commands/results):\n- Sensors used:\n- Sensor feedback report:\n- Skill evidence:\n- Reviewer feedback:\n""",
    )
    write_if_missing(
        d["docs"] / "30-delivery-ops" / "agent-task-progress.md",
        """# Agent Task Progress\n\nStatus legend:\n- `planned`: scoped but not started\n- `in_progress`: currently being executed\n- `done`: completed with checks/evidence\n- `blocked`: waiting for dependency/decision\n\n## Task board\n\n| task_id | title | specialist_agent | scope_owner | status | done_criteria_met | checks | sensors | feedback | updated_at |\n|---|---|---|---|---|---|---|---|---|---|\n""",
    )


def cmd_gate(context: BootstrapContext) -> None:
    d = ensure_dirs(context.output_root)
    gate = d["scripts"] / "ai-quality-gate.sh"
    write_if_missing(
        gate,
        f"""#!/usr/bin/env bash
set -uo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${{BASH_SOURCE[0]}}")" && pwd)"
ARTIFACT_ROOT="$(cd -- "${{SCRIPT_DIR}}/.." && pwd)"
PROJECT_ROOT="${{AI_FIRST_PROJECT_ROOT:-{context.project_root.as_posix()}}}"
REPORT_PATH="${{AI_FIRST_SENSOR_REPORT:-${{ARTIFACT_ROOT}}/docs/30-delivery-ops/sensor-feedback-report.generated.md}}"

failures=0
mkdir -p "$(dirname "${{REPORT_PATH}}")"

cat >"${{REPORT_PATH}}" <<EOF
# Sensor Feedback Report

## Metadata

- Date: $(date -u +"%Y-%m-%dT%H:%M:%SZ")
- Project root: ${{PROJECT_ROOT}}
- Artifact root: ${{ARTIFACT_ROOT}}
- Sensor runner: scripts/ai-quality-gate.sh

## Sensors Executed

| Sensor | Type | Required | Result | Evidence |
|---|---|---|---|---|
EOF

append_result() {{
  local name="$1"
  local type="$2"
  local required="$3"
  local result="$4"
  local evidence="$5"
  evidence="${{evidence//$'\\n'/<br>}}"
  evidence="${{evidence//|/\\\\|}}"
  printf '| %s | %s | %s | %s | %s |\\n' "${{name}}" "${{type}}" "${{required}}" "${{result}}" "${{evidence}}" >>"${{REPORT_PATH}}"
}}

run_sensor() {{
  local name="$1"
  local type="$2"
  local required="$3"
  local command="$4"
  local output
  echo "[sensor] ${{name}}"
  if output="$(bash -lc "${{command}}" 2>&1)"; then
    append_result "${{name}}" "${{type}}" "${{required}}" "passed" "${{output:-OK}}"
  else
    append_result "${{name}}" "${{type}}" "${{required}}" "failed" "${{output:-Command failed}}"
    if [ "${{required}}" = "yes" ]; then
      failures=$((failures + 1))
    fi
  fi
}}

skip_sensor() {{
  append_result "$1" "$2" "no" "skipped" "$3"
}}

require_file() {{
  local path="$1"
  local name="$2"
  if [ -f "${{path}}" ]; then
    append_result "${{name}}" "governance" "yes" "passed" "${{path}}"
  else
    append_result "${{name}}" "governance" "yes" "failed" "Missing ${{path}}"
    failures=$((failures + 1))
  fi
}}

echo "[1/5] governance sensors"
require_file "${{ARTIFACT_ROOT}}/AI_GUIDELINES.md" "AI guidelines present"
require_file "${{ARTIFACT_ROOT}}/docs/10-architecture/current-architecture-snapshot.md" "Architecture snapshot present"
require_file "${{ARTIFACT_ROOT}}/docs/10-architecture/architecture-brainstorm.md" "Architecture brainstorm present"
require_file "${{ARTIFACT_ROOT}}/docs/30-delivery-ops/sensors-feedback-policy.md" "Sensors policy present"
require_file "${{ARTIFACT_ROOT}}/docs/30-delivery-ops/agent-task-progress.md" "Task tracker present"
require_file "${{ARTIFACT_ROOT}}/docs/templates/agent-task-entry-template.md" "Task template present"
require_file "${{ARTIFACT_ROOT}}/docs/templates/sensor-feedback-report.md" "Sensor report template present"
require_file "${{ARTIFACT_ROOT}}/docs/ai-agents/07-routing-policy.md" "Routing policy present"
require_file "${{ARTIFACT_ROOT}}/docs/ai-agents/08-context-engineering-policy.md" "Context policy present"
require_file "${{ARTIFACT_ROOT}}/docs/ai-agents/09-autonomy-mode-policy.md" "Autonomy policy present"
require_file "${{ARTIFACT_ROOT}}/docs/ai-agents/10-security-reviewer.md" "Security reviewer present"
require_file "${{ARTIFACT_ROOT}}/docs/ai-agents/11-skills-usage-policy.md" "Skills policy present"
require_file "${{ARTIFACT_ROOT}}/docs/ai-agents/12-skills-catalog.md" "Skills catalog present"

echo "[2/5] security sensors"
if command -v gitleaks >/dev/null 2>&1; then
  run_sensor "gitleaks secret scan" "security" "yes" "cd \\"${{PROJECT_ROOT}}\\" && gitleaks detect --source . --redact"
else
  skip_sensor "gitleaks secret scan" "security" "gitleaks not installed"
fi

echo "[3/5] .NET sensors"
if command -v dotnet >/dev/null 2>&1 && find "${{PROJECT_ROOT}}" -maxdepth 3 \\( -name "*.sln" -o -name "*.csproj" \\) | grep -q .; then
  run_sensor ".NET build" "static/build" "yes" "cd \\"${{PROJECT_ROOT}}\\" && dotnet build"
  run_sensor ".NET tests" "test" "yes" "cd \\"${{PROJECT_ROOT}}\\" && dotnet test"
else
  skip_sensor ".NET build" "static/build" "dotnet not installed or no .NET project found"
  skip_sensor ".NET tests" "test" "dotnet not installed or no .NET project found"
fi

echo "[4/5] Node/TypeScript sensors"
if command -v npm >/dev/null 2>&1 && [ -f "${{PROJECT_ROOT}}/package.json" ]; then
  run_sensor "npm typecheck" "static/typecheck" "yes" "cd \\"${{PROJECT_ROOT}}\\" && npm run typecheck --if-present"
  run_sensor "npm tests" "test" "yes" "cd \\"${{PROJECT_ROOT}}\\" && npm test --if-present"
else
  skip_sensor "npm typecheck" "static/typecheck" "npm not installed or package.json not found"
  skip_sensor "npm tests" "test" "npm not installed or package.json not found"
fi

echo "[5/5] summary"
cat >>"${{REPORT_PATH}}" <<EOF

## Final Status

- Status: $([ "${{failures}}" -eq 0 ] && echo "passed" || echo "failed")
- Blocking failures: ${{failures}}
EOF

echo "Sensor feedback report: ${{REPORT_PATH}}"

if [ "${{failures}}" -ne 0 ]; then
  echo "FAILED: ${{failures}} required sensor(s) failed"
  exit 1
fi

echo "OK: all required sensors passed"
""",
    )
    gate.chmod(0o755)
    log(f"Executable: {gate}")


def cmd_all(context: BootstrapContext) -> None:
    cmd_init(context)
    cmd_index(context)
    cmd_agents(context)
    cmd_architecture(context)
    cmd_gate(context)
    cmd_inventory(context)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="AI First bootstrap for .NET projects")
    parser.add_argument(
        "command",
        choices=["help", "init", "inventory", "architecture", "index", "agents", "gate", "sensors", "all"],
    )
    parser.add_argument(
        "--project-root",
        default=None,
        help="Project root to analyze (defaults to current directory).",
    )
    parser.add_argument(
        "--root",
        default=None,
        help="Legacy alias for --project-root.",
    )
    parser.add_argument(
        "--output-root",
        default=None,
        help="Where AI-first artifacts are generated. If omitted, uses --storage strategy.",
    )
    parser.add_argument(
        "--storage",
        choices=["global-codex", "repo-local"],
        default="global-codex",
        help="Default output strategy when --output-root is omitted.",
    )
    parser.add_argument(
        "--watch",
        action="store_true",
        help="For sensors: keep running sensor checks as a sidecar.",
    )
    parser.add_argument(
        "--iterations",
        type=int,
        default=None,
        help="For sensors --watch: number of refresh cycles. Omit for continuous mode.",
    )
    parser.add_argument(
        "--tick-seconds",
        type=int,
        default=5,
        help="For sensors --watch: seconds between sidecar refresh cycles.",
    )
    parser.add_argument(
        "--sensor-timeout",
        type=int,
        default=120,
        help="For sensors: timeout in seconds for each sensor command.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    if args.command == "help":
        print("Commands: help | init | inventory | architecture | index | agents | gate | sensors | all")
        print("Example: ai-first-bootstrap all --project-root /path/to/project")
        print("Example (sensors once): ai-first-bootstrap sensors --project-root /path/to/project")
        print("Example (sidecar):      ai-first-bootstrap sensors --project-root /path/to/project --watch")
        print("Example (global .codex): ai-first-bootstrap all --project-root /path/to/project --storage global-codex")
        print("Example (local .codex):  ai-first-bootstrap all --project-root /path/to/project --storage repo-local")
        print("Example (custom path):   ai-first-bootstrap all --project-root /path/to/project --output-root /path/to/.codex/ai-first")
        return

    context = resolve_context(args)
    persist_project_registry(context)
    ensure_gitignore_entries(context)
    log(f"Project root: {context.project_root}")
    log(f"Output root: {context.output_root}")
    log(f"Project id: {context.project_id}")

    if args.command == "init":
        cmd_init(context)
    elif args.command == "inventory":
        cmd_inventory(context)
    elif args.command == "architecture":
        cmd_architecture(context)
    elif args.command == "index":
        cmd_index(context)
    elif args.command == "agents":
        cmd_agents(context)
    elif args.command == "gate":
        cmd_gate(context)
    elif args.command == "sensors":
        cmd_sensors(context, args.watch, args.iterations, args.tick_seconds, args.sensor_timeout)
    elif args.command == "all":
        cmd_all(context)


if __name__ == "__main__":
    main()
