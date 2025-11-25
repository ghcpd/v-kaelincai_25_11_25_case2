from flask import Flask, request, jsonify
import time
import threading

app = Flask(__name__)

@app.route('/api/v1/checkStock', methods=['POST'])
def check_stock():
    payload = request.get_json() or {}
    sku = payload.get('sku')
    # Provide a simple mapping for test behavior
    if sku == 'TIMEOUT':
        time.sleep(6)  # designed to trigger client timeout
    if sku == 'ERROR':
        return jsonify({'error':'internal'}), 500

    # Baseline: return immediate availability
    if sku == 'ZERO':
        return jsonify({"sku": sku, "available": False, "quantity": 0})
    if sku == 'RESERVE':
        return jsonify({"sku": sku, "available": True, "quantity": 2})

    return jsonify({"sku": sku, "available": True, "quantity": 12})

def run(host='127.0.0.1', port=5001):
    app.run(host=host, port=port)

if __name__ == '__main__':
    run()
