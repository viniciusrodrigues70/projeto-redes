import socket

class ClientConnection:
    def __init__(self, host, port):
        self.host = host
        self.port = port
        self.socket = None

    def connect(self):
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.socket.connect((self.host, self.port))

    def send(self, message: str):
        if self.socket:
            # sendall garante o envio completo do pacote na rede
            self.socket.sendall(message.encode("utf-8"))

    def receive(self) -> str:
        if not self.socket:
            return ""
        try:
            data = self.socket.recv(4096)
            return data.decode("utf-8") if data else ""
        except (OSError, UnicodeDecodeError):
            return ""

    def close(self):
        if self.socket:
            try:
                self.socket.close()
            except OSError:
                pass
            self.socket = None