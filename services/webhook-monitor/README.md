# WebhookWatch for Laravel & PHP

## The Pain
Webhooks (Stripe, PayPal, Paystack, Shopify) are the "silent failure" point of modern apps. If a webhook fails, your app doesn't mark the order as paid, doesn't send the digital product, and your customer complains. 

Most developers only find out about a failure when a support ticket arrives.

## The Solution
A drop-in "Integrity Monitor" that logs every incoming webhook, catches any exception during processing, and alerts you immediately via Telegram or Email.

## Features
- **Raw Request Capture:** Saves the full payload and headers for debugging.
- **Exception Tracing:** Logs exactly where your code failed.
- **Instant Alerts:** Telegram bot integration for real-time failure notifications.
- **Performance Tracking:** Measures how long your webhook processing takes (to avoid timeouts).

## Installation
Just drop `WebhookMonitor.php` into your project and call it at the start of your webhook controller.

## Pricing
- **Single License:** $49
- **Agency License (Unlimited):** $199
- **Managed Setup & Audit:** $299 (We audit your current webhooks and set up the monitor for you).
