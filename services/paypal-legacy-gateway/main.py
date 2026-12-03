import http.server
import json
import os
import requests
from urllib.parse import urlparse, parse_qs

# Configuration - should be set in environment
PAYPAL_CLIENT_ID = os.environ.get("PAYPAL_CLIENT_ID")
PAYPAL_SECRET = os.environ.get("PAYPAL_SECRET")
PAYPAL_ENV = os.environ.get("PAYPAL_ENV", "live") # 'live' or 'sandbox'

BASE_URL = "https://api-m.paypal.com" if PAYPAL_ENV == "live" else "https://api-m.sandbox.paypal.com"

class PayPalLegacyHandler(http.server.BaseHTTPRequestHandler):
    def _send_response(self, status, data):
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(data).encode("utf-8"))

    def get_access_token(self):
        url = f"{BASE_URL}/v1/oauth2/token"
        client_id = PAYPAL_CLIENT_ID or ""
        secret = PAYPAL_SECRET or ""
        res = requests.post(
            url,
            auth=(client_id, secret),
            data={"grant_type": "client_credentials"}
        )
        if res.status_code == 200:
            return res.json().get("access_token")
        return None

    def do_POST(self):
        if self.path == "/create-payment":
            content_length = int(self.headers["Content-Length"])
            post_data = json.loads(self.rfile.read(content_length))
            
            amount = post_data.get("amount", "10.00")
            description = post_data.get("description", "Service Payment")
            return_url = post_data.get("return_url", "https://example.com/ok")
            cancel_url = post_data.get("cancel_url", "https://example.com/no")

            token = self.get_access_token()
            if not token:
                return self._send_response(500, {"error": "Could not get PayPal token"})

            url = f"{BASE_URL}/v1/payments/payment"
            headers = {
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json"
            }
            payload = {
                "intent": "sale",
                "payer": {"payment_method": "paypal"},
                "transactions": [{
                    "amount": {"total": amount, "currency": "USD"},
                    "description": description
                }],
                "redirect_urls": {
                    "return_url": return_url,
                    "cancel_url": cancel_url
                }
            }
            
            res = requests.post(url, headers=headers, json=payload)
            self._send_response(res.status_code, res.json())

        elif self.path == "/execute-payment":
            content_length = int(self.headers["Content-Length"])
            post_data = json.loads(self.rfile.read(content_length))
            
            payment_id = post_data.get("paymentId")
            payer_id = post_data.get("payerId")

            if not payment_id or not payer_id:
                return self._send_response(400, {"error": "Missing paymentId or payerId"})

            token = self.get_access_token()
            if not token:
                return self._send_response(500, {"error": "Could not get PayPal token"})

            url = f"{BASE_URL}/v1/payments/payment/{payment_id}/execute"
            headers = {
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json"
            }
            payload = {"payer_id": payer_id}
            
            res = requests.post(url, headers=headers, json=payload)
            self._send_response(res.status_code, res.json())
        else:
            self._send_response(404, {"error": "Not Found"})

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8081))
    server = http.server.HTTPServer(("", port), PayPalLegacyHandler)
    print(f"PayPal Legacy Gateway running on port {port}...")
    server.serve_forever()
