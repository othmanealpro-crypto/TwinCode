from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
from functools import partial
import threading

from twincode.app import _Handler


def _serveur(tmp_path):
    (tmp_path / "app.html").write_text("<p>ok</p>")
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), partial(_Handler, directory=str(tmp_path)))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


def _get(port, host, path="/app.html", method="GET"):
    c = HTTPConnection("127.0.0.1", port, timeout=5)
    c.request(method, path, headers={"Host": host, "X-TwinCode": "1"})
    r = c.getresponse()
    r.read()
    return r.status


def test_host_local_accepte(tmp_path):
    httpd = _serveur(tmp_path)
    port = httpd.server_address[1]
    try:
        assert _get(port, f"127.0.0.1:{port}") == 200
        assert _get(port, f"localhost:{port}") == 200
    finally:
        httpd.shutdown()


def test_dns_rebinding_refuse(tmp_path):
    httpd = _serveur(tmp_path)
    port = httpd.server_address[1]
    try:
        assert _get(port, f"evil.example:{port}") == 403
        assert _get(port, "127.0.0.1.evil.example") == 403
        assert _get(port, f"evil.example:{port}", "/api/improve", "POST") == 403
    finally:
        httpd.shutdown()
