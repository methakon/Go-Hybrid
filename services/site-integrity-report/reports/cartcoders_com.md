# Site & email-deliverability report — cartcoders.com
_Generated 2026-12-03 15:42 UTC from passive observation only._

**Verdict:** 1 blocking defect(s), 1 posture item(s).

## 1. What we observed

- Apex A record: 104.26.10.95, 172.67.73.75, 104.26.11.95
- Mail exchanger: 10 mxa.mailgun.org, 10 mxb.2, 5 alt1.aspmx.l.google., 5 alt2.f, 1 f, 1 shops.myshopify., 10 alt3.aspmx.l.googlemail., 10 alt4.�
- HTTPS: 200 at https://cartcoders.com/
- Certificate days remaining: 82
- SPF: v=spf1 include:mailgun.org include:_spf.google.com -all
- DMARC: v=DMARC1; p=none; pct=100; fo=1; ri=3600; rua=mailto:dff10bf@dmarc.mailgun.org,mailto:d774428d@inbox.ondmarc.com; ruf=mailto:dff10bf@dmarc.mailgun.org,mailto:d774428d@inbox.ondmarc.com;
- DKIM selectors found: none

## 2. Blocking defects

- **no DKIM key on any probed selector**

## 3. Posture (worth tightening, not broken)

- DMARC p=none only: reporting without enforcement

## 4. Why each blocking defect costs money

- No DKIM key on a probed selector means messages carry no cryptographic signature to validate; combined with the above it drives bulk mail to spam.

## 5. Fixed-price remediation

- **DNS & email authentication fix — $129.00** : SPF, DKIM, DMARC records published at the correct values for your existing mail provider, then verified with a live delivery test.
- Deep audit (payment/webhook/config) — priced after a 20-minute look.

Records are published at your DNS host; we supply the exact values and a verification transcript. No shared credentials needed.

_This report contains only information already served publicly by your domain. No testing, scanning, or access beyond that was performed._
