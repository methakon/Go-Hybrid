import requests
import sys
import socket
import ssl
from datetime import datetime

def check_webhook(url):
    print(f"[*] Checking Webhook: {url}")
    try:
        # Check for redirects
        resp = requests.post(url, allow_redirects=False, timeout=10)
        if resp.status_code in [301, 302]:
            return f"[FAIL] Webhook redirects to {resp.headers.get('Location')}. Stripe/PayPal will fail."
        
        # Check for 419 (Laravel CSRF)
        if resp.status_code == 419:
            return "[FAIL] Webhook blocked by CSRF (419 Error). Exclude this route in VerifyCsrfToken.php."
        
        return f"[PASS] Status: {resp.status_code}"
    except Exception as e:
        return f"[ERROR] {str(e)}"

def check_ssl(domain):
    print(f"[*] Checking SSL for: {domain}")
    try:
        context = ssl.create_default_context()
        with socket.create_connection((domain, 443)) as sock:
            with context.wrap_socket(sock, server_hostname=domain) as ssock:
                cert = ssock.getpeercert()
                if not cert:
                    return "[FAIL] No certificate found."
                expiry_str = cert.get('notAfter')
                if not expiry_str:
                    return "[FAIL] No expiry date in certificate."
                expiry = datetime.strptime(expiry_str, "%b %d %H:%M:%S %Y %Z")
                days_left = (expiry - datetime.now()).days
                if days_left < 7:
                    return f"[WARN] SSL expires in {days_left} days."
                return f"[PASS] SSL valid for {days_left} days."
    except Exception as e:
        return f"[ERROR] {str(e)}"

def check_headers(url):
    print(f"[*] Checking Security Headers: {url}")
    try:
        resp = requests.get(url, timeout=10)
        headers = resp.headers
        missing = []
        for h in ['X-Content-Type-Options', 'X-Frame-Options', 'Content-Security-Policy']:
            if h not in headers:
                missing.append(h)
        if missing:
            return f"[WARN] Missing headers: {', '.join(missing)}"
        return "[PASS] Essential security headers found."
    except Exception as e:
        return f"[ERROR] {str(e)}"

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 audit_tool.py <domain_or_url>")
        sys.exit(1)
    
    target = sys.argv[1]
    domain = target.replace('https://', '').replace('http://', '').split('/')[0]
    
    print(f"--- Resilience Audit for {target} ---")
    print(check_ssl(domain))
    print(check_headers(target if target.startswith('http') else 'https://' + target))
    # If URL looks like a path, check as webhook too
    if '/' in target.replace('https://', '').replace('http://', ''):
        print(check_webhook(target if target.startswith('http') else 'https://' + target))
