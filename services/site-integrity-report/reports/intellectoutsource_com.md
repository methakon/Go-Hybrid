# Site & email-deliverability report — intellectoutsource.com
_Generated 2026-12-03 15:42 UTC from passive observation only._

**Verdict:** 1 blocking defect(s), 1 posture item(s).

## 1. What we observed

- Apex A record: 172.67.73.238, 104.26.7.182, 104.26.6.182
- Mail exchanger: 10 mailstore1.secureserver.net, 0 smtp.A
- HTTPS: 200 at https://www.intellectoutsource.com/
- Certificate days remaining: 76
- SPF: v=spf1 a mx include:_spf.elasticemail.com include:secureserver.net ~all
- DMARC: v=DMARC1; p=quarantine; rua=mailto:postmaster@intellectoutsource.com; ruf=mailto:postmaster@intellectoutsource.com; pct=100;
- DKIM selectors found: none

## 2. Blocking defects

- **no DKIM key on any probed selector**

## 3. Posture (worth tightening, not broken)

- SPF ends in ~all (softfail), not -all (enforced)

## 4. Why each blocking defect costs money

- No DKIM key on a probed selector means messages carry no cryptographic signature to validate; combined with the above it drives bulk mail to spam.

## 5. Fixed-price remediation

- **DNS & email authentication fix — $129.00** : SPF, DKIM, DMARC records published at the correct values for your existing mail provider, then verified with a live delivery test.
- Deep audit (payment/webhook/config) — priced after a 20-minute look.

Records are published at your DNS host; we supply the exact values and a verification transcript. No shared credentials needed.

_This report contains only information already served publicly by your domain. No testing, scanning, or access beyond that was performed._
