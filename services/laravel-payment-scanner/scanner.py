
import os
import re

def scan_payment_issues(directory):
    issues = []
    # Pattern for the specific WooCommerce/PayPal landing_page issue
    paypal_landing_pattern = re.compile(r"['\"]landing_page['\"]\s*=>\s*['\"]BILLING['\"]")
    # Pattern for missing webhook signature verification (generic)
    webhook_sig_pattern = re.compile(r"public function handleWebhook")
    
    for root, _, files in os.walk(directory):
        for file in files:
            if file.endswith('.php'):
                path = os.path.join(root, file)
                with open(path, 'r', errors='ignore') as f:
                    content = f.read()
                    if paypal_landing_pattern.search(content):
                        issues.append(f"CRITICAL: Found deprecated PayPal landing_page='BILLING' in {path}")
                    if "Stripe\\Webhook" in content and "constructEvent" not in content:
                        issues.append(f"SECURITY: Potential missing Stripe webhook signature verification in {path}")
    return issues

if __name__ == "__main__":
    import sys
    target = sys.argv[1] if len(sys.argv) > 1 else "."
    results = scan_payment_issues(target)
    for res in results:
        print(res)
    if not results:
        print("No payment integrity issues found.")
