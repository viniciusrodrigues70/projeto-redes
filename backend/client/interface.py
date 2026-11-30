class GameInterface:
    def render(self, message):
        if not message:
            return
        print(f"\n[Servidor]: {message}")

    def get_user_input(self) -> dict | str:
        comando = input("\nComando (rolar / mover <peca> / sair): ").strip().lower()

        if comando == "sair":
            return "QUIT"

        if comando == "rolar":
            return {"action": "roll_dice"}

        if comando.startswith("mover "):
            peca = comando.split(" ", 1)[1]
            return {"action": "move", "piece": peca}

        return {"action": "raw", "data": comando}