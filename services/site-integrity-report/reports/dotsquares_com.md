# Site & email-deliverability report — dotsquares.com
_Generated 2026-12-03 15:42 UTC from passive observation only._

**Verdict:** 1 blocking defect(s), 0 posture item(s).

## 1. What we observed

- Apex A record: 35.176.240.34
- Mail exchanger: 0 mail.
- HTTPS: 200 at https://www.dotsquares.com/
- Certificate days remaining: 106
- SPF: none published
- DMARC: v=DMARC1; p=reject; rua=mailto:logswatchds@gmail.com
- DKIM selectors found: default, k1

## 2. Blocking defects

- **no SPF record: mail can be spoofed in the sender's name**

## 4. Why each blocking defect costs money

- Without a single valid SPF record, receivers cannot tell your mail from a spoof of it. Expect spam placement and, for invoice-shaped mail, outright rejection.

## 5. Fixed-price remediation

- **DNS & email authentication fix — $129.00** : SPF, DKIM, DMARC records published at the correct values for your existing mail provider, then verified with a live delivery test.
- Deep audit (payment/webhook/config) — priced after a 20-minute look.

Records are published at your DNS host; we supply the exact values and a verification transcript. No shared credentials needed.

_This report contains only information already served publicly by your domain. No testing, scanning, or access beyond that was performed._
