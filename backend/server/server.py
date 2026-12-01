import base64
import hashlib
import socket
import threading
import uuid

from protocol.message_handler import MessageHandler
from protocol.message_types import WELCOME
from server.connection_manager import ConnectionManager
from server.game_manager import GameManager


class LudoServer:
    """Servidor TCP que aceita clientes simples e navegadores por WebSocket."""

    WEBSOCKET_GUID = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"

    def __init__(self, host="0.0.0.0", port=5000):
        self.host = host
        self.port = port
        self.socket = None
        self.running = False
        self.connection_manager = ConnectionManager()
        self.game_manager = GameManager(self.connection_manager)
        self.message_handler = MessageHandler()

    def start(self):
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.socket.bind((self.host, self.port))
        self.socket.listen()
        self.running = True
        print(f"Servidor iniciado em {self.host}:{self.port}")

        try:
            while self.running:
                connection, address = self.socket.accept()
                thread = threading.Thread(
                    target=self._handle_client,
                    args=(connection, address),
                    daemon=True,
                )
                thread.start()
        except OSError:
            if self.running:
                raise
        finally:
            self.stop()

    def stop(self):
        self.running = False
        if self.socket is not None:
            try:
                self.socket.close()
            except OSError:
                pass
        for player_id in self.connection_manager.get_player_ids():
            self.game_manager.remove_player(player_id)
            self.connection_manager.remove_connection(player_id)

    def _handle_client(self, connection, address):
        player_id = str(uuid.uuid4())
        buffer = bytearray()
        try:
            first_data = connection.recv(4096)
            if not first_data:
                return
            buffer.extend(first_data)
            is_websocket = buffer.startswith(b"GET ")
            self.connection_manager.add_connection(
                player_id, connection, websocket=is_websocket
            )

            if is_websocket:
                if not self._start_websocket(connection, buffer):
                    return
                self.connection_manager.send_message(
                    player_id, {"type": WELCOME, "player_id": player_id}
                )
                self._handle_websocket(player_id, connection, buffer)
            else:
                self.connection_manager.send_message(
                    player_id, {"type": WELCOME, "player_id": player_id}
                )
                self._handle_tcp(player_id, connection, buffer)
        except (OSError, UnicodeDecodeError):
            pass
        finally:
            self.game_manager.remove_player(player_id)
            self.connection_manager.remove_connection(player_id)
            print(f"Jogador desconectado: {address}")

    def _handle_tcp(self, player_id, connection, buffer):
        while self.running:
            while b"\n" in buffer:
                line, _, remainder = buffer.partition(b"\n")
                buffer[:] = remainder
                if line.strip():
                    self._process_message(player_id, line.decode("utf-8"))

            data = connection.recv(4096)
            if not data:
                break
            buffer.extend(data)

    def _start_websocket(self, connection, buffer):
        while b"\r\n\r\n" not in buffer:
            data = connection.recv(4096)
            if not data:
                return False
            buffer.extend(data)

        header_bytes, _, remaining = buffer.partition(b"\r\n\r\n")
        buffer[:] = remaining
        headers = {}
        for line in header_bytes.decode("utf-8").split("\r\n")[1:]:
            if ":" in line:
                name, value = line.split(":", 1)
                headers[name.strip().lower()] = value.strip()

        client_key = headers.get("sec-websocket-key")
        if not client_key or headers.get("upgrade", "").lower() != "websocket":
            return False

        accept_key = base64.b64encode(
            hashlib.sha1((client_key + self.WEBSOCKET_GUID).encode("ascii")).digest()
        ).decode("ascii")
        response = (
            "HTTP/1.1 101 Switching Protocols\r\n"
            "Upgrade: websocket\r\n"
            "Connection: Upgrade\r\n"
            f"Sec-WebSocket-Accept: {accept_key}\r\n\r\n"
        )
        connection.sendall(response.encode("ascii"))
        return True

    def _handle_websocket(self, player_id, connection, buffer):
        while self.running:
            first = self._receive_exact(connection, buffer, 2)
            if first is None:
                break
            opcode = first[0] & 0x0F
            masked = first[1] & 0x80
            length = first[1] & 0x7F

            if length == 126:
                extended = self._receive_exact(connection, buffer, 2)
                if extended is None:
                    break
                length = int.from_bytes(extended, "big")
            elif length == 127:
                extended = self._receive_exact(connection, buffer, 8)
                if extended is None:
                    break
                length = int.from_bytes(extended, "big")

            mask = self._receive_exact(connection, buffer, 4) if masked else None
            payload = self._receive_exact(connection, buffer, length)
            if payload is None:
                break

            if mask:
                payload = bytes(value ^ mask[index % 4] for index, value in enumerate(payload))

            if opcode == 8:
                break
            if opcode == 9:
                self.connection_manager.send_control_frame(player_id, 10, payload)
                continue
            if opcode == 1:
                self._process_message(player_id, payload.decode("utf-8"))

    @staticmethod
    def _receive_exact(connection, buffer, size):
        while len(buffer) < size:
            data = connection.recv(max(4096, size - len(buffer)))
            if not data:
                return None
            buffer.extend(data)
        result = bytes(buffer[:size])
        del buffer[:size]
        return result

    def _process_message(self, player_id, raw_message):
        message, error = self.message_handler.decode(raw_message)
        if error is not None:
            self.connection_manager.send_message(player_id, error)
            return

        response = self.game_manager.handle_message(player_id, message)
        if response is not None:
            self.connection_manager.send_message(player_id, response)


if __name__ == "__main__":
    LudoServer().start()