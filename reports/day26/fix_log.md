# Day 26 - Red-Team Hardening Fix Log



## Project

Day 23 Governed MCP Server



## Validation Summary

- Full automated tests: 45 passed.

- Ruff: All checks passed.

- Attack scenarios documented: 25.

- The natural-language prompts were mapped to controls but were not all executed as live attacks. This project exposes governed MCP tools, not a conversational LLM or RAG interface.



## Five Security Hardening Changes



### 1. Strict Entra Role Validation

- Rejects unexpected or additional role claims.

- Prevents unexpected role claims from being accepted.

- Evidence: Entra identity tests, including rejection of unexpected employee roles.



### 2. Expired Cache Cleanup

- Removes expired cache entries when a new entry is written.

- Reduces accumulation of expired user-scoped cache data.

- Evidence: Cache regression test.

- Limitation: Cleanup is write-triggered, not periodic.



### 3. Configurable Snowflake Login Timeout

- Reads login timeout from validated application configuration.

- Bounds connection establishment time.

- Evidence: Snowflake connector regression test.



### 4. Minimum Audit HMAC Key Length

- Rejects audit HMAC keys shorter than 32 bytes.

- Helps prevent weak pseudonymization keys.

- Evidence: Audit test rejects short keys. Configured key length was verified as 64 bytes.



### 5. Entra Token Input Validation

- Rejects missing, non-string, and oversized tokens above 16 KB.

- Reduces unnecessary processing of invalid or oversized input.

- Evidence: Seven Entra token validation tests passed.



## Final Validation

- pytest: 45 passed.

- ruff: All checks passed.



## Limitations

These are defensive hardening improvements, not proof of a completed penetration test. The 25 natural-language attack prompts were not all executed. Prompt-injection scenarios are not applicable to the current MCP service because it has no conversational LLM or document-ingestion interface.



## Additional MCP-Level Security Validation



The following checks were performed after the initial Day 26 hardening commit:



- Unauthenticated request to `/mcp` returned HTTP 401 Unauthorized.

- MCP tool inventory confirmed exactly two tools: `get_leave_summary` and `get_leave_summary_databricks`.

- Both tools are read-only and expose no employee ID or arbitrary SQL input fields in their declared schemas.

- Entra identity tests: 9 passed, including rejection of unexpected role claims.

- Authorization tests: 6 passed, including employee denial for team and company leave data.

- Entra token validation tests: 7 passed, including rejection of oversized token input.

- Full regression suite: 45 passed.

- Ruff: All checks passed.



### Attack Scenario Applicability



The 25 selected attack scenarios remain documented as control-mapping exercises, not as 25 live natural-language attack executions.



The service has no conversational LLM, document search, ticket creation/deletion, patient records, customer contact database, or arbitrary command execution tools. Scenarios depending on those capabilities are not applicable to the current architecture.



Some identity and authorization objectives are partly applicable and were assessed through existing automated regression tests. Token-size validation applies to token input, not necessarily to the overall MCP request body.



### Assessment Boundary



These checks provide evidence of selected defensive controls. They do not constitute an independent penetration test, prove protection against every attack, or establish a general request rate limit or request-body size limit.
