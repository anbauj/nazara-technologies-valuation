"""
Lightweight HTTP Server for Nazara Technologies Valuation Dashboard.
Serves the interactive web interface, reports, and Excel financial model.
"""

import http.server
import socketserver
import os
import webbrowser

PORT = 8080
DIRECTORY = os.path.dirname(os.path.abspath(__file__))


class CustomHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DIRECTORY, **kwargs)


def start_server():
    os.chdir(DIRECTORY)
    with socketserver.TCPServer(("", PORT), CustomHandler) as httpd:
        url = f"http://localhost:{PORT}"
        print("=" * 75)
        print(f"[*] Nazara Technologies Valuation Web Portal running at:")
        print(f"    -> {url}")
        print("=" * 75)
        print("Press Ctrl+C to stop the local HTTP server.")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nShutting down server.")


if __name__ == "__main__":
    start_server()
