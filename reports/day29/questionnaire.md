# Day 29 — Responsible AI and Security Questionnaire



**Project:** Governed HR Leave Summary MCP Server



## 1. System purpose and scope



**Q1. What does the system do?**



It retrieves an authenticated employee's own leave summary from Snowflake or Databricks through fixed, read-only MCP tools.



**Q2. Does the system make employment decisions?**



No. It does not recruit, rank, evaluate, promote, terminate or recommend employment decisions.



**Q3. Does the system use an LLM to interpret employee records or execute instructions?**



No. The current MCP server does not contain an LLM agent or prompt-execution layer.



## 2. Access control and security



**Q4. How is the user authenticated?**



Through Microsoft Entra authentication and token verification.



**Q5. Can an employee request another employee's leave information by changing a tool argument?**



No. The tools accept no employee ID or arbitrary SQL arguments. The authenticated identity determines the employee scope.



**Q6. What happens when too many requests are made?**



The per-user quota allows up to 10 requests within a rolling 60-second window and rejects excess requests.



**Q7. What happens when the database repeatedly fails?**



The circuit breaker opens after 3 failures and temporarily blocks further calls.



**Q8. Can administrators stop tool execution during an emergency?**



Yes. Enabling `GLOBAL_KILL_SWITCH` blocks tool execution.



## 3. Data protection and audit



**Q9. Does the audit log expose raw employee identifiers or access tokens?**



The audit implementation uses HMAC-pseudonymised user references and sanitised fields.



**Q10. How can audit-log tampering be detected?**



Each event contains a hash linked to the previous event. The verification function checks the chain.



**Q11. Is the audit log completely immutable?**



No. The hash chain detects modifications but does not prevent a privileged administrator from rewriting the entire log. Immutable remote storage is a recommended production improvement.



## 4. Fairness and responsible AI



**Q12. What are the main fairness risks?**



Incorrect leave records, inaccurate calculations and inconsistent access to employee information.



**Q13. How can these risks be reduced?**



Test employee-level access, validate database outputs, check leave calculations and provide a correction process.



**Q14. What should happen if the system is extended to evaluate employees?**



Conduct a new risk assessment, review applicable EU AI Act and data-protection obligations, and introduce appropriate human oversight and governance.



## 5. Production readiness



**Q15. Is the current project ready for unrestricted production deployment?**



Not yet. It has tested security controls, but distributed quota management, centralised kill-switch management, immutable audit storage, retention procedures and formal compliance reviews remain recommended improvements.



**Q16. What is the main security principle followed by this project?**



Least agency: give the system only the tools, permissions and data access required to perform its limited leave-summary retrieval function.



**Conclusion:** The questionnaire documents the system's current capabilities, security controls, limitations and responsible-use considerations.
