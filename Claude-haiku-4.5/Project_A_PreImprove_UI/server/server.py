#!/usr/bin/env python3
"""
Simple static file server for serving HTML/CSS/JS
"""

import http.server
import socketserver
import os
import sys

class MyHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, directory=None, **kwargs):
        super().__init__(*args, directory=directory, **kwargs)
    
    def end_headers(self):
        # Add CORS headers for testing
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.send_header('Cache-Control', 'no-store, no-cache, must-revalidate')
        super().end_headers()
    
    def log_message(self, format, *args):
        print("[SERVER] %s" % (format % args))

def run_server(port=8000, directory=None):
    if directory is None:
        directory = os.getcwd()
    
    print(f"[SERVER] Starting server on port {port}")
    print(f"[SERVER] Serving files from: {directory}")
    
    os.chdir(directory)
    
    handler = lambda *args, **kwargs: MyHandler(*args, directory=directory, **kwargs)
    
    with socketserver.TCPServer(("", port), handler) as httpd:
        print(f"[SERVER] Server running at http://localhost:{port}/")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n[SERVER] Shutting down...")
            httpd.shutdown()

if __name__ == '__main__':
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    directory = sys.argv[2] if len(sys.argv) > 2 else None
    run_server(port, directory)
