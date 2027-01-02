import socket
import threading

import pytest

from pytest_mock_resources import PostgresConfig
from pytest_mock_resources.container import ContainerCheckFailed


def serve(reply):
    server = socket.socket()
    server.bind(("127.0.0.1", 0))
    server.listen(1)

    def run():
        conn, _ = server.accept()
        with conn:
            conn.recv(8)
            if reply:
                conn.sendall(reply)
        server.close()

    threading.Thread(target=run, daemon=True).start()
    return server.getsockname()[1]


@pytest.mark.parametrize("reply", [b"S", b"N"])
def test_check_passes_when_postgres_answers(reply):
    port = serve(reply)

    PostgresConfig(host="127.0.0.1", port=port).resolve().check_fn()


def test_check_fails_when_the_port_accepts_but_nothing_answers():
    """Docker's port proxy accepts connections even before the server is listening."""
    port = serve(b"")

    with pytest.raises(ContainerCheckFailed):
        PostgresConfig(host="127.0.0.1", port=port).resolve().check_fn()


def test_check_fails_when_nothing_is_listening():
    server = socket.socket()
    server.bind(("127.0.0.1", 0))
    port = server.getsockname()[1]
    server.close()

    with pytest.raises(ContainerCheckFailed):
        PostgresConfig(host="127.0.0.1", port=port).resolve().check_fn()
