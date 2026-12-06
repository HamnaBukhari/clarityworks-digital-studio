#!/usr/bin/env python3
"""
Simple HTTP Server for ClarityWorks Website
Run this script to serve the website locally on http://localhost:8000
"""

import http.server
import os
import webbrowser
from pathlib import Path

PORT = 8000

class MyHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        # Custom log format
        print(f"[{self.address_string()}] {format % args}")

def main():
    # Change to the script's directory
    os.chdir(Path(__file__).parent)

    Handler = MyHTTPRequestHandler

    with http.server.ThreadingHTTPServer(("127.0.0.1", PORT), Handler) as httpd:
        url = f"http://localhost:{PORT}"
        print("=" * 60)
        print(f"ClarityWorks Website Server")
        print("=" * 60)
        print(f"Server running at: {url}")
        print(f"Press Ctrl+C to stop the server")
        print("=" * 60)

        # Try to open browser automatically
        try:
            webbrowser.open(url)
        except:
            pass

        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n\nServer stopped.")

if __name__ == "__main__":
    main()
