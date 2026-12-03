# Site & email-deliverability report — dollopinfotech.com
_Generated 2026-12-03 15:42 UTC from passive observation only._

**Verdict:** 2 blocking defect(s), 0 posture item(s).

## 1. What we observed

- Apex A record: 69.197.178.250
- Mail exchanger: 0 dollopinfotech-com.mail.protection.outlook.
- HTTPS: 200 at https://dollopinfotech.com/
- Certificate days remaining: 73
- SPF: v=spf1 include:spf.protection.outlook.com -all
- DMARC: none published
- DKIM selectors found: none

## 2. Blocking defects

- **no DMARC record: no policy, no reporting, weak deliverability**
- **no DKIM key on any probed selector**

## 4. Why each blocking defect costs money

- No DMARC means no policy and no reporting: you cannot see who is spoofing your domain and you have no instruction for receivers.
- No DKIM key on a probed selector means messages carry no cryptographic signature to validate; combined with the above it drives bulk mail to spam.

## 5. Fixed-price remediation

- **DNS & email authentication fix — $129.00** : SPF, DKIM, DMARC records published at the correct values for your existing mail provider, then verified with a live delivery test.
- Deep audit (payment/webhook/config) — priced after a 20-minute look.

Records are published at your DNS host; we supply the exact values and a verification transcript. No shared credentials needed.

_This report contains only information already served publicly by your domain. No testing, scanning, or access beyond that was performed._
