# Site & email-deliverability report — prettifycreative.com
_Generated 2026-12-03 15:42 UTC from passive observation only._

**Verdict:** 0 blocking defect(s), 2 posture item(s).

## 1. What we observed

- Apex A record: 157.20.51.178
- Mail exchanger: 1 ASPMX.L.GOOGLE., 10 ALT4.4, 5 ALT2.4, 1 smtp.<, 10 ALT3.4, 5 ALT1.4
- HTTPS: 200 at https://www.prettifycreative.com/
- Certificate days remaining: 51
- SPF: v=spf1 +ip4:157.20.51.178 +include:_spf.google.com ~all
- DMARC: v=DMARC1; p=none; rua=mailto:postmaster@prettifycreative.com, mailto:dmarc@prettifycreative.com; pct=100; adkim=s; aspf=s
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
