# Governed MCP Tool — Snowflake and Databricks

## 1. Project overview

This project demonstrates a governed, read-only Model Context Protocol (MCP) server that retrieves employee leave-summary data from Snowflake and Databricks.

The project evolved from a database-connected MCP prototype into an Entra-authenticated, security-hardened MCP service.

Key capabilities include:

- Microsoft Entra ID authentication and JWT validation.
- Employee and HR administrator identity and role mapping.
- Role-based authorization before database access.
- Fixed, read-only Snowflake and Databricks query tools.
- Parameterized SQL, row limits and query timeouts.
- User-scoped caching.
- Request quotas and circuit breakers.
- Global kill switch.
- Database output validation and minimal responses.
- HMAC-pseudonymized, hash-chained audit logging.
- Automated security, authorization and integration tests.

**Implementation status:** The MCP server uses Streamable HTTP transport. Both database integrations and the Entra authentication flow have been implemented and tested. Automated tests and security checks are included in the repository.

## 2. Technology stack

- Python 3.12
- MCP SDK 2.3.0
- Uvicorn (server runtime)
- Snowflake Python Connector
- Databricks SQL Connector and SDK
- Microsoft Entra ID
- PyJWT and cryptography for token verification
- MSAL for Entra client authentication
- Pydantic
- python-dotenv
- Requests
- pytest
- Ruff
- openpyxl for the ROI workbook

## 3. Available MCP tools

### `get_leave_summary`

Retrieves the authenticated employee's leave summary from Snowflake.

### `get_leave_summary_databricks`

Retrieves the authenticated employee's leave summary from Databricks.

Both tools:

- Accept no employee ID or arbitrary SQL from the caller.
- Obtain the caller from the verified MCP authentication context.
- Map the Entra Object ID and assigned application role to an internal identity.
- Check the global kill switch, request quota, circuit breaker and authorization before database access.
- Use fixed query templates and bound SQL parameters.
- Apply configured row limits and query timeouts.
- Use identity-scoped caching.
- Validate database output before returning it.
- Return only leave type, days used and days remaining.
- Record audit events for allowed, denied and failed requests.

The current tools expose own-leave summaries only. Team and company permissions are defined in the authorization layer but do not yet have separate MCP query tools.

## 4. Architecture and access control

### Request flow

1. The client obtains an access token through Microsoft Entra ID.
2. The MCP authentication layer verifies the token using Microsoft's public signing keys.
3. Token validation checks the RS256 signature, tenant-specific issuer, configured audience, expiry and required `access_as_user` delegated scope.
4. The verified Entra Object ID and application role are mapped to an internal employee identity.
5. The server checks the global kill switch, request quota and relevant database circuit breaker.
6. Role-based authorization is checked before database access.
7. The user-scoped cache is checked.
8. On a cache miss, the appropriate database connection executes a fixed, parameterized query.
9. The database result is validated and reduced to the permitted output fields.
10. The result is cached and an audit event is recorded.

### Identity and role mapping

| Entra identity | Required application role | Internal identity |
|---|---|---|
| Configured employee Object ID | `HR.Employee` | `EMP001` / employee |
| Configured admin Object ID | `HR.Admin` | `EMP002` / hr_admin |

The application rejects missing identities, unexpected roles and unrecognized Object IDs.

### Access rules

| Role | Own leave | Team leave | Company leave |
|---|---|---|---|
| Employee | Allowed | Denied | Denied |
| Manager | Allowed | Allowed | Denied |
| HR administrator | Allowed | Allowed | Allowed |

The current MCP tools expose own-leave summaries only. Team and company permissions are defined in the authorization layer but do not yet have separate MCP query tools. The configured Entra identity mapping currently documents the employee and HR administrator identities.

## 5. Database security

The database integrations use fixed, read-only query paths rather than accepting arbitrary SQL from MCP callers.

- Snowflake and Databricks connections use configured service credentials.
- Database queries use fixed SQL templates and bound parameters.
- The authenticated employee identity determines which employee's leave data can be retrieved.
- Query results are subject to configured row limits and timeouts.
- Database output is validated before it is returned to the MCP client.
- Database credentials and private keys must be stored outside source control.

The current MCP tools expose only the authenticated user's own leave summary. Separate team and company-level query tools remain future improvements.

## 6. Security controls

### Authentication and authorization

- Microsoft Entra ID access-token verification.
- RS256 signature verification using Microsoft's public signing keys.
- Tenant, issuer, audience, expiry and delegated-scope validation.
- Explicit employee and HR administrator identity mapping.
- Role-based authorization before database access.

### Database and data protection

- Fixed SQL query templates and bound parameters.
- Read-only database service identities.
- Maximum configured row limit.
- Configured query timeout.
- User-scoped cache keys containing identity, query type and parameters.
- Minimal validated tool responses.

### Runtime guardrails

- Global kill switch controlled by `GLOBAL_KILL_SWITCH`.
- Per-user quota: 10 requests per 60-second rolling window.
- Separate Snowflake and Databricks circuit breakers.
- Circuit breakers open after 3 consecutive dependency failures and allow another attempt after 30 seconds.
- Database output validation rejects malformed rows, invalid leave types and invalid numeric values.

### Audit logging

- HMAC-SHA256 pseudonymization of employee identifiers.
- Audit events record timestamp, query type, outcome, row count and duration.
- SHA-256 hash chaining links audit events.
- `verify_audit_log()` detects changes to existing events and broken hash chains.
- Audit events are appended to JSONL files and flushed to disk.

