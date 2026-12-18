# Responsible AI and Data Governance Assessment



**Project:** Governed HR Leave Summary MCP Server

**Assessment date:** 18 December 2026

**Scope:** Employee-specific, read-only leave-summary retrieval using Entra authentication, Snowflake and Databricks.



## 1. EU AI Act — Preliminary risk assessment



**Preliminary assessment: Ordinary-purpose information retrieval; confirm classification against the final intended use.**



The current system retrieves an authenticated employee's own leave summary. It does not recruit, rank, evaluate, promote, terminate, monitor employee performance or make employment decisions.



The EU AI Act identifies certain recruitment, worker-management and employment decision systems as high-risk under Annex III. If this project is extended to evaluate employees, monitor performance or influence employment decisions, its classification must be reassessed.



The high-risk Annex III obligations are currently scheduled to apply from 2 December 2027 under the updated implementation timeline. Other applicable obligations, including AI literacy, should also be considered.



## 2. GDPR — Personal data protection



Employee identifiers and leave records are personal data. Sick-leave information may also reveal health-related information and require additional protection.



Recommended controls:

- Restrict access to the authenticated employee's own records.

- Apply purpose limitation and data minimisation.

- Keep audit records free of raw employee identifiers and access tokens.

- Define retention and deletion periods.

- Protect personal data during storage and transmission.

- Establish a process for correcting inaccurate leave information.



The project already implements identity-based access, user-scoped caching, pseudonymised audit references and fixed read-only tools.



## 3. India DPDP Act and Rules



The Digital Personal Data Protection Act, 2023 and DPDP Rules, 2025 provide India's framework for digital personal data protection.



The organisation should identify its Data Fiduciary responsibilities, provide appropriate notices, establish a valid processing basis, implement reasonable security safeguards, and support applicable individual rights.



The Rules have phased commencement dates. Confirm which provisions are in force at the time of deployment rather than assuming every requirement applies on the same date.



## 4. Copyright and software licensing



The project uses third-party Python packages and potentially AI-assisted development.



Recommended actions:

- Review direct and transitive dependency licences.

- Preserve required copyright and licence notices.

- Review AI provider terms for generated code and content.

- Avoid copying proprietary source code or confidential HR documents into unapproved AI services.

- Maintain a dependency and licence inventory.



India's Copyright Act recognises computer-generated works, but this should not be treated as automatic confirmation that every AI-generated output is free of third-party rights.



## 5. Bias and fairness



The current system retrieves existing leave records; it does not score employees or recommend HR decisions. Its main fairness risks are inaccurate source records, inconsistent access and incorrect leave calculations.



Recommended controls:

- Test results across employee roles and leave categories.

- Verify that employees cannot retrieve another employee's records.

- Check that leave balances match authoritative database records.

- Provide a correction and escalation route.

- Do not use retrieved leave data as an employee-performance score.



## 6. Overall recommendation



The current architecture has useful security foundations: Entra authentication, least-privilege read-only tools, request quotas, a circuit breaker, a global kill switch, output validation and tamper-evident audit logging.



Before production, add centralised quota and kill-switch management, stronger immutable audit storage, concurrency-safe circuit-breaker recovery, formal retention policies, dependency licence scanning and documented privacy responsibilities.



**Assessment limitation:** This is a preliminary technical governance assessment for an educational project, not legal advice or a formal regulatory classification.
