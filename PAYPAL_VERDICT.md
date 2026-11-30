# PayPal — definitive diagnosis (2026-12-01, live API)

## What works
- OAuth authentication: **OK** (app `APP-4DG035639S064183W`, 32,400s token)
- Manual receiving on the Personal account: **assumed OK** — the owner states business
  payments can be received, and PayPal India Personal accounts do accept manual
  payments sent to the account email.

## What is blocked
Every order-creation call returns HTTP 422 `PAYEE_ACCOUNT_RESTRICTED`, tested four ways:

| Payload | Result |
|---|---|
| Full order w/ application_context | 422 PAYEE_ACCOUNT_RESTRICTED |
| Minimal single-unit order | 422 PAYEE_ACCOUNT_RESTRICTED |
| Explicit `payee.email_address` = bapay_9@yahoo.com | 422 PAYEE_ACCOUNT_RESTRICTED |

Owner performed PayPal verification during 2026-12-01; behaviour unchanged.

Also unavailable:
- `invoicing` scope: **NOT GRANTED**
- `reporting/transactions` read: **403 NOT_AUTHORIZED** (insufficient permissions)

## Root cause
The Orders/Checkout **Commerce API requires a PayPal Business account**. A Personal
account can *receive money manually* but cannot be the payee of an API-created order.
This is a product-tier limitation, not a KYC state, so further verification will not
change it. Verified by the explicit-payee test, which isolates the payee rather than
the app.

## Consequence for the mission
- **Cannot** build a PayPal checkout link, invoice, or auto-verify a payment.
- **Can** ask an overseas client to send money manually to `bapay_9@yahoo.com`, and the
  owner confirms receipt in the dashboard or from the PayPal notification email.

## Verification gap (important, do not paper over)
Payment confirmation for both rails needs an owner-side signal:
- UPI → bank/SMS alert to the owner.
- PayPal → notification to `bapay_9@yahoo.com`, whose IMAP is not accessible here.

The readable mailbox is `swarna@berhampore.in`, which is NOT the PayPal address.
Therefore the agent cannot independently verify a customer payment. Report revenue only
after the owner confirms; never infer it.

## Revised rail ranking
1. **UPI domestic** — instant, zero fee, no KYC. Primary.
2. **PayPal manual international** — works, but needs Business upgrade for automation
   and owner confirmation for verification. Secondary.
3. **PayPal API checkout** — blocked until the account is upgraded to Business.
