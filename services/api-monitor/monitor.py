
import requests
import time
import json
from datetime import datetime

def check_apis(targets):
    results = []
    for name, url in targets.items():
        start = time.time()
        try:
            res = requests.get(url, timeout=10)
            latency = (time.time() - start) * 1000
            results.append({
                "name": name,
                "url": url,
                "status": res.status_code,
                "latency_ms": round(latency, 2),
                "timestamp": datetime.now().isoformat()
            })
        except Exception as e:
            results.append({
                "name": name,
                "url": url,
                "status": "FAILED",
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            })
    return results

if __name__ == "__main__":
    # Example targets
    targets = {
        "Stripe API": "https://api.stripe.com/healthcheck",
        "PayPal API": "https://api.paypal.com/v1/notifications/webhooks-event-types",
        "GitHub API": "https://api.github.com/zen"
    }
    print(json.dumps(check_apis(targets), indent=2))
