# Site & email-deliverability report — networkhandlers.ai
_Generated 2026-12-03 15:42 UTC from passive observation only._

**Verdict:** 3 blocking defect(s), 0 posture item(s).

## 1. What we observed

- Apex A record: 76.223.67.189, 13.248.213.45
- Mail exchanger: none published
- HTTPS: 200 at https://networkhandlers.ai/
- Certificate days remaining: 193
- SPF: none published
- DMARC: v=DMARC1; p=quarantine; adkim=r; aspf=r; rua=mailto:dmarc_rua@onsecureserver.net;
- DKIM selectors found: none

## 2. Blocking defects

- **no MX record: cannot receive email**
- **no SPF record: mail can be spoofed in the sender's name**
- **no DKIM key on any probed selector**

## 4. Why each blocking defect costs money

- A domain with no usable MX record **cannot receive email at all**: invoices, quote requests, password resets and customer replies all bounce. Every send to it is a guaranteed loss.
- Without a single valid SPF record, receivers cannot tell your mail from a spoof of it. Expect spam placement and, for invoice-shaped mail, outright rejection.
- No DKIM key on a probed selector means messages carry no cryptographic signature to validate; combined with the above it drives bulk mail to spam.

## 5. Fixed-price remediation

- **DNS & email authentication fix — $129.00** : SPF, DKIM, DMARC records published at the correct values for your existing mail provider, then verified with a live delivery test.
- Deep audit (payment/webhook/config) — priced after a 20-minute look.

Records are published at your DNS host; we supply the exact values and a verification transcript. No shared credentials needed.

_This report contains only information already served publicly by your domain. No testing, scanning, or access beyond that was performed._
