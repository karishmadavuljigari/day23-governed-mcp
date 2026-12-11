\# Day25 — SSO and Governed MCP Integration Runbook



\## 1. Purpose



This runbook documents how to operate and validate the Day25 integration using Microsoft Entra ID, n8n, the governed MCP server, Snowflake, and Databricks.



\## 2. Prerequisites



Ensure the following services and tools are available:



\- Microsoft Entra ID tenant and registered application.

\- n8n running at `http://localhost:5678`.

\- Day23 MCP server running at `http://127.0.0.1:8002/mcp`.

\- Valid OAuth2 credentials for Employee and HR Admin identities.

\- Snowflake and Databricks connector configuration.

\- Python virtual environment and project dependencies installed.



Never include client secrets, access tokens, or MCP session IDs in shared documentation.



\## 3. Start and Verify the MCP Server



Open the Day23 project directory:



`day23\_governed\_mcp`



Activate the virtual environment if it is not already active:



```cmd

.venv\\Scripts\\activate

```



Start the MCP server only if it is not already running:



```cmd

python -m app.main

```



Keep the server terminal open.



The MCP endpoint is:



`http://127.0.0.1:8002/mcp`



\## 4. n8n Workflow



Open:



`http://localhost:5678`



Open the workflow:



`Day25 - SSO and MCP Integration`



The HTTP Request node uses:



\- Method: POST

\- URL: `http://127.0.0.1:8002/mcp`

\- Authentication: OAuth2 API credential

\- Content-Type: `application/json`

\- Accept: `application/json, text/event-stream`

\- MCP protocol version: `2025-11-25`



The MCP server uses stateful Streamable HTTP sessions. Initialize a new session for each identity and use the returned session ID in subsequent requests. Do not reuse an expired or previous identity's session.



\## 5. Employee Validation



1\. Select the Employee OAuth2 credential.

2\. Obtain a fresh access token through the OAuth2 connection.

3\. Initialize a new MCP session.

4\. Send the `notifications/initialized` notification.

5\. Call `tools/list` and confirm the two leave-summary tools are available.

6\. Call `get\_leave\_summary`.

7\. Call `get\_leave\_summary\_databricks`.

8\. Confirm both responses contain the Employee's authorized leave summary.



Expected identity mapping:



\- Entra role: `HR.Employee`

\- Internal employee ID: `EMP001`



\## 6. HR Admin Validation



1\. Select the HR Admin OAuth2 credential.

2\. Obtain a fresh access token.

3\. Remove the previous MCP session ID and initialize a new session.

4\. Send the `notifications/initialized` notification.

5\. Call `tools/list`.

6\. Call `get\_leave\_summary`.

7\. Call `get\_leave\_summary\_databricks`.

8\. Confirm both responses contain the HR Admin identity's mapped leave summary.



Expected identity mapping:



\- Entra role: `HR.Admin`

\- Internal employee ID: `EMP002`



\## 7. Integration Test Evidence



The following combinations were successfully validated:



| Identity | Source | Result |

|---|---|---|

| Employee | Snowflake | Passed |

| Employee | Databricks | Passed |

| HR Admin | Snowflake | Passed |

| HR Admin | Databricks | Passed |



Automated test suite: 25 passed.



Ruff code-quality check: All checks passed.



\## 8. Security Validation



The implementation includes:



\- Entra token verification.

\- Issuer and audience validation.

\- Entra object ID and application-role validation.

\- Internal employee identity mapping.

\- Authorization and ownership checks.

\- User-scoped caching.

\- Audit logging.

\- Rejection of unknown identities and mismatched roles.



An unauthenticated request to the MCP endpoint should be rejected with HTTP 401.



\## 9. Troubleshooting



\*\*HTTP 401 Unauthorized\*\*

\- Check that the OAuth2 credential is connected.

\- Refresh authentication if the access token has expired.

\- Verify the expected application role is assigned.



\*\*HTTP 404 Session not found\*\*

\- Initialize a new MCP session.

\- Use the session ID returned by the new initialization response.



\*\*HTTP 400 Missing session ID\*\*

\- Check the request header spelling: `Mcp-Session-Id`.

\- Confirm the header contains the current session ID.



\*\*Unexpected employee data\*\*

\- Verify the selected OAuth2 identity.

\- Initialize a fresh session after switching identities.

\- Confirm the server maps the verified Entra object ID to the expected internal employee ID.



\*\*Snowflake or Databricks connection failure\*\*

\- Check the relevant connector configuration and service availability.

\- Review the MCP server logs for the connector error.



\## 10. Operational Security



\- Never commit `.env` files or credentials.

\- Do not share OAuth access tokens or MCP session identifiers.

\- Keep audit logs available for troubleshooting and traceability.

\- Revalidate authorization whenever identity mappings or Entra application roles change.



