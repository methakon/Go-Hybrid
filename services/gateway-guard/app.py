import os
import requests
from flask import Flask, request, jsonify

app = Flask(__name__)

@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "active", "service": "GatewayGuard API"}), 200

@app.route('/verify-webhook', methods=['POST'])
def verify_webhook():
    """
    Checks if a webhook URL is publicly accessible and returns 200.
    Simulates a gateway probe.
    """
    data = request.get_json()
    url = data.get('url')
    gateway = data.get('gateway', 'generic') # stripe, paypal, etc.

    if not url:
        return jsonify({"error": "Missing webhook URL"}), 400

    try:
        # Simulate a gateway ping (POST with empty body or mock signature)
        headers = {
            'User-Agent': 'GatewayGuard-Audit-Bot/1.0',
            'X-Gateway-Guard-Probe': 'true'
        }
        
        # Most gateways use POST
        response = requests.post(url, json={}, headers=headers, timeout=5)
        
        # 403 or 401 might mean signature check is working (GOOD)
        # 404 or 500 means endpoint is broken (BAD)
        # 200 without signature might mean it's too permissive (WARNING)
        
        status_code = response.status_code
        is_healthy = status_code in [200, 201, 401, 403]
        
        return jsonify({
            "url": url,
            "gateway": gateway,
            "http_status": status_code,
            "is_reachable": True,
            "verdict": "HEALTHY" if is_healthy else "UNHEALTHY",
            "recommendation": "All good" if is_healthy else "Check if the route exists and is not blocked by a firewall/CSRF."
        }), 200

    except Exception as e:
        return jsonify({
            "url": url,
            "is_reachable": False,
            "error": str(e),
            "verdict": "BROKEN"
        }), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 8082))
    app.run(host='0.0.0.0', port=port)
