import json
import threading
import urllib.error
import urllib.request

from energia_remota import api
from energia_remota.mercado import Mercado


def _start_server():
    api._mercado = Mercado()
    server = api.ThreadingHTTPServer(("127.0.0.1", 0), api.Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server


def _request(server, method, path, body=None):
    port = server.server_address[1]
    data = None if body is None else json.dumps(body).encode("utf-8")
    request = urllib.request.Request(
        f"http://127.0.0.1:{port}{path}",
        data=data,
        method=method,
        headers={"Content-Type": "application/json"} if data else {},
    )
    with urllib.request.urlopen(request, timeout=3) as response:
        payload = response.read().decode("utf-8")
        return response.status, json.loads(payload)


def test_health_and_version_endpoints():
    server = _start_server()
    try:
        status, health = _request(server, "GET", "/health")
        assert status == 200
        assert health["ok"] is True
        assert health["service"] == "energia-remota"

        status, version = _request(server, "GET", "/version")
        assert status == 200
        assert "version" in version
        assert "instance" in version
    finally:
        server.shutdown()


def test_comando_publicar_y_catalogo():
    server = _start_server()
    try:
        status, created = _request(
            server,
            "POST",
            "/comando",
            {"comando": "publicar;Sol del Valle;Granja Jamundi;solar;500;280"},
        )
        assert status == 200
        assert "OF-" in created["resultado"]

        status, catalogo = _request(server, "GET", "/catalogo")
        assert status == 200
        assert len(catalogo["ofertas"]) == 1
        assert catalogo["ofertas"][0]["planta"] == "Granja Jamundi"
    finally:
        server.shutdown()


def test_comando_invalido_devuelve_400():
    server = _start_server()
    try:
        port = server.server_address[1]
        request = urllib.request.Request(
            f"http://127.0.0.1:{port}/comando",
            data=json.dumps({"comando": "no-existe"}).encode("utf-8"),
            method="POST",
            headers={"Content-Type": "application/json"},
        )
        try:
            urllib.request.urlopen(request, timeout=3)
            assert False, "expected HTTPError"
        except urllib.error.HTTPError as exc:
            assert exc.code == 400
            payload = json.loads(exc.read().decode("utf-8"))
            assert "error" in payload
    finally:
        server.shutdown()
