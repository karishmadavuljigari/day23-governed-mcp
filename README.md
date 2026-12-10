

\# Governed MCP Tool — Snowflake and Databricks



\## 1. Project overview



This project demonstrates a governed, read-only Model Context Protocol (MCP) server that retrieves employee leave-summary data from Snowflake and Databricks.



The implementation includes:

\- Role-based authorization before database access.

\- Snowflake key-pair authentication.

\- Databricks OAuth machine-to-machine authentication using restricted-query scope.

\- Fixed SQL query templates and bound parameters.

\- Maximum row limits and query timeouts.

\- User-scoped caching.

\- Pseudonymized audit logging.

\- Minimal MCP tool responses.

\- Automated security and connector tests.



\*\*Implementation status:\*\* Both Snowflake and Databricks have been connected and tested against live sandbox workspaces. Both MCP tools return the expected synthetic leave-summary records.



\## 2. Technology stack



\- Python 3.12

\- MCP SDK

\- Snowflake Python Connector

\- Databricks SQL Connector

\- Databricks OAuth

\- Pydantic

\- python-dotenv

\- pytest

\- Ruff

\- openpyxl



\## 3. Available MCP tools



\### `get\_leave\_summary`



Retrieves the configured demo user's leave summary from Snowflake.



\### `get\_leave\_summary\_databricks`



Retrieves the configured demo user's leave summary from Databricks.



Both tools:

\- Accept no employee ID or arbitrary SQL from the caller.

\- Apply authorization before opening a database connection.

\- Use the configured demo identity.

\- Return only leave type, days used, and days remaining.

\- Use user-scoped caching and audit logging.



\## 4. Architecture and access control



The request flow is:



1\. Load the server-configured demo identity.

2\. Check the user's role and query permission.

3\. Check the user-scoped cache.

4\. Open the appropriate read-only database connection on a cache miss.

5\. Execute a fixed, parameterized query.

6\. Return only the required fields.

7\. Cache the result and write an audit event.



\### Access rules



| Role | Own leave | Team leave | Company leave |

|---|---|---|---|

| Employee | Allowed | Denied | Denied |

| Manager | Allowed | Allowed | Denied |

| HR administrator | Allowed | Allowed | Allowed |



The current MCP tools expose own-leave summaries only. Team and company permissions are defined in the authorization layer but do not yet have separate MCP query tools.



\## 5. Database security



\### Snowflake



\- RSA key-pair authentication.

\- Dedicated service user: `DAY23\_MCP\_SERVICE`.

\- Dedicated read-only role: `DAY23\_READONLY\_ROLE`.

\- SELECT access to the synthetic leave-summary table.

\- Bound query parameters and a configured row limit.



\### Databricks



\- Dedicated service principal: `day23-governed-mcp`.

\- OAuth machine-to-machine authentication.

\- Restricted-query OAuth scope.

\- SELECT-only access to the synthetic leave-summary table.

\- Bound query parameters and statement timeout.



Credentials and private keys are stored locally in `.env` and the `keys` directory. They must never be committed to Git.



\## 6. Security controls



\- Authorization before database connection.

\- Fixed SQL query templates.

\- Bound SQL parameters to prevent injection.

\- Employee ID validation.

\- Maximum row limit of 100.

\- Query timeout bounded to 30 seconds.

\- User-scoped cache keys.

\- Cache TTL bounded to 300 seconds.

\- HMAC-based pseudonymous user references in audit logs.

\- Minimal returned fields.

\- Read-only database service identities.



\## 7. Local setup



Create and activate a virtual environment:



```cmd

python -m venv .venv

.venv\\Scripts\\activate

```



Install dependencies:



```cmd

pip install -r requirements.txt

```



Create the local environment file:



```cmd

copy .env.example .env

```



Configure the required sandbox credentials and settings in `.env`.



Snowflake also requires the private key file at the configured path.



Never commit `.env`, private keys, or client secrets.



\## 8. Run the MCP server



From the project directory:



```cmd

python -m app.main

```



The server uses standard input/output (stdio) transport.



The current local demo identity is configured through `DEMO\_USER\_ID` and `DEMO\_USER\_ROLE`, defaulting to `EMP001` and `employee`.



\*\*Important limitation:\*\* This is a server-configured local demo identity, not authenticated per-caller identity propagation. It is suitable for a controlled single-user demonstration, not a production multi-user deployment.



\## 9. Run tests and code-quality checks



Run all tests:



```cmd

python -m pytest -v

```



Run Ruff:



```cmd

ruff check .

```



The completed test suite contains 20 passing tests covering authorization, cache isolation, connector behavior, parameter binding, SQL injection attempts, row limits, timeout validation, and MCP tool behavior.



Live database queries were also tested separately against both sandbox environments.



\## 10. Documentation and ROI



\- `docs/design\_note.md` — architecture, access rules, security controls, and limitations.

\- `docs/lakehouse\_note.md` — lakehouse architecture and MCP placement.

\- `day23\_roi\_model.xlsx` — editable illustrative ROI model.

\- `create\_roi\_model.py` — script used to generate the ROI workbook.



The ROI assumptions are illustrative and must be replaced with measured business figures before making an actual investment decision.



\## 11. Known limitations and future improvements



1\. Replace the server-configured demo identity with verified caller authentication and trusted role claims.

2\. Add authenticated multi-user identity propagation.

3\. Implement separate team and company leave-summary tools with appropriate authorization.

4\. Add live integration tests for both sandbox environments.

5\. Monitor service-principal credential rotation and audit retention.

6\. Add operational monitoring for query failures, latency, and cache behavior.



\## 12. Project status



The following are implemented and verified:



\- Snowflake live connection and parameterized query.

\- Databricks live OAuth M2M connection and parameterized query.

\- Two registered MCP tools.

\- Authorization and user-scoped caching.

\- Pseudonymized audit logging.

\- 20 passing automated tests.

\- Ruff code-quality checks passing.

\- Design note, lakehouse note, and ROI workbook.
