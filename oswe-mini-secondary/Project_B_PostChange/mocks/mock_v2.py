from flask import Flask, request, jsonify
import time
import threading
from datetime import datetime, timedelta, timezone

app = Flask(__name__)

# in-memory status store keyed by correlation id
status_store = {}

@app.route('/api/v2/stock/availability', methods=['POST'])
def availability():
    payload = request.get_json() or {}
    sku = payload.get('sku')
    region = payload.get('regionId')
    wg = payload.get('warehouseGroup')

    # validation
    if not region:
        return jsonify({'error': 'regionId missing'}), 400
    if wg == 'BAD':
        return jsonify({'error':'invalid warehouseGroup'}), 400

    # simulate behaviors
    if sku == 'TIMEOUT':
        time.sleep(6)
    if sku == 'ERROR':
        return jsonify({'error':'internal'}), 500
    if sku == 'ZERO':
        return jsonify({"sku": sku, "available": False, "quantity": 0, "availabilityStatus": "confirmed"})

    if sku == 'PENDING_SKU':
        # create correlation id and schedule confirmation in 1s
        cid = f"cid-{int(time.time()*1000)}"
        status_store[cid] = {'sku': sku, 'available': True, 'quantity': 5, 'availabilityStatus': 'pending'}
        # schedule resolution
        def mark_ready():
            time.sleep(1)
            status_store[cid] = {'sku': sku, 'available': True, 'quantity': 5, 'availabilityStatus': 'confirmed'}
        threading.Thread(target=mark_ready, daemon=True).start()
        future = (datetime.now(timezone.utc) + timedelta(seconds=1)).isoformat()
        return jsonify({'sku': sku, 'availabilityStatus': 'pending', 'correlationId': cid, 'syncTimestamp': future}), 202

    # default immediate confirmed
    return jsonify({'sku': sku, 'available': True, 'quantity': 12, 'availabilityStatus': 'confirmed'}), 200


@app.route('/api/v2/stock/availability/status/<correlation_id>', methods=['GET'])
def status(correlation_id):
    rec = status_store.get(correlation_id)
    if not rec:
        return jsonify({'error':'not_found'}), 404
    return jsonify(rec), 200

def run(host='127.0.0.1', port=6001):
    app.run(host=host, port=port)

if __name__ == '__main__':
    run()
