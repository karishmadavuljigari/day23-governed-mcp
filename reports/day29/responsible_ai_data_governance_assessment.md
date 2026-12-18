\# Responsible AI and Data Governance Assessment



\*\*Project:\*\* Governed HR Leave Summary MCP Server  

\*\*Assessment date:\*\* 18 December 2026  

\*\*Scope:\*\* Employee-specific, read-only leave-summary retrieval using Entra authentication, Snowflake and Databricks.



\## 1. EU AI Act (S20) — Preliminary risk assessment



\*\*Preliminary classification:\*\* Based on its current purpose, this system does not appear to fall within the high-risk employment use cases listed in Annex III. Its status and classification should be confirmed against the final intended use.



The system retrieves an authenticated employee's own leave summary. It does not recruit, rank, evaluate, promote, terminate, monitor performance or make employment decisions.



The EU AI Act identifies certain recruitment, worker-management and employment decision systems as high-risk. If this project is extended to evaluate employees, monitor performance or influence employment decisions, its classification must be reassessed. Applicable requirements, including AI literacy, should also be considered.



\## 2. GDPR (S21) — Personal data protection



Employee identifiers and leave records are personal data. Sick-leave information may reveal health-related information and require additional protection.



Relevant principles and recommended controls:



\- \*\*Lawfulness, fairness and transparency:\*\* Explain how and why employee data is processed.

\- \*\*Lawful basis:\*\* Identify and document an appropriate lawful basis for processing.

\- \*\*Purpose limitation:\*\* Use information only for the stated HR leave-management purpose.

\- \*\*Data minimisation:\*\* Retrieve only the information needed.

\- \*\*Accuracy:\*\* Provide a process to correct inaccurate leave records.

\- \*\*Storage limitation:\*\* Define retention and deletion periods.

\- \*\*Integrity and confidentiality:\*\* Protect data during storage and transmission.



The project implements identity-based access, user-scoped caching, pseudonymised audit references and fixed read-only tools. Raw employee identifiers and access tokens should not be written to audit logs.



\## 3. India DPDP Act and Rules (S22)



The Digital Personal Data Protection Act, 2023 and DPDP Rules, 2025 provide India's framework for digital personal data protection.



The organisation should identify its Data Fiduciary responsibilities, provide appropriate notices, establish a valid processing basis, implement reasonable security safeguards and support applicable individual rights. The Rules have phased commencement dates, so the provisions in force at deployment must be checked.



\## 4. Copyright and software licensing



The project uses third-party Python packages and may include AI-assisted development.



Recommended checks:



\- Review direct and transitive dependency licences.

\- Preserve required copyright and licence notices.

\- Review AI provider terms for generated code and content.

\- Do not share proprietary source code or confidential HR documents with unapproved AI services.

\- Maintain a dependency and licence inventory.



AI-generated content should not automatically be assumed to be free of third-party copyright or licensing restrictions.



\## 5. Bias and fairness



The current system retrieves existing leave records; it does not score employees or recommend HR decisions. Its main fairness risks are inaccurate source records, inconsistent access and incorrect leave calculations.



Recommended checks:



\- Test access across employee roles and leave categories.

\- Verify that employees cannot retrieve another employee's records.

\- Compare leave balances with authoritative database records.

\- Provide a correction and escalation route.

\- Never use retrieved leave data as an employee-performance score.



\## 6. Input validation



A reusable text-input validator rejects non-text, empty, oversized and invalid-control-character input. The current MCP tools intentionally accept no caller-supplied text, employee ID or SQL. They use the authenticated Entra identity and fixed queries instead. The validator is tested and available for future tools that accept text input.



\## 7. Hidden-instruction protection



The current MCP server does not use an LLM or process natural-language prompts. Therefore, prompt-injection and hidden-instruction attacks are not applicable to its current tools. If an LLM agent is added, retrieved documents and user-provided content must be treated as untrusted data, not instructions. System instructions and tool permissions must remain protected.



\## 8. Overall recommendation



The architecture has useful security foundations: Entra authentication, least-privilege read-only tools, request quotas, circuit breakers, a global kill switch, output validation and tamper-evident audit logging.



Before production, add centralised quota and kill-switch management, immutable audit storage, concurrency-safe circuit-breaker recovery, formal retention policies, dependency licence scanning and documented privacy responsibilities.



\*\*Assessment limitation:\*\* This is a preliminary technical governance assessment for an educational project. It is not legal advice or a formal regulatory classification.

