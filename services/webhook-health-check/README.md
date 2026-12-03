# Webhook Health Check Diagnostic API

A micro-service for developers to validate their webhook signature verification logic.

## Why?
Webhook signature verification is the most common point of failure in payment integrations (Stripe, PayPal, etc.). This tool allows developers to test their parsing and hashing logic against a known reference implementation without needing to fire real events from a dashboard.

## Endpoints

### 1. GET /generate-test-payload
Generates a valid test payload and header.
- Query param: `secret` (optional)

### 2. POST /verify-signature
Validates a payload against a secret and signature.
- Body: `{"payload": "...", "secret": "...", "signature": "..."}`

## License
MIT
