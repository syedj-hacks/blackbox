# BlackBox Corp — Penetration Test Report

**Engagement:** Internal lab assessment · **Tester:** <you> · **Date:** <date>
**Scope:** 172.30.0.0/24 (web, db, legacy, internal) · **Authorization:** self-owned lab

## 1. Executive summary
2–3 sentences a manager reads: overall risk, whether domain/root objective was met, headline issues.

## 2. Methodology
State the chain followed: OSINT → recon → enum → initial access → cred discovery → lateral →
privesc → data access. Note tools used per phase.

## 3. Findings
Repeat per finding:

### F-01 — <title>  (Severity: Critical/High/Med/Low · CVSS: x.x)
- **Location:** URL / host / parameter
- **Description:** what the flaw is
- **Evidence:** request/response, payload, screenshot ref
- **Impact:** what an attacker gains
- **Remediation:** the fix

## 4. Attack narrative
Tell the story start to finish — how one flaw chained into the next to reach the crown jewels.

## 5. Appendix A — Scanner comparison (Aegis vs OWASP ZAP)
| Finding | Aegis | ZAP | Manual (Burp) | Notes |
|---------|:-----:|:---:|:-------------:|-------|
| Missing security headers | | | | |
| Directory enumeration | | | | |
| Outdated Apache 2.4.49 (CVE) | | | | |
| SQL injection | | | | |
| Reflected/stored XSS | | | | |
| ... | | | | |

Summarize: true positives, false positives, misses per scanner, and where Aegis added value.

## 6. Appendix B — Remediation summary
Prioritized fix list.
