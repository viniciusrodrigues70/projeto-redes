import json
import socket
import struct
import threading
import unittest

from server.connection_manager import ConnectionManager
from server.server import LudoServer

class FakeSocket:
    def __init__(self):
        self.sent = []
        self.closed = False

    def sendall(self, data):
        self.sent.append(data)

    def shutdown(self, _how):
        pass

    def close(self):
        self.closed = True


class ConnectionManagerTests(unittest.TestCase):
    def test_tcp_message_is_json_with_newline(self):
        manager = ConnectionManager()
        connection = FakeSocket()
        manager.add_connection("p1", connection)
        self.assertTrue(manager.send_message("p1", {"type": "ROOM_UPDATE"}))
        self.assertEqual(json.loads(connection.sent[0].decode().strip()), {"type": "ROOM_UPDATE"})

    def test_websocket_message_uses_text_frame(self):
        manager = ConnectionManager()
        connection = FakeSocket()
        manager.add_connection("p1", connection, websocket=True)
        manager.send_message("p1", {"type": "WELCOME"})
        frame = connection.sent[0]
        self.assertEqual(frame[0], 0x81)
        self.assertEqual(frame[1] & 0x7F, len(frame) - 2)
        self.assertEqual(json.loads(frame[2:].decode()), {"type": "WELCOME"})

    def test_broadcast_sends_to_each_connected_player(self):
        manager = ConnectionManager()
        first = FakeSocket()
        second = FakeSocket()
        manager.add_connection("p1", first)
        manager.add_connection("p2", second)
        manager.broadcast(["p1", "p2"], {"type": "ROOM_UPDATE"})
        self.assertEqual(len(first.sent), 1)
        self.assertEqual(len(second.sent), 1)

    def test_remove_closes_connection_and_unknown_player_returns_false(self):
        manager = ConnectionManager()
        connection = FakeSocket()
        manager.add_connection("p1", connection)
        manager.remove_connection("p1")
        self.assertTrue(connection.closed)
        self.assertFalse(manager.send_message("missing", {"type": "ERROR"}))


class WebSocketServerTests(unittest.TestCase):
    @staticmethod
    def read_frame(stream):
        first, second = stream.read(2)
        length = second & 0x7F
        if length == 126:
            length = struct.unpack("!H", stream.read(2))[0]
        elif length == 127:
            length = struct.unpack("!Q", stream.read(8))[0]
        return first & 0x0F, stream.read(length)

    @staticmethod
    def make_client_frame(payload, opcode=1):
        mask = b"abcd"
        length = len(payload)
        if length < 126:
            header = bytes((0x80 | opcode, 0x80 | length))
        else:
            header = bytes((0x80 | opcode, 0x80 | 126)) + struct.pack("!H", length)
        masked = bytes(value ^ mask[index % 4] for index, value in enumerate(payload))
        return header + mask + masked

    def test_server_accepts_browser_handshake_and_room_message(self):
        server = LudoServer()
        server.running = True
        server_socket, client_socket = socket.socketpair()
        thread = threading.Thread(
            target=server._handle_client,
            args=(server_socket, ("local", 0)),
            daemon=True,
        )
        thread.start()

        client_socket.sendall(
            b"GET / HTTP/1.1\r\n"
            b"Host: localhost:5000\r\n"
            b"Upgrade: websocket\r\n"
            b"Connection: Upgrade\r\n"
            b"Sec-WebSocket-Version: 13\r\n"
            b"Sec-WebSocket-Key: dGhlIHNhbXBsZSBub25jZQ==\r\n\r\n"
        )
        stream = client_socket.makefile("rb")
        response = bytearray()
        while not response.endswith(b"\r\n\r\n"):
            response.extend(stream.read(1))
        self.assertIn(b"101 Switching Protocols", response)
        self.assertIn(b"s3pPLMBiTxaQ9kYGzzhZRbK+xOo=", response)

        opcode, welcome_bytes = self.read_frame(stream)
        self.assertEqual(opcode, 1)
        self.assertEqual(json.loads(welcome_bytes)["type"], "WELCOME")

        request = json.dumps({"type": "CREATE_ROOM", "player_name": "Ana"}).encode()
        client_socket.sendall(self.make_client_frame(request))
        opcode, room_bytes = self.read_frame(stream)
        self.assertEqual(opcode, 1)
        room_message = json.loads(room_bytes)
        self.assertEqual(room_message["type"], "ROOM_UPDATE")
        self.assertEqual(room_message["room"]["player_count"], 1)

        client_socket.sendall(self.make_client_frame(b"", opcode=8))
        client_socket.close()
        thread.join(timeout=2)
        self.assertFalse(thread.is_alive())


if __name__ == "__main__":
    unittest.main()
