from flask import Flask, send_from_directory, jsonify, request
from flask_cors import CORS
import os
import sys

app = Flask(__name__, static_folder='../src', static_url_path='')
CORS(app)

@app.route('/')
def index():
    return send_from_directory(app.static_folder, 'index.html')

@app.route('/health')
def health():
    return jsonify({'status': 'ok', 'version': 'post-improvement'})

@app.route('/api/tasks', methods=['POST'])
def create_task():
    task_data = request.json
    # Simulate processing
    return jsonify({
        'id': 'task_' + str(hash(str(task_data))),
        'status': 'created',
        'data': task_data
    }), 201

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5001))
    print(f"Starting Post-Improvement server on http://localhost:{port}")
    print(f"Press Ctrl+C to stop")
    app.run(host='0.0.0.0', port=port, debug=False)
