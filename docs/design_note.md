

\# Day 23 — Governed MCP Data Access



\## 1. Architecture



This project exposes governed, read-only employee leave-summary capabilities through an MCP server.



The application has five main layers:



1\. \*\*MCP interface:\*\* Exposes `get\_leave\_summary` for Snowflake and `get\_leave\_summary\_databricks` for Databricks. Neither tool accepts an employee ID or arbitrary SQL from the caller.

2\. \*\*Identity and authorization:\*\* Loads a server-configured demo identity and checks its role before accessing the cache or database.

3\. \*\*Cache:\*\* Uses user ID, query type, and query parameters in its cache key to prevent cross-user data leakage.

4\. \*\*Connectors:\*\* Contains separate Snowflake and Databricks connector modules. Both use parameterized SQL, validate inputs, and enforce row limits and query timeouts. Snowflake uses RSA key-pair authentication; Databricks uses OAuth machine-to-machine authentication with restricted-query scope.

5\. \*\*Audit logging:\*\* Records an HMAC-pseudonymized user reference, query type, outcome, row count, and execution duration. It does not log credentials, query parameters, or returned leave records.



\## 2. Access rules



\- Employees can access their own leave summary.

\- Managers can access team leave summaries and their own summary.

\- HR administrators can access company, team, and personal leave summaries.

\- Unknown roles and unauthorized query types are denied.

\- Authorization happens before cache access or database connection.

\- The MCP caller cannot choose another employee's identity or submit arbitrary SQL.



The current MCP tools expose own-leave summaries only. Team and company permissions are defined in the authorization layer but do not yet have separate MCP tools.



\## 3. Data protection



\- SQL values are passed through bound parameters.

\- Employee ID input is validated.

\- Query results are restricted by a configurable row limit.

\- Query execution time is bounded.

\- Cache entries are isolated by user ID.

\- Cache TTL is bounded.

\- Audit logs use HMAC pseudonymization and minimal metadata.

\- Credentials and private keys are excluded from Git using `.gitignore`.

\- Database service identities have read-only access to the synthetic leave-summary tables.



\## 4. Authentication design



Snowflake uses key-pair authentication with a dedicated service user and a read-only role.



Databricks uses OAuth machine-to-machine authentication with a dedicated service principal and restricted-query scope.



The current local demonstration uses a server-configured demo identity. This is not production authentication and does not prove the identity of an external MCP caller.



A production deployment must obtain identity and roles from verified authentication middleware or an approved identity provider. It must also propagate the authenticated identity into the authorization and query layers.



\## 5. Testing and verification



The automated test suite contains 20 passing tests covering:



\- Role-based authorization.

\- Cache isolation between users.

\- SQL injection attempts.

\- Parameter binding.

\- Row limits and timeout validation.

\- Snowflake and Databricks connector behavior.

\- MCP tool registration and response behavior.

\- Rejection of unauthorized users before database connection.



Live sandbox verification was also completed:



\- Snowflake key-pair authentication and parameterized leave-summary query succeeded.

\- Databricks OAuth M2M authentication and parameterized leave-summary query succeeded.

\- Both MCP tools returned the expected synthetic leave-summary records.



Automated connector tests use mocked connections; live connection verification was performed separately against the sandbox accounts.



\## 6. Production improvements



\- Integrate verified caller identity and trusted role claims.

\- Add authenticated multi-user identity propagation.

\- Implement separate team and company leave-summary tools with appropriate authorization.

\- Use a production-grade shared cache with user-scoped keys.

\- Add monitoring and structured audit-log retention.

\- Validate actual warehouse permissions, credential rotation, and timeout behavior through ongoing integration tests.
