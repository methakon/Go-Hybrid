# Site & email-deliverability report — aswebmarketings.com
_Generated 2026-12-03 15:42 UTC from passive observation only._

**Verdict:** 0 blocking defect(s), 1 posture item(s).

## 1. What we observed

- Apex A record: 178.16.136.234
- Mail exchanger: 1 smtp.google.
- HTTPS: 200 at https://aswebmarketings.com/
- Certificate days remaining: 43
- SPF: v=spf1 include:_spf.google.com ~all
- DMARC: v=DMARC1; p=quarantine; adkim=r; aspf=r; rua=mailto:dmarc_rua@onsecureserver.net;
- DKIM selectors found: google

## 3. Posture (worth tightening, not broken)

- SPF ends in ~all (softfail), not -all (enforced)

## 4. Why each blocking defect costs money


## 5. Fixed-price remediation

- **DNS & email authentication fix — $129.00** : SPF, DKIM, DMARC records published at the correct values for your existing mail provider, then verified with a live delivery test.
- Deep audit (payment/webhook/config) — priced after a 20-minute look.

Records are published at your DNS host; we supply the exact values and a verification transcript. No shared credentials needed.

_This report contains only information already served publicly by your domain. No testing, scanning, or access beyond that was performed._
