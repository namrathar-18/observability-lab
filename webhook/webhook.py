import json
from http.server import BaseHTTPRequestHandler, HTTPServer


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        body = json.loads(self.rfile.read(length) or "{}")
        print("=" * 60, flush=True)
        print("ALERT NOTIFICATION RECEIVED", flush=True)
        print("Status:", body.get("status"), flush=True)
        for a in body.get("alerts", []):
            print(" -", a["status"].upper(), "|", a["labels"].get("alertname"),
                  "| severity:", a["labels"].get("severity"),
                  "|", a["annotations"].get("summary"), flush=True)
        self.send_response(200)
        self.end_headers()

    def log_message(self, *args):
        pass


print("Webhook receiver listening on :5001", flush=True)
HTTPServer(("0.0.0.0", 5001), Handler).serve_forever()
