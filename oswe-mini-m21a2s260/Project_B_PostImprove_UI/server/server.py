from flask import Flask, send_from_directory
import os

app = Flask(__name__, static_folder='../src')

@app.route('/')
def index():
    return send_from_directory(app.static_folder, 'index.html')

@app.route('/<path:p>')
def static_files(p):
    return send_from_directory(app.static_folder, p)

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5002))
    app.run(debug=False, port=port)
