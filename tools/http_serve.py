#!/usr/bin/env python3
"""Minimal fixed-address HTTP server for the dial's firmware-update fetch.

Serves the current directory, logs every request and its headers to access.log,
and binds the explicit LAN address supplied by the operator.

    python3 http_serve.py <bind-address> [port]    # default port: 8899

The dial fetches over plain HTTP with `Host`, `Connection: keep-alive` and
`User-Agent: Aqara Hub/1.0.0`, and requires a `200`.
"""
import argparse
import http.server
import socketserver


class Handler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        with open("access.log", "a") as f:
            f.write(f"GET {self.path} from {self.client_address} headers={dict(self.headers)}\n")
        super().do_GET()

    def log_message(self, fmt, *args):
        with open("access.log", "a") as f:
            f.write("log: " + (fmt % args) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bind_address", help="Explicit local LAN address to bind")
    parser.add_argument("port", type=int, nargs="?", default=8899)
    args = parser.parse_args()

    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer((args.bind_address, args.port), Handler) as httpd:
        httpd.serve_forever()


if __name__ == "__main__":
    main()
