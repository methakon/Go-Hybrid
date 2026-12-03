import os
import sys
import requests
import json

def audit_webhook(url):
    print(f"Auditing Webhook Endpoint: {url}")
    results = {
        "url": url,
        "checks": [],
        "grade": "C"
    }

    try:
        # Check if URL is HTTPS
        if url.startswith("https://"):
            results["checks"].append({"check": "HTTPS", "status": "PASS", "note": "Endpoint is encrypted."})
        else:
            results["checks"].append({"check": "HTTPS", "status": "FAIL", "note": "Endpoint is insecure. Webhooks MUST use HTTPS."})
            results["grade"] = "F"

        # Try a GET request to see if it's reachable
        # Note: Many webhooks only accept POST, but we check if the URL is even active.
        response = requests.get(url, timeout=5)
        results["checks"].append({"check": "Reachability", "status": "PASS", "note": f"Responded with status {response.status_code}"})
        
        # Check for security headers
        headers = response.headers
        if "X-Content-Type-Options" in headers:
             results["checks"].append({"check": "X-Content-Type-Options", "status": "PASS"})
        else:
             results["checks"].append({"check": "X-Content-Type-Options", "status": "WARN", "note": "Missing X-Content-Type-Options header."})

    except Exception as e:
        results["checks"].append({"check": "Reachability", "status": "FAIL", "note": str(e)})
        results["grade"] = "F"

    # Best Practice Recommendations
    recommendations = [
        "Implement IP Whitelisting for provider IPs.",
        "Verify Webhook Signatures (e.g., Stripe-Signature, X-Paystack-Signature).",
        "Use a Secret that is NOT hardcoded in source control.",
        "Implement Idempotency to handle duplicate events."
    ]
    results["recommendations"] = recommendations
    
    return results

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 app.py <webhook_url>")
        sys.exit(1)
    
    url = sys.argv[1]
    report = audit_webhook(url)
    print(json.dumps(report, indent=2))
