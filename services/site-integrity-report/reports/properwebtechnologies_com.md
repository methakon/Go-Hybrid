# Site & email-deliverability report — properwebtechnologies.com
_Generated 2026-12-03 15:42 UTC from passive observation only._

**Verdict:** 0 blocking defect(s), 2 posture item(s).

## 1. What we observed

- Apex A record: 147.79.69.201, 93.127.173.220
- Mail exchanger: 5 ALT2.ASPMX.L.GOOGLE.", 1 >, 10 ALT4.>, 10 ALT3.>, 5 ALT1.>
- HTTPS: 200 at https://properwebtechnologies.com/
- Certificate days remaining: 79
- SPF: v=spf1 include:_spf.mail.hostinger.com include:_spf.google.com ~all
- DMARC: v=DMARC1; p=none
- DKIM selectors found: google

## 3. Posture (worth tightening, not broken)

- SPF ends in ~all (softfail), not -all (enforced)
- DMARC p=none only: reporting without enforcement

## 4. Why each blocking defect costs money


## 5. Fixed-price remediation

- **DNS & email authentication fix — $129.00** : SPF, DKIM, DMARC records published at the correct values for your existing mail provider, then verified with a live delivery test.
- Deep audit (payment/webhook/config) — priced after a 20-minute look.

Records are published at your DNS host; we supply the exact values and a verification transcript. No shared credentials needed.

_This report contains only information already served publicly by your domain. No testing, scanning, or access beyond that was performed._
