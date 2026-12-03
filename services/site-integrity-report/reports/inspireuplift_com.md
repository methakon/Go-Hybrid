# Site & email-deliverability report — inspireuplift.com
_Generated 2026-12-03 15:42 UTC from passive observation only._

**Verdict:** 1 blocking defect(s), 0 posture item(s).

## 1. What we observed

- Apex A record: 172.66.40.166, 172.66.43.90
- Mail exchanger: 1 aspmx.l.google., 10 alt3.1, 10 alt4.1, 5 alt1.1, 5 alt2.1
- HTTPS: 403 at https://inspireuplift.com/
- Certificate days remaining: 65
- SPF: none published
- DMARC: v=DMARC1; p=quarantine; aspf=r; adkim=r; rua=mailto:48af2844@mxtoolbox.dmarc-report.com,mailto:my_dmarc_report@inspireuplift.com; ruf=mailto:48af2844@forensics.dmarc-report.com
- DKIM selectors found: selector1, s2

## 2. Blocking defects

- **no SPF record: mail can be spoofed in the sender's name**

## 4. Why each blocking defect costs money

- Without a single valid SPF record, receivers cannot tell your mail from a spoof of it. Expect spam placement and, for invoice-shaped mail, outright rejection.

## 5. Fixed-price remediation

- **DNS & email authentication fix — $129.00** : SPF, DKIM, DMARC records published at the correct values for your existing mail provider, then verified with a live delivery test.
- Deep audit (payment/webhook/config) — priced after a 20-minute look.

Records are published at your DNS host; we supply the exact values and a verification transcript. No shared credentials needed.

_This report contains only information already served publicly by your domain. No testing, scanning, or access beyond that was performed._
