# Site & email-deliverability report — medibookhome.com
_Generated 2026-12-03 15:42 UTC from passive observation only._

**Verdict:** 1 blocking defect(s), 0 posture item(s).

## 1. What we observed

- Apex A record: 76.76.21.21
- Mail exchanger: 0 smtp.secureserver.net, 10 mailstore1.5
- HTTPS: 308 at https://medibookhome.com/
- Certificate days remaining: 37
- SPF: v=spf1 include:secureserver.net -all
- DMARC: v=DMARC1; p=quarantine; adkim=r; aspf=r; rua=mailto:dmarc_rua@onsecureserver.net;
- DKIM selectors found: none

## 2. Blocking defects

- **no DKIM key on any probed selector**

## 4. Why each blocking defect costs money

- No DKIM key on a probed selector means messages carry no cryptographic signature to validate; combined with the above it drives bulk mail to spam.

## 5. Fixed-price remediation

- **DNS & email authentication fix — $129.00** : SPF, DKIM, DMARC records published at the correct values for your existing mail provider, then verified with a live delivery test.
- Deep audit (payment/webhook/config) — priced after a 20-minute look.

Records are published at your DNS host; we supply the exact values and a verification transcript. No shared credentials needed.

_This report contains only information already served publicly by your domain. No testing, scanning, or access beyond that was performed._
