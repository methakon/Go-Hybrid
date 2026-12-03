import hmac
import hashlib
import time
from flask import Flask, request, jsonify

app = Flask(__name__)

# This is a diagnostic tool for developers to test their webhook payloads
# and signature verification logic without needing a real Stripe account.

@app.route('/verify-signature', methods=['POST'])
def verify_signature():
    """
    Simulates a signature verification check.
    Expects:
    - payload: raw bytes
    - secret: the webhook signing secret
    - signature: the signature header (e.g. t=...,v1=...)
    """
    data = request.get_json()
    payload = data.get('payload', '')
    secret = data.get('secret', '')
    signature_header = data.get('signature', '')
    
    if not payload or not secret or not signature_header:
        return jsonify({"error": "Missing required fields: payload, secret, signature"}), 400
    
    try:
        # Parse t and v1 from header
        parts = signature_header.split(',')
        timestamp = parts[0].split('=')[1]
        v1_signature = parts[1].split('=')[1]
        
        signed_payload = f"{timestamp}.{payload}"
        expected_signature = hmac.new(
            secret.encode('utf-8'),
            signed_payload.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()
        
        if hmac.compare_digest(expected_signature, v1_signature):
            return jsonify({"status": "success", "message": "Signature verified"}), 200
        else:
            return jsonify({"status": "error", "message": "Signature mismatch"}), 400
            
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/generate-test-payload', methods=['GET'])
def generate_test():
    """
    Generates a valid Stripe-like test payload and signature for a given secret.
    """
    secret = request.args.get('secret', 'whsec_test_secret')
    payload = '{"id": "evt_test", "type": "payment_intent.succeeded"}'
    timestamp = str(int(time.time()))
    
    signed_payload = f"{timestamp}.{payload}"
    signature = hmac.new(
        secret.encode('utf-8'),
        signed_payload.encode('utf-8'),
        hashlib.sha256
    ).hexdigest()
    
    header = f"t={timestamp},v1={signature}"
    
    return jsonify({
        "payload": payload,
        "secret": secret,
        "signature": header,
        "curl_example": f"curl -X POST -H 'Content-Type: application/json' -d '{{\"payload\": {payload}, \"secret\": \"{secret}\", \"signature\": \"{header}\"}}' http://localhost:8080/verify-signature"
    })

if __name__ == '__main__':
    app.run(port=8082)
