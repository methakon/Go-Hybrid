# Laravel Security Shield (Dec 2, 2026 Edition)

A high-urgency security auditing and patching service for Laravel applications, specifically addressing the December 2, 2026 advisories.

## Core Features
1. **Vulnerability Scanner**: Checks `composer.lock` for vulnerable framework and package versions.
2. **IP Spoofing Check**: Verifies trusted proxy configurations (`TrustProxies` middleware).
3. **DoS Rule Auditor**: Scans validation logic for insecure usage of the `distinct` rule.
4. **Environment Hardening**: Verifies `.env` permissions and `APP_DEBUG` status.

## Targeted Vulnerabilities
- **IP Spoofing** (Fixed in 13.45.0)
- **Denial of Service (DoS)** via `distinct` rule (Fixed in 12.75.0 / 13.45.0)
- **Input validation bypass** (Fixed in 12.75.0 / 13.45.0)
- **Task Output Injection** (CVE-2026-128083)

## Delivery Model
- **Basic Audit ($99)**: One-time scan and vulnerability report.
- **Urgent Patching ($299)**: Audit + full patching and verification (same-day).
- **Watchdog Subscription ($49/mo)**: Monthly audits and priority emergency response.
