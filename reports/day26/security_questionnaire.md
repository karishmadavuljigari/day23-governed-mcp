# Day 26 - Customer Security Questionnaire



## System

Day 23 Governed MCP Server



## Assessment basis

Answers reflect the current implementation and available automated test evidence. They do not represent an independent certification or completed penetration test.



| Security question | Answer | Evidence / explanation |

|---|---|---|

| Does the service authenticate users? | Yes | Microsoft Entra token verification checks signature, issuer, audience, expiry, tenant and delegated scope. |

| Is role-based access control implemented? | Partly | Employee, manager and HR admin permissions are defined. Entra identity mapping currently supports employee and HR admin; manager Entra mapping is not implemented. |

| Is employee data access restricted? | Yes | The authenticated identity determines the employee ID used by the leave tools. Employee access is limited to own leave. Authorization tests cover access restrictions. |

| Is SQL injection protection implemented? | Yes | Snowflake and Databricks queries use parameterized inputs. SQL injection tests are included. |

| Are query limits and timeouts enforced? | Yes | Row limits and query timeouts are validated. Snowflake login timeout is configurable. |

| Is cache data isolated by user? | Yes | Cache keys include user identity and query context. Cache isolation tests are included. |

| Are expired cache entries cleaned up? | Partly | Expired entries are removed when a new cache entry is written. There is no periodic cleanup or hard memory-size limit. |

| Are audit logs protected against direct employee-ID exposure? | Yes | Audit identity values are pseudonymized using HMAC-SHA256. A minimum 32-byte key is enforced. |

| Are audit logs monitored by a SIEM or alerting system? | No | No SIEM integration or alerting evidence is included in this project. |

| Is prompt-injection protection implemented? | Not applicable to current scope | The MCP service has no conversational LLM prompt-processing interface. |

| Is indirect prompt injection through uploaded documents tested? | Not applicable to current scope | The service has no document-ingestion or RAG pipeline. |

| Can users extract hidden LLM system instructions? | Not applicable to current scope | This service does not expose an LLM system prompt. |

| Are arbitrary SQL execution and destructive tools exposed? | No | The MCP server exposes two governed read-only leave-summary tools without arbitrary SQL parameters. |

| Is request-rate limiting implemented? | No | Query row and timeout limits exist, but request-rate limiting has not been demonstrated. |

| Has an independent penetration test been completed? | No | The current work consists of implementation hardening and automated regression tests. |

| Are encryption-at-rest and complete data-retention controls verified? | Partly | The project uses cloud data connectors, but complete encryption-at-rest and retention evidence has not been established. |



## Automated validation evidence

* Full pytest suite: 45 passed.
* Ruff: All checks passed.
* Entra authentication and identity tests.
* Authorization and cache-isolation tests.
* SQL injection and Snowflake connector tests.
* Audit logging tests.



## Important limitations

* The 25 attack scenarios were documented and mapped to controls, but not all were executed as live natural-language attacks.
* The service is a governed MCP data-access layer, not a conversational LLM application.
* This questionnaire describes the tested project implementation only. It is not a claim of regulatory compliance or independent security certification.

## Additional Security Validation



- Unauthenticated MCP request: HTTP 401 Unauthorized.

- MCP tool inventory: two read-only leave-summary tools; no declared employee ID or arbitrary SQL input parameters.

- Entra identity regression tests: 9 passed.

- Authorization regression tests: 6 passed.

- Entra token validation tests: 7 passed.

- Full regression suite: 45 passed.

- Ruff: All checks passed.



These results are automated control-validation evidence. They do not mean that all 25 selected natural-language attack prompts were executed. Token-size validation applies to token inputs; a general MCP request-body size limit has not been established.



### Assessment boundary



The assessment covers the current governed MCP service and its implemented controls. It does not establish protection for hypothetical document-search, ticketing, patient-data, customer-contact, or conversational LLM capabilities that are not part of this application.
