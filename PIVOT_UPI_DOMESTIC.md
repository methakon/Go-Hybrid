> **SUPERSEDED 2026-12-01.** The premise of this file — that PayPal could not
> receive money — was wrong. The Orders v2 API rejects this merchant, but the
> legacy Express Checkout API works (HTTP 201). See `PAYPAL_VERDICT.md`.
> The domestic UPI plan below is still valid and remains the primary rail;
> only the claim that international payment is impossible was incorrect.

# Pivot 2026-12-01 — PayPal blocked, UPI domestic is the only live rail

## Verified finding (live API call, not assumption)

`POST https://api-m.paypal.com/v2/checkout/orders` returns 422:

```json
{"issue": "PAYEE_ACCOUNT_RESTRICTED",
 "description": "The merchant account is restricted.",
 "debug_id": "6efa29a50ae0f"}
```

Auth works (app `APP-4DG035639S064183W`, 32,400s token) but the **merchant account
cannot receive payments**. This is an account-level restriction the owner must clear
in the PayPal dashboard — it is not a scope toggle and not something an agent can
permute around. Every international rail (Superteam, overseas clients, foreign
bounties) is therefore closed until that is resolved.

Also confirmed absent: `invoicing` scope. Orders would have worked, but the payee
restriction blocks even that.

## What still works: UPI

Owner-supplied UPI on file: `bapay.9-4@oksbi`

| Property | Value | Consequence |
|---|---|---|
| Settlement | instant | no 5-day lag; deadline-safe |
| Fee | 0% | a ₹12,000 quote is ₹12,000 |
| Geography | domestic India only | **must sell to Indian customers** |
| KYC | none needed from us | no owner blocking action |

This is strictly better than PayPal for the deadline except for one thing: the buyer
must be in India.

## Strategic consequence

Every previously-ranked opportunity was international and is now dead:

- Superteam bounties → pay in USDC/foreign, need PayPal/foreign rail. DEAD.
- Kaggle → pays Jan 2027. DEAD for deadline.
- Overseas freelance platforms → payout rails are PayPal/bank-in-USD. BLOCKED.
- GitHub/Algora bounties → same international payout problem. BLOCKED.

The only reachable revenue is **Indian businesses paying INR over UPI**.

## The asset that makes this viable

Owner: 16+ years backend, Laravel / CodeIgniter / NestJS / Node / TypeScript / PHP /
MySQL / Oracle / REST / GraphQL / Docker / AWS, **payment gateway and CRM
integrations**, based Kolkata, ~3.3k LinkedIn followers.

Indian SMEs actively pay for exactly these, and the payment-gateway specialty is the
highest-value sliver: Razorpay/Cashfree/PayU integrations break constantly and are
business-critical (a broken checkout costs the client money every hour).

## Offer (narrow, priced, deliverable in 48h)

> **Payment-gateway rescue — ₹12,000 flat, 48 hours.**
> Razorpay / Cashfree / PayU / CCAvenue integration failing, webhooks not firing,
> payments captured but orders not updating, or settlement reconciliation broken.
> Fixed scope, fixed price, fixed deadline. Delivered with a written test report.

Why this shape:
- Fixed price converts; hourly invites negotiation and scope creep.
- 48h makes the deadline argument for the buyer.
- "Rescue" (not "build") targets buyers already in pain and already funded.
- Test report gives acceptance evidence and justifies payment.

## Acquisition order (highest probability first)

1. **Warm network** — owner's 3.3k LinkedIn followers. Highest conversion by far.
   Requires the owner to post (no impersonation). Prepared text is ready in `outreach/`.
2. **Active-demand boards** — people currently posting "need Laravel dev" / "Razorpay
   integration help". Respond within hours with a priced, specific offer.
3. **Cold email to businesses with visible symptoms** — e.g. a site whose checkout
   errors publicly. Volume play, lowest conversion, used last.

## Discipline

- Count revenue only when the money is visible in the owner's verified account.
- UPI payment: verify the credit reference, not a screenshot.
- Never invent a UPI ID or bank detail.
- Disclose AI assistance where required; never claim to be the owner.
