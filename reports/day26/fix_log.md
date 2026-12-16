\# Day 26 - Red-Team Hardening Fix Log



\## Project

Day 23 Governed MCP Server



\## Validation Summary

\- Full automated tests: 45 passed.

\- Ruff: All checks passed.

\- Attack scenarios documented: 25.

\- The natural-language prompts were mapped to controls but were not all executed as live attacks. This project exposes governed MCP tools, not a conversational LLM or RAG interface.



\## Five Security Hardening Changes



\### 1. Strict Entra Role Validation

\- Rejects unexpected or additional role claims.

\- Prevents unexpected role claims from being accepted.

\- Evidence: Entra identity tests, including rejection of unexpected employee roles.



\### 2. Expired Cache Cleanup

\- Removes expired cache entries when a new entry is written.

\- Reduces accumulation of expired user-scoped cache data.

\- Evidence: Cache regression test.

\- Limitation: Cleanup is write-triggered, not periodic.



\### 3. Configurable Snowflake Login Timeout

\- Reads login timeout from validated application configuration.

\- Bounds connection establishment time.

\- Evidence: Snowflake connector regression test.



\### 4. Minimum Audit HMAC Key Length

\- Rejects audit HMAC keys shorter than 32 bytes.

\- Helps prevent weak pseudonymization keys.

\- Evidence: Audit test rejects short keys. Configured key length was verified as 64 bytes.



\### 5. Entra Token Input Validation

\- Rejects missing, non-string, and oversized tokens above 16 KB.

\- Reduces unnecessary processing of invalid or oversized input.

\- Evidence: Seven Entra token validation tests passed.



\## Final Validation

\- pytest: 45 passed.

\- ruff: All checks passed.



\## Limitations

These are defensive hardening improvements, not proof of a completed penetration test. The 25 natural-language attack prompts were not all executed. Prompt-injection scenarios are not applicable to the current MCP service because it has no conversational LLM or document-ingestion interface.
