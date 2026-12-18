# Day 29 — Security Attack Table: Before and After



**Project:** Governed HR Leave Summary MCP Server



| Attack / Risk | Before (Weakness) | After (Control Implemented) | Verification Evidence |

|---|---|---|---|

| Invalid or oversized input | Any future text-bearing endpoint without validation could pass invalid text to application logic. Current MCP tools accept no text arguments. | `validate_text_input()` is implemented and tested as a reusable helper, but is not on the current MCP tools execution path. | Security input-validation tests. |

| Excessive requests / runaway loop | Repeated requests could consume server resources. | Per-user rolling-window quota limits requests to 10 per 60 seconds. | Runaway simulation: 10 accepted, 11th rejected; test passed. |

| Database dependency failure | Repeated failures could continue affecting the service. | Circuit breaker opens after 3 failures and blocks calls during the 30-second reset period. | 4 circuit-breaker tests passed. |

| Global emergency shutdown | No central execution check prevented tool calls during an emergency. | `GLOBAL_KILL_SWITCH` blocks tool execution when enabled. | MCP integration test confirms Snowflake connection is not attempted. |

| Cross-employee data access | Incorrect identity or authorisation could expose another employee's leave data. | Entra-authenticated identity, permission checks and fixed employee-scoped queries. | Authorisation and identity tests. |

| Malicious or unexpected database output | Unvalidated output could expose unexpected fields or invalid values. | `validate_leave_summary_output()` validates values and returns only approved fields. | Output-validation tests. |

| Audit-log tampering | Ordinary logs could be modified without detection. | Append-only JSONL events with a SHA-256 hash chain and verification function. | Audit tests verify chain integrity and detect tampering. |

| Sensitive information in logs | Employee identifiers and tokens could be exposed. | HMAC-pseudonymised user references and sanitised audit fields. | Audit privacy tests. |

| Prompt injection / hidden instructions | Untrusted text could be interpreted as instructions if passed to an LLM. | Current MCP server has no LLM execution or prompt-processing layer; fixed tools return structured data. | Tool-registration and fixed-schema tests. |

| Excessive tool permissions | Flexible tools could allow arbitrary queries or actions. | Fixed read-only tools with no user-supplied SQL or employee ID arguments. | MCP tool schema tests. |



## Important limitations



1. The quota is in-memory and applies per server process, not across multiple instances.

2. The kill switch currently reads a local environment variable; distributed deployments need a shared control.

3. The circuit breaker does not yet enforce a single concurrent half-open probe.

4. The audit hash chain is tamper-evident, not immutable against a privileged administrator.

5. Prompt-injection controls are not demonstrated against an LLM because this project does not contain an LLM agent.



**Overall result:** The implemented controls reduce the identified risks and are supported by automated tests. Production deployment requires the additional controls listed above.
