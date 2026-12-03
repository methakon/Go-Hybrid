from flask import Flask, request, jsonify
import subprocess
import os
import json
from auditor import LaravelAuditor

app = Flask(__name__)

# Security: In a real deployment, we'd never let users specify arbitrary paths.
# This would be used on a backend that pulls a repo and scans it.

@app.route('/audit', methods=['POST'])
def run_audit():
    data = request.json
    path = data.get('path')
    
    if not path or not os.path.exists(path):
        return jsonify({"error": "Invalid path"}), 400
    
    auditor = LaravelAuditor(path)
    results = auditor.scan()
    return jsonify(results)

@app.route('/status', methods=['GET'])
def status():
    return jsonify({"status": "active", "service": "Laravel Security Auditor Dec 2026"})

if __name__ == '__main__':
    app.run(port=8091)
