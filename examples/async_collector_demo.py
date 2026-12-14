"""Serve synthetic JSON locally and run the collector against it."""

import asyncio
import json
from dataclasses import asdict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread

from ai_engineering.collector import collect


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/missing":
            self.send_error(404)
            return
        body = json.dumps({"record": self.path.removeprefix("/")}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        pass


def main():
    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
        thread = Thread(target=server.serve_forever)
        thread.start()
        try:
            base = f"http://127.0.0.1:{server.server_port}"
            results = asyncio.run(collect([base + path for path in ("/one", "/missing", "/two")]))
            print(json.dumps([asdict(result) for result in results], indent=2))
        finally:
            server.shutdown()
            thread.join()


if __name__ == "__main__":
    main()
