#!/usr/bin/env python3
"""Minimal fixed-address HTTP server for the dial's firmware-update fetch.

Serves the current directory, logs every request and its headers to access.log,
and binds one explicit LAN address so the URL handed to the device is stable.

    python3 http_serve.py            # edit the bind address below first

The dial fetches over plain HTTP with `Host`, `Connection: keep-alive` and
`User-Agent: Aqara Hub/1.0.0`, and requires a `200`.
"""
import http.server
import socketserver

BIND = ("192.168.70.6", 8899)


class Handler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        with open("access.log", "a") as f:
            f.write(f"GET {self.path} from {self.client_address} headers={dict(self.headers)}\n")
        super().do_GET()

    def log_message(self, fmt, *args):
        with open("access.log", "a") as f:
            f.write("log: " + (fmt % args) + "\n")


socketserver.TCPServer.allow_reuse_address = True
with socketserver.TCPServer(BIND, Handler) as httpd:
    httpd.serve_forever()
