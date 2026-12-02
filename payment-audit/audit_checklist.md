# Payment Webhook Resilience Audit Checklist (2026)

1. **Signature Verification:** Is every webhook cryptographically verified?
2. **Raw Body Access:** Does the app use the raw request body for verification (mandatory for Stripe/Razorpay)?
3. **Idempotency:** Does the app store and check Event IDs to prevent double-processing?
4. **Error Handling:** Does the handler return a 2xx immediately and process asynchronously (to avoid timeouts)?
5. **Database Transactions:** Is the database update wrapped in a transaction to prevent partial state?
6. **Out-of-Order Handling:** Does the app handle events that arrive out of sequence?
7. **Logging:** Are all incoming webhook payloads logged for debugging?
8. **Security:** Is the webhook endpoint protected against CSRF?
9. **Environment Management:** Are webhook secrets stored securely (not hardcoded)?
10. **Test Coverage:** Are there tests for 'failure' cases (invalid signature, duplicate event)?
