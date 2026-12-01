from protocol.message_types import CREATE_ROOM, JOIN_ROOM, MOVE_PIECE, ROLL_DICE, START_GAME


class GameInterface:
    """Interface simples de terminal para usar o servidor."""

    def render(self, message):
        if not message:
            return
        print(f"\n[Servidor]: {message}")

    def get_user_input(self) -> dict | str:
        name = input("Seu nome: ").strip() or "Jogador"
        print("Comandos: criar, entrar CODIGO, iniciar, rolar, mover NUMERO, sair")

        while True:
            command = input("\nComando: ").strip()
            lowered = command.lower()

            if lowered == "sair":
                return "QUIT"
            if lowered == "criar":
                return {"type": CREATE_ROOM, "player_name": name}
            if lowered.startswith("entrar "):
                return {
                    "type": JOIN_ROOM,
                    "room_code": command.split(maxsplit=1)[1],
                    "player_name": name,
                }
            if lowered == "iniciar":
                return {"type": START_GAME}
            if lowered == "rolar":
                return {"type": ROLL_DICE}
            if lowered.startswith("mover "):
                try:
                    piece_id = int(command.split(maxsplit=1)[1])
                except ValueError:
                    print("Digite o número da peça de 0 a 3.")
                    continue
                return {"type": MOVE_PIECE, "piece_id": piece_id}

            print("Comando inválido. Tente novamente.")
