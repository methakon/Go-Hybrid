# NextJS Paystack SaaS Starter

A production-ready Next.js template for SaaS products targeting the African market.

## Features
- **Hardened Paystack Integration**: Resolved callback-vs-webhook race condition.
- **Security-First**: Integrated security headers and CSRF protection.
- **Subscription Ready**: Pre-built flows for Monthly/Yearly plans.
- **Localized**: Pre-configured for GHS, NGN, KES, and ZAR.

## Why this?
Most Paystack implementations fail at scale because of how browsers handle redirects vs how webhooks arrive. This starter uses a robust server-side verification loop that ensures users are never stuck on a "Payment Pending" screen.

## ROI
Targeting 5-10 sales at $49 each to developers on IndieHackers or local tech hubs.
