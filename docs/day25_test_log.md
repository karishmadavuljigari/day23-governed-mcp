\# Day25 — End-to-End Integration Test Log



\## 1. Test Objective



Validate the complete integration:



Microsoft Entra ID → n8n → Day23 Governed MCP Server → Snowflake / Databricks.



The objective is to confirm that two different Entra identities can authenticate and retrieve data through the authorized MCP tools.



\## 2. Environment



\- Identity provider: Microsoft Entra ID

\- Orchestrator: n8n 2.50.9

\- MCP server endpoint: `http://127.0.0.1:8002/mcp`

\- MCP protocol version: `2025-11-25`

\- Data sources: Snowflake and Databricks

\- Transport: Streamable HTTP

\- Authentication: OAuth 2.0 access token



\## 3. Identity Mapping



| Test identity | Entra application role | Internal identity |

|---|---|---|

| Employee | HR.Employee | EMP001 |

| HR Admin | HR.Admin | EMP002 |



\## 4. End-to-End Test Results



| Test | Identity | Operation | Expected result | Actual result |

|---|---|---|---|---|

| E2E-01 | Employee | MCP initialize | Session created | Passed |

| E2E-02 | Employee | Initialized notification | HTTP 202 | Passed |

| E2E-03 | Employee | tools/list | Two tools returned | Passed |

| E2E-04 | Employee | Snowflake leave summary | Authorized employee data | Passed |

| E2E-05 | Employee | Databricks leave summary | Authorized employee data | Passed |

| E2E-06 | HR Admin | MCP initialize | Session created | Passed |

| E2E-07 | HR Admin | Initialized notification | HTTP 202 | Passed |

| E2E-08 | HR Admin | tools/list | Two tools returned | Passed |

| E2E-09 | HR Admin | Snowflake leave summary | Authorized admin-mapped data | Passed |

| E2E-10 | HR Admin | Databricks leave summary | Authorized admin-mapped data | Passed |



\## 5. Data Validation Evidence



Employee results:



\- Snowflake: EARNED leave — 4 days used, 16 remaining; SICK leave — 2 days used, 8 remaining.

\- Databricks: EARNED leave — 4 days used, 16 remaining; SICK leave — 2 days used, 8 remaining.



HR Admin results:



\- Snowflake: EARNED leave — 3 days used, 17 remaining.

\- Databricks: EARNED leave — 3 days used, 17 remaining.



The results demonstrate that the two identities were mapped to different internal employee records.



\## 6. Authorization and Security Checks



\- Unauthenticated MCP request: HTTP 401 observed.

\- Employee identity mapped to EMP001.

\- HR Admin identity mapped to EMP002.

\- Unknown identities rejected by automated tests.

\- Employee identity with an incorrect HR Admin role rejected by automated tests.

\- HR Admin identity with an incorrect Employee role rejected by automated tests.

\- User-scoped cache and authorization checks covered by the automated test suite.



\## 7. Automated Quality Checks



\- Pytest: 25 passed.

\- Ruff: All checks passed.



\## 8. Issues Encountered and Resolutions



\- Expired OAuth access token: refreshed the OAuth connection.

\- Previous MCP session reused after identity switching: initialized a fresh session.

\- Missing session ID: corrected the `Mcp-Session-Id` request header.

\- Session initialization and notification sequence: verified the correct Streamable HTTP request sequence.



\## 9. Overall Result



The four primary integration combinations passed:



1\. Employee with Snowflake.

2\. Employee with Databricks.

3\. HR Admin with Snowflake.

4\. HR Admin with Databricks.



The end-to-end integration validation was successful.



Note: Results represent the tested local practice environment. They are not production certification or a load-test result.



