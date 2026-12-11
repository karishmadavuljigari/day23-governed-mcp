\# Day25 — SSO and Governed MCP Architecture



\## 1. Overview



This solution uses Microsoft Entra ID for authentication, n8n for workflow orchestration, a governed Model Context Protocol (MCP) server for authorization, and Snowflake and Databricks as enterprise data sources.



\## 2. Architecture



```mermaid

flowchart TD

&#x20;   A\["Microsoft Entra ID<br/>Employee and HR Admin identities<br/>OAuth 2.0 / App Roles"]

&#x20;   B\["n8n Workflow<br/>OAuth2 credential<br/>HTTP Request"]

&#x20;   C\["Day23 Governed MCP Server<br/>Streamable HTTP :8002"]

&#x20;   D\["Entra Token Verification<br/>Issuer / Audience / Signature"]

&#x20;   E\["Identity Mapping<br/>Entra OID to Employee ID"]

&#x20;   F\["Authorization<br/>Role and ownership checks"]

&#x20;   G\["Audit Logging and<br/>User-scoped Cache"]

&#x20;   H\[("Snowflake")]

&#x20;   I\[("Databricks")]

&#x20;   J\["Employee / HR Admin<br/>Leave Summary Response"]



&#x20;   A -->|"Access token"| B

&#x20;   B -->|"Authenticated MCP requests"| C

&#x20;   C --> D

&#x20;   D --> E

&#x20;   E --> F

&#x20;   F --> G

&#x20;   G -->|"get\_leave\_summary"| H

&#x20;   G -->|"get\_leave\_summary\_databricks"| I

&#x20;   H --> J

&#x20;   I --> J

&#x20;   J --> B

```



\## 3. Main Components



\- \*\*Microsoft Entra ID:\*\* Authenticates users and issues access tokens containing application roles.

\- \*\*n8n:\*\* Uses OAuth2 credentials to call the MCP endpoint.

\- \*\*MCP server:\*\* Verifies access tokens, maps Entra identities to internal employee IDs, enforces authorization, and exposes governed tools.

\- \*\*Snowflake:\*\* Provides leave summary data.

\- \*\*Databricks:\*\* Provides leave summary data through a separate connector.

\- \*\*Audit and cache:\*\* Support traceability and user-scoped data isolation.



\## 4. Identity and Authorization



The tested identities are:



\- Employee: `HR.Employee` → `EMP001`

\- HR Admin: `HR.Admin` → `EMP002`



The server rejects unknown identities and mismatched application roles.



\## 5. Integration Validation



The following combinations were successfully tested:



| Identity | Data source | Result |

|---|---|---|

| Employee | Snowflake | Passed |

| Employee | Databricks | Passed |

| HR Admin | Snowflake | Passed |

| HR Admin | Databricks | Passed |



Automated validation: \*\*25 tests passed\*\*.  

Code quality: \*\*Ruff checks passed\*\*.



\## 6. Security Notes



\- OAuth access tokens are verified by the MCP server.

\- Employee identity is derived from verified Entra claims, not caller-supplied employee IDs.

\- Authorization checks run before data access.

\- Cache entries are scoped to the authenticated user.

\- Do not store access tokens, client secrets, or session identifiers in this document.



