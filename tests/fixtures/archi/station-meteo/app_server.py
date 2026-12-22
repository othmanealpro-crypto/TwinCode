from http.server import BaseHTTPRequestHandler, HTTPServer

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path.startswith("/api/releve"):
            return self.send_response(200)
        if self.path == "/api/capteurs":
            return self.send_response(200)

    def do_POST(self):
        if self.path == "/api/mesure":
            return self.send_response(200)

HTTPServer(("", 8000), H).serve_forever()
