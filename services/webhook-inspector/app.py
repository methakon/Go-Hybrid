
import os
import json
import sqlite3
from flask import Flask, request, jsonify

app = Flask(__name__)
DB_PATH = 'webhooks.db'

def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute('CREATE TABLE IF NOT EXISTS hooks (id INTEGER PRIMARY KEY, source TEXT, payload TEXT, headers TEXT, received_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)')
    conn.close()

@app.route('/inspect/<source>', methods=['POST'])
def inspect(source):
    payload = request.get_data(as_text=True)
    headers = json.dumps(dict(request.headers))
    conn = sqlite3.connect(DB_PATH)
    conn.execute('INSERT INTO hooks (source, payload, headers) VALUES (?, ?, ?)', (source, payload, headers))
    conn.commit()
    conn.close()
    return jsonify({"status": "captured", "source": source})

if __name__ == '__main__':
    init_db()
    app.run(port=8081)
