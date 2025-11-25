from flask import Flask, send_from_directory, jsonify, request
import os
import json
import time
from threading import Thread

app = Flask(__name__, static_folder='../src', static_url_path='')
DATA_DIR = os.path.join(os.path.dirname(__file__), '..', 'data')

def _latency():
    # Accept server-level latency via header or query param
    lat = request.args.get('latency') or request.headers.get('X-Latency')
    try:
        lat_ms = int(lat) if lat is not None else 0
    except Exception:
        lat_ms = 0
    if lat_ms > 0:
        time.sleep(lat_ms / 1000.0)

@app.route('/')
def index():
    return send_from_directory(app.static_folder, 'index.html')

@app.route('/<path:path>')
def static_proxy(path):
    return send_from_directory(app.static_folder, path)

@app.route('/api/tags')
def tags():
    _latency()
    tags_file = os.path.join(DATA_DIR, 'tags.json')
    with open(tags_file) as f:
        data = json.load(f)
    # Support dataset size header to simulate heavy data
    dataset = request.headers.get('X-Dataset-Size') or request.args.get('dataset_size')
    if str(dataset).lower() == 'large':
        # append many tags
        data['tags'] = data['tags'] + [f'extra_tag_{i}' for i in range(100)]
    return jsonify(data)

@app.route('/api/members')
def members():
    _latency()
    members_file = os.path.join(DATA_DIR, 'members.json')
    with open(members_file) as f:
        data = json.load(f)
    return jsonify(data)

@app.route('/api/attachments')
def attachments():
    _latency()
    att_file = os.path.join(DATA_DIR, 'attachments.json')
    with open(att_file) as f:
        data = json.load(f)
    return jsonify(data)

@app.route('/api/create_task', methods=['POST'])
def create_task():
    # Simulate some server-side validation and processing
    payload = request.json or {}
    errors = []
    if not payload.get('title'):
        errors.append('title required')
    if not isinstance(payload.get('assignee'), str):
        errors.append('assignee must be a string')
    # simulate latency
    _latency()
    if errors:
        return jsonify({'success': False, 'errors': errors}), 400
    return jsonify({'success': True, 'task_id': 123, 'payload': payload})

if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--port', type=int, default=5000)
    parser.add_argument('--latency', type=int, default=0)
    args = parser.parse_args()
    if args.latency:
        os.environ['DEMO_LATENCY_MS'] = str(args.latency)
    app.run(host='0.0.0.0', port=args.port)
