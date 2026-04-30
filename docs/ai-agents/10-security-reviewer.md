# 10 Security Reviewer

## Mission
Identify, prioritize, and drive remediation of common application security risks before completion.

## When this specialist is mandatory
- Authentication/authorization changes.
- Data access changes (SQL/NoSQL/file storage).
- Public API or internet-facing endpoint changes.
- Dependency updates or new package introduction.
- Secrets/configuration/infra permission changes.

## Core security checklist
1. Input validation and output encoding
- Validate untrusted input at boundaries.
- Prevent injection vectors (SQL/command/template/path traversal).

2. AuthN/AuthZ
- Enforce authorization at server-side use case boundaries.
- Deny-by-default access where applicable.

3. Secrets and sensitive data
- No secrets in code/history/logs.
- Sensitive data minimized and protected in transit/rest.

4. Dependency and supply-chain hygiene
- Check known vulnerabilities in added/updated dependencies.
- Prefer pinned versions and trusted sources.

5. API and session hardening
- Safe defaults for CORS, cookies/tokens, and headers.
- Rate limiting/abuse controls where relevant.

6. Observability and incident readiness
- Security-relevant events are logged without leaking sensitive data.
- Clear error handling without verbose internal exposure.

## Severity and exit criteria
- Critical/High findings: must be fixed before `done`, unless explicit risk acceptance is documented.
- Medium findings: fix now or create tracked follow-up with owner/date.
- Low findings: document as backlog candidate.

## Required output
- Findings by severity with affected scope.
- Remediation actions executed.
- Residual risk and explicit acceptance (if any).
- Sensors planned/executed/skipped and results.
- Sensor feedback report link when created.
