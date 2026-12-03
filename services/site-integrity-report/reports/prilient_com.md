# Site & email-deliverability report — prilient.com
_Generated 2026-12-03 15:42 UTC from passive observation only._

**Verdict:** 1 blocking defect(s), 0 posture item(s).

## 1. What we observed

- Apex A record: 172.67.146.25, 104.21.39.139
- Mail exchanger: 0 prilient-com.mail.protection.outlook.
- HTTPS: 200 at https://prilient.com/
- Certificate days remaining: 58
- SPF: none published
- DMARC: v=DMARC1; p=quarantine; rua=mailto:95aa62c8aea24ecbb119841fb120d939@dmarc-reports.cloudflare.net,mailto:dmarc@smtp.mailtrap.live; ruf=mailto:dmarc@smtp.mailtrap.live; rf=afrf; pct=100
- DKIM selectors found: default, resend

## 2. Blocking defects

- **no SPF record: mail can be spoofed in the sender's name**

## 4. Why each blocking defect costs money

- Without a single valid SPF record, receivers cannot tell your mail from a spoof of it. Expect spam placement and, for invoice-shaped mail, outright rejection.

## 5. Fixed-price remediation

- **DNS & email authentication fix — $129.00** : SPF, DKIM, DMARC records published at the correct values for your existing mail provider, then verified with a live delivery test.
- Deep audit (payment/webhook/config) — priced after a 20-minute look.

Records are published at your DNS host; we supply the exact values and a verification transcript. No shared credentials needed.

_This report contains only information already served publicly by your domain. No testing, scanning, or access beyond that was performed._
