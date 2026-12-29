import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from xml.sax.saxutils import escape

from .soap import WSDL_FILE, handle

MAX_REQUEST = 512 * 1024
ROOT = WSDL_FILE.parent.parent

PAGE = """<!doctype html><meta charset="utf-8"><title>Public Calendar Service</title>
<h1>Public Calendar Service</h1>
<p>Converts dates between the Gregorian, Persian and Islamic calendars
and does working-day arithmetic. SOAP 1.1, no registration.</p>
<ul><li><a href="/calendar?wsdl">Service description (WSDL 1.1)</a></li>
<li><a href="/calendar?wsdl20">Service description (WSDL 2.0)</a></li>
<li><a href="/changes.atom">Change feed</a>: subscribe to hear about new versions</li></ul>
"""


class Handler(BaseHTTPRequestHandler):
    timeout = 30

    def do_GET(self):
        if self.path == "/":
            self.reply(200, PAGE.encode(), "text/html; charset=utf-8")
        elif self.path.lower() == "/calendar?wsdl":
            self.reply(200, self.description("calendar.wsdl"))
        elif self.path.lower() == "/calendar?wsdl20":
            self.reply(200, self.description("calendar-2.0.wsdl"))
        elif self.path == "/changes.atom":
            self.reply(200, (ROOT / "changes.atom").read_bytes(), "application/atom+xml")
        else:
            self.reply(404, b"Not found\n", "text/plain")

    def do_POST(self):
        if self.path != "/calendar":
            return self.reply(404, b"Not found\n", "text/plain")
        try:
            length = int(self.headers["Content-Length"])
        except (TypeError, ValueError):
            length = -1
        if length < 0:
            return self.reply(411, b"Content-Length is required\n", "text/plain")
        if length > MAX_REQUEST:
            self.close_connection = True
            return self.reply(413, b"Request too large\n", "text/plain")
        self.reply(*handle(self.rfile.read(length)))

    def description(self, filename):
        text = (WSDL_FILE.parent / filename).read_text(encoding="utf-8")
        address = escape(self.server.public_url + "/calendar", {'"': "&quot;"})
        return text.replace("SERVICE_ADDRESS", address).encode()

    def reply(self, status, body, content_type="text/xml; charset=utf-8"):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def create_server(host="127.0.0.1", port=8019, public_url=None):
    server = ThreadingHTTPServer((host, port), Handler)
    server.public_url = (public_url or f"http://localhost:{server.server_port}").rstrip("/")
    return server


def main():
    parser = argparse.ArgumentParser(description="Run the calendar service")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8019)
    parser.add_argument("--public-url", help="address to publish in the WSDL")
    args = parser.parse_args()

    server = create_server(args.host, args.port, args.public_url)
    print(f"WSDL: {server.public_url}/calendar?wsdl   (Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
