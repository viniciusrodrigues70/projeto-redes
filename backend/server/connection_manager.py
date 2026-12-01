import json
import socket
import struct
import threading


class ConnectionManager:
    def __init__(self):
        self.connections = {}
        self.websocket_players = set()
        self.send_locks = {}
        self.lock = threading.Lock()

    def add_connection(self, player_id, connection, websocket=False):
        with self.lock:
            self.connections[player_id] = connection
            self.send_locks[player_id] = threading.Lock()
            if websocket:
                self.websocket_players.add(player_id)

    def remove_connection(self, player_id):
        with self.lock:
            connection = self.connections.pop(player_id, None)
            send_lock = self.send_locks.pop(player_id, None)
            self.websocket_players.discard(player_id)

        if connection is not None:
            try:
                connection.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass
            connection.close()

    def send_message(self, player_id, message):
        with self.lock:
            connection = self.connections.get(player_id)
            send_lock = self.send_locks.get(player_id)
            websocket = player_id in self.websocket_players

        if connection is None:
            return False

        try:
            data = json.dumps(message, ensure_ascii=False).encode("utf-8")
            if not websocket:
                data += b"\n"
            else:
                data = self._websocket_frame(data)
            with send_lock:
                connection.sendall(data)
            return True
        except (OSError, TypeError, ValueError):
            self.remove_connection(player_id)
            return False

    def broadcast(self, player_ids, message):
        for player_id in list(player_ids):
            self.send_message(player_id, message)

    def get_player_ids(self):
        with self.lock:
            return list(self.connections)

    def send_control_frame(self, player_id, opcode, payload=b""):
        with self.lock:
            connection = self.connections.get(player_id)
            send_lock = self.send_locks.get(player_id)
        if connection is None or send_lock is None:
            return False
        try:
            with send_lock:
                connection.sendall(self._websocket_frame(payload, opcode))
            return True
        except OSError:
            self.remove_connection(player_id)
            return False

    @staticmethod
    def _websocket_frame(payload, opcode=1):
        """Enquadra uma mensagem curta para enviá-la por WebSocket."""
        length = len(payload)
        if length < 126:
            header = bytes((0x80 | opcode, length))
        elif length <= 65535:
            header = bytes((0x80 | opcode, 126)) + struct.pack("!H", length)
        else:
            header = bytes((0x80 | opcode, 127)) + struct.pack("!Q", length)
        return header + payload