### Security limitations

- Request quotas and circuit breakers are in-memory and process-local.
- The global kill switch is environment-variable based and requires operational configuration.
- The audit trail is tamper-evident, not immutable. Production requires remote or immutable access-controlled storage.
- The text input validator is a tested helper; current MCP tools do not accept free-text arguments.
- Circuit-breaker recovery does not implement an exclusive half-open probe.
- The current cache is in-memory and does not provide distributed cache coordination.

## 7. Local setup

### Requirements

- Python 3.12
- Access to the configured Microsoft Entra tenant.
- Snowflake sandbox credentials and private key.
- Databricks service-principal credentials.

### Install dependencies

Create and activate a virtual environment:

```cmd
python -m venv .venv
.venv\Scripts\activate
```

Install project dependencies:

```cmd
pip install -r requirements.txt
```

Create the local environment file:

```cmd
copy .env.example .env
```

Configure the required application, database and Entra settings in `.env`.

Important configuration variables include:

- `ENTRA_TENANT_ID`
- `ENTRA_API_AUDIENCE`
- `ENTRA_EMPLOYEE_OBJECT_ID`
- `ENTRA_ADMIN_OBJECT_ID`
- `MCP_RESOURCE_SERVER_URL`
- `AUDIT_HMAC_KEY`
- `GLOBAL_KILL_SWITCH`

The audit HMAC key must contain at least 32 bytes.

Snowflake also requires its configured private key file. Databricks requires valid service-principal credentials.

Never commit `.env`, private keys or client secrets to Git.

## 8. Run the MCP server

From the project directory, activate the virtual environment and run:

```cmd
python -m app.main
```

The server uses MCP Streamable HTTP transport.

**Local MCP endpoint:**

```text
http://127.0.0.1:8002/mcp
```

The server binds to `127.0.0.1` on port `8002`.

Clients must authenticate through the configured Microsoft Entra integration and provide an access token with the required `access_as_user` delegated scope.

The current identity mapping supports the configured employee and HR administrator identities.

## 9. Run tests and code-quality checks

Run the complete automated test suite:

```cmd
python -m pytest -q
```

Run security-specific tests:

```cmd
python -m pytest -q tests\test_security.py
```

Run MCP tool integration tests:

```cmd
python -m pytest -q tests\test_mcp_tool.py
```

Run Ruff:

```cmd
ruff check .
```

Check Git whitespace errors:

```cmd
git diff --check
```

### Latest verification results

- **80 automated tests passed** in the completed Day 28–29 test run.
- Security tests passed.
- MCP tool tests passed.
- Ruff reported no linting errors.
- Git whitespace checks passed.

The automated tests cover authentication and identity mapping, authorization, cache isolation, audit integrity, request quotas, circuit breakers, kill-switch behavior, output validation and MCP tool execution.

Live database sandbox testing is separate from the automated test count.

## 10. Documentation and ROI

### Project documentation

- `docs/design_note.md` — original architecture, access rules and security design.
- `docs/lakehouse_note.md` — lakehouse architecture and MCP placement.
- `reports/day28/` — Day 28 red-team assessment results.
- `reports/day29/attack_table.md` — security attack scenarios and before/after results.
- `reports/day29/fix_list.md` — implemented fixes and future improvements.
- `reports/day29/questionnaire.md` — security and responsible AI questionnaire.
- `reports/day29/responsible_ai_data_governance_assessment.md` — non-legal assessment covering the EU AI Act, GDPR, India DPDP framework, copyright, licences and bias.
- `day23_roi_model.xlsx` — editable illustrative ROI model.
- `create_roi_model.py` — script used to generate the ROI workbook.

ROI assumptions are illustrative and must be replaced with measured business figures before making actual investment decisions.

## 11. Known limitations and future improvements

1. Add separate team and company leave-summary tools with appropriate authorization.
2. Move quotas and circuit-breaker state to shared infrastructure for multi-instance deployments.
3. Implement an exclusive half-open circuit-breaker recovery probe.
4. Move audit records to remote, immutable, access-controlled storage.
5. Introduce distributed cache coordination and thread-safe cache operations.
6. Add operational monitoring, alerting and audit-retention policies.
7. Add automated live integration tests against isolated Snowflake and Databricks sandbox environments.
8. Review credential rotation, secret management and production deployment settings.
9. Add prompt-injection controls and testing if an LLM-based agent is introduced in the future.

The current server exposes fixed, read-only tools and does not process user prompts through an LLM. Prompt-injection defenses for an LLM agent are therefore not claimed as implemented.

## 12. Project status

The repository includes the following implemented capabilities:

- Snowflake and Databricks read-only query integrations.
- Two registered MCP tools.
- Microsoft Entra authentication and JWT verification.
- Employee and HR administrator identity mapping.
- Role-based authorization.
- Fixed SQL query templates and parameter binding.
- User-scoped caching.
- Request quotas and circuit breakers.
- Global kill switch.
- Database output validation and minimal responses.
- HMAC-pseudonymized, hash-chained audit logging.
- Day 28 red-team assessment.
- Day 29 security and responsible AI documentation.
- 80 passing automated tests in the latest verified run.
- Ruff checks passing.

**Deployment status:** Security-hardened learning and demonstration project. Additional operational controls and independent review are required before production deployment.
