from flask import Flask, jsonify
import subprocess
import json
import os

app = Flask(__name__)

@app.route('/bounties', methods=['GET'])
def get_bounties():
    # Run the radar and capture output
    # Since bounty_radar.py prints a summary, we might need a machine-readable version.
    # I'll create a modified version or just parse the output.
    try:
        # In a real scenario, we'd import the logic. 
        # For this demo/service launch, we'll call the script with a JSON flag if it supports it, 
        # or just return the last known radar results from radar_last.json.
        if os.path.exists('../../radar_last.json'):
            with open('../../radar_last.json', 'r') as f:
                data = json.load(f)
            return jsonify(data)
        else:
            return jsonify({"error": "No radar data available"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8091)
