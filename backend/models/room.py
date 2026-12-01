from models.ludo_game import LudoGame
from models.player import Player


class Room:
    """Gerencia uma sala multiplayer e a partida de Ludo associada."""

    MAX_PLAYERS = 4
    MIN_PLAYERS = 2
    COLOR_ORDER = ("red", "green", "yellow", "blue")

    def __init__(self, room_id: str, name: str, host_id: str, host_name: str):
        self.id: str = room_id
        self.name: str = name.strip() or f"Sala {room_id}"
        self.host_id: str = host_id
        self.players: list[Player] = []
        self.game: LudoGame | None = None

        # Adiciona automaticamente o criador da sala como primeiro jogador
        self.add_player(host_id, host_name)

    @property
    def is_full(self) -> bool:
        return len(self.players) >= self.MAX_PLAYERS

    @property
    def is_empty(self) -> bool:
        return len(self.players) == 0

    @property
    def players_ids(self) -> list[str]:
        return [player.id for player in self.players]

    @property
    def status(self) -> str:
        if self.game is None:
            return "waiting"
        return self.game.status

    def _next_available_color(self) -> str:
        used_colors = {p.color for p in self.players}
        for color in self.COLOR_ORDER:
            if color not in used_colors:
                return color
        raise ValueError("Não há cores disponíveis nesta sala.")

    def get_player(self, player_id: str) -> Player | None:
        for player in self.players:
            if player.id == player_id:
                return player
        return None

    def add_player(self, player_id: str, player_name: str) -> Player:
        """Adiciona um jogador à sala enquanto ela estiver aguardando início."""
        if self.game is not None and self.game.status == "in_progress":
            raise ValueError("A partida já está em andamento.")

        existing = self.get_player(player_id)
        if existing is not None:
            existing.connected = True
            return existing

        if self.is_full:
            raise ValueError("A sala já atingiu o limite máximo de 4 jogadores.")

        color = self._next_available_color()
        player = Player(player_id=player_id, name=player_name, color=color)
        self.players.append(player)
        return player

    def remove_player(self, player_id: str) -> None:
        """
        Remove o jogador se a partida ainda não começou, ou marca como
        desconectado caso a partida esteja em andamento.
        """
        player = self.get_player(player_id)
        if player is None:
            return

        if self.game is None or self.game.status != "in_progress":
            self.players = [p for p in self.players if p.id != player_id]
            if self.host_id == player_id and self.players:
                self.host_id = self.players[0].id
        else:
            player.connected = False

    def start_game(self, requester_id: str, seed: int | None = None) -> LudoGame:
        """Inicia a partida se solicitada pelo host e houver pelo menos 2 jogadores."""
        if requester_id != self.host_id:
            raise PermissionError("Apenas o anfitrião da sala pode iniciar a partida.")

        if len(self.players) < self.MIN_PLAYERS:
            raise ValueError("São necessários pelo menos 2 jogadores para iniciar.")

        if self.game is not None and self.game.status == "in_progress":
            raise ValueError("A partida já foi iniciada.")

        for player in self.players:
            player.reset_pieces()

        self.game = LudoGame(players=self.players, seed=seed)
        return self.game

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "host_id": self.host_id,
            "status": self.status,
            "player_count": len(self.players),
            "max_players": self.MAX_PLAYERS,
            "players": [
                p.to_dict(self.game.board if self.game else None)
                for p in self.players
            ],
            "game": self.game.to_dict() if self.game else None,
        }
