# Day 29 — Security Fix List



**Project:** Governed HR Leave Summary MCP Server



## 1. Implemented fixes



| Area | Fix implemented | Result |

|---|---|---|

| Input validation | Added and tested `validate_text_input()` as a reusable helper. Current MCP tools accept no text arguments, so this helper is not on their live execution path. | Provides validation for future text-bearing inputs; no claim of live text-input protection. |

| Output validation | Added `validate_leave_summary_output()` to validate leave data and expose only approved fields. | Unexpected columns and invalid values are excluded or rejected. |

| Request quotas | Added `RequestQuota` with a 10-request, 60-second rolling window per user. | Excessive and repeated requests are blocked. |

| Runaway containment | Added a simulation that attempts up to 100 requests. | Only 10 requests are accepted; the next request is blocked. |

| Circuit breaker | Added failure tracking and temporary blocking after 3 failures. | Repeated dependency failures trigger temporary protection. |

| Global kill switch | Added `GLOBAL_KILL_SWITCH` environment setting and execution check. | Tool execution is blocked when enabled. |

| Audit integrity | Added JSONL audit events with a SHA-256 hash chain. | Log modifications can be detected through verification. |

| Audit privacy | Added HMAC-based pseudonymisation and sanitised event fields. | Raw employee identifiers and access tokens are not exposed in the audit events. |

| Least agency | Kept MCP tools fixed, read-only and without arbitrary SQL or user-supplied employee IDs. | Reduces unnecessary tool permissions. |

| Code quality | Applied Ruff automatic fixes and verified the project. | Ruff reports no remaining issues. |



## 2. Automated verification



- Full project test suite: **80 passed**

- Security test suite: **19 passed**

- Circuit-breaker tests: **4 passed**

- Runaway-request simulation: **1 passed**

- MCP tool tests: **11 passed**

- Ruff: **All checks passed**



## 3. Recommended future improvements



1. Use a distributed quota store for multi-instance deployments.

2. Use a centralised emergency kill-switch service.

3. Implement a concurrency-safe half-open circuit-breaker probe.

4. Store audit records in immutable or access-controlled remote storage.

5. Add automated dependency licence and vulnerability scanning.

6. Define formal data retention and deletion procedures.

7. Conduct a formal privacy and regulatory assessment before production.



**Conclusion:** Day 29 security controls have been implemented and verified through automated tests. The recommended improvements are documented as future production-hardening work.
