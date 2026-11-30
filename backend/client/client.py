import threading
from client.connection import ClientConnection
from client.interface import GameInterface
from protocol.message_handler import MessageHandler


class LudoClient:
    def __init__(self, host="127.0.0.1", port=5000):
        self.connection = ClientConnection(host, port)
        self.interface = GameInterface()
        self.message_handler = MessageHandler()
        self.running = False

    def start(self):
        self.connection.connect()
        self.running = True

        # Thread dedicada para ouvir o servidor sem travar a interface
        threading.Thread(target=self._listen_server, daemon=True).start()
        self._input_loop()

    def _listen_server(self):
        buffer = ""
        try:
            while self.running:
                data = self.connection.receive()
                if not data:
                    break

                # Acumula pacotes até encontrar o delimitador '\n' exigido pelo servidor
                buffer += data
                while "\n" in buffer:
                    line, buffer = buffer.split("\n", 1)
                    if line.strip():
                        message, _ = self.message_handler.decode(line)
                        self.interface.render(message)
        except OSError:
            pass
        finally:
            self.stop()

    def _input_loop(self):
        try:
            while self.running:
                action = self.interface.get_user_input()
                if action == "QUIT":
                    break
                payload = self.message_handler.encode(action)
                self.connection.send(payload + "\n")
        finally:
            self.stop()

    def stop(self):
        if self.running:
            self.running = False
            self.connection.close()


if __name__ == "__main__":
    LudoClient().start()