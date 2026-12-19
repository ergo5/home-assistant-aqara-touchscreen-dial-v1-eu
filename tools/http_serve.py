#!/usr/bin/env python3
"""Minimal fixed-address HTTP server for the dial's firmware-update fetch.

Serves the current directory, logs every request and its headers to access.log,
and binds the explicit LAN address supplied by the operator.

    python3 http_serve.py <bind-address> [port]    # default port: 8899

The dial fetches over plain HTTP with `Host`, `Connection: keep-alive` and
`User-Agent: Aqara Hub/1.0.0`, and requires a `200`.
"""
import argparse
from datetime import datetime, timezone
import http.server
import socketserver


def timestamp():
    return datetime.now(timezone.utc).isoformat()


def append_log(message):
    with open("access.log", "a", encoding="utf-8") as log:
        log.write(f"{timestamp()} {message}\n")


class Handler(http.server.SimpleHTTPRequestHandler):
    request_count = 0

    def do_GET(self):
        type(self).request_count += 1
        append_log(
            f"request #{type(self).request_count} GET {self.path} "
            f"from {self.client_address} headers={dict(self.headers)}"
        )
        super().do_GET()

    def copyfile(self, source, outputfile):
        sent = 0
        try:
            while chunk := source.read(64 * 1024):
                outputfile.write(chunk)
                sent += len(chunk)
        finally:
            append_log(f"response body path={self.path} bytes_sent={sent}")
        return sent

    def log_message(self, fmt, *args):
        append_log("response: " + (fmt % args))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bind_address", help="Explicit local LAN address to bind")
    parser.add_argument("port", type=int, nargs="?", default=8899)
    args = parser.parse_args()

    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer((args.bind_address, args.port), Handler) as httpd:
        append_log(f"server ready on {args.bind_address}:{args.port}")
        httpd.serve_forever()


if __name__ == "__main__":
    main()
