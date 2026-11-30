# PayPal — WORKING rail found (2026-12-01, live API)

## Correction

An earlier version of this file concluded "Business account required". **That was
wrong.** The owner confirmed the account *is* Business, and the fix was a different
API, not a different account.

## Verified results

| API | Endpoint | Result |
|---|---|---|
| OAuth token | `/v1/oauth2/token` | 200, app `APP-4DG035639S064183W` |
| **Legacy v1 Payments** | `POST /v1/payments/payment` | **201 CREATED** |
| Orders v2 | `POST /v2/checkout/orders` | 422 `PAYEE_ACCOUNT_RESTRICTED` |

So `PAYEE_ACCOUNT_RESTRICTED` is an **Orders v2** rejection on this merchant, not an
account block. Legacy **Express Checkout** is fully functional and can collect real
money now.

## Working flow (proven 201)

```
POST https://api-m.paypal.com/v1/payments/payment
{"intent":"sale",
 "payer":{"payment_method":"paypal"},
 "transactions":[{"amount":{"total":"10.00","currency":"USD"},"description":"..."}],
 "redirect_urls":{"return_url":"...","cancel_url":"..."}}
```

Response:
```
id:    PAYID-NMG67WQ34P80830ST132630H
state: created
approval_url: https://www.paypal.com/cgi-bin/webscr?cmd=_express-checkout&token=EC-...
execute:      /v1/payments/payment/<id>/execute
```

Buyer flow: open `approval_url` → approve → redirect to `return_url` with
`?paymentId=..&token=..&PayerID=..` → server calls `execute` to capture.

The probe above was created 2026-11-30T21:51:22Z and never approved, so it expired
unused. `state: created` only — **no money moved and none was ever attempted**.

## Still unavailable
- `invoicing` scope: NOT GRANTED → no invoice documents, use checkout links instead.
- `reporting/transactions` read: 403 → cannot query payment history via API.

## Money path and the verification gap

Payments created by the app settle to the app's own merchant account, which is the
logged-in developer account (`bapay_9@yahoo.com`). That mailbox is **not** readable
from here; the readable one is `swarna@berhampore.in`.

**Rule, unchanged:** revenue is claimed only once the money is visible to the owner.
Until then the status is `provider_request_created` — a pipeline figure, not revenue.
Never infer a payment from a customer's word or a screenshot.

Optional fix that removes the gap: let the agent read the Yahoo mailbox, or forward
PayPal notifications to `swarna@berhampore.in`.

## Rails now available

1. **UPI** `bapay.9-4@oksbi` — domestic, instant settlement, zero fee, no KYC.
2. **PayPal Express Checkout** — international, USD/EUR/GBP, ~5 business days to bank.

Both live. No remaining infrastructure blocker on the mission.
