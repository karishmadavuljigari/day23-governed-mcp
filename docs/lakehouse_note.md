

\# Day 23 — Data Lakehouse Design Note



\## 1. What is a data lakehouse?



A data lakehouse combines the flexible storage and data-processing capabilities of a data lake with the structured management, governance, and query capabilities of a data warehouse.



It can store raw, cleaned, and business-ready data while supporting analytics and controlled access.



\## 2. Where Snowflake and Databricks fit



\- \*\*Snowflake:\*\* Provides a managed cloud data platform for structured data storage, SQL queries, analytics, and governed data access.

\- \*\*Databricks:\*\* Provides a lakehouse platform built around the lakehouse architecture, including data engineering, analytics, and SQL workloads.



Both platforms can serve as data sources for controlled application queries.



\## 3. Where the MCP tool fits



The governed MCP server sits between an AI application and the data platform.



The flow is:



AI client → MCP server → identity and authorization checks → approved query → Snowflake or Databricks → minimal result returned to the client.



The MCP server does not expose unrestricted database access. It provides specific approved operations, such as retrieving a user's own leave summary.



\## 4. Governance responsibilities



The application should enforce:



\- Verified user identity and role-based authorization.

\- Read-only service identities with minimum database privileges.

\- Bound SQL parameters and fixed query templates.

\- Row limits and query timeouts.

\- User-scoped caching.

\- Minimal audit logging without sensitive personal data.



Database permissions should provide a second layer of protection rather than relying only on application checks.



\## 5. Design principle



The AI client should receive only the minimum information required to complete its task.



The MCP server acts as a controlled access boundary, while Snowflake or Databricks remains responsible for the underlying data platform and its own security controls.



This project demonstrates the design with two working sandbox integrations:



\- Snowflake key-pair authentication and a read-only service role.

\- Databricks OAuth M2M authentication with restricted-query scope and read-only table access.



Both platforms were queried successfully using synthetic leave-summary data, and both MCP tools returned the expected minimal results.



The current demo uses a server-configured identity. Production deployment still requires verified caller authentication, trusted role propagation, and operational monitoring.
