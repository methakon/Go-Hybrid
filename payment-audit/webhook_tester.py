import hmac
import hashlib
import json
import requests

def simulate_webhook(url, secret, payload, event_id):
    # Simulated Stripe-style signature
    signature = hmac.new(secret.encode(), payload.encode(), hashlib.sha256).hexdigest()
    headers = {
        "Stripe-Signature": f"t=123,v1={signature}",
        "X-Event-Id": event_id
    }
    print(f"Sending test webhook to {url}...")
    try:
        r = requests.post(url, data=payload, headers=headers, timeout=5)
        print(f"Response: {r.status_code} - {r.text}")
    except Exception as e:
        print(f"Error: {e}")

# Example usage:
# simulate_webhook("https://your-app.com/api/webhooks/stripe", "whsec_...", '{"type": "invoice.paid"}', "evt_123")
