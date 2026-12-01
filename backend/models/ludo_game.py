from models.board import Board
from models.dice import Dice
from models.player import Player


class LudoGame:
    """Controla toda a lógica e máquina de estados de uma partida de Ludo."""

    def __init__(self, players: list[Player], seed: int | None = None):
        if len(players) < 2 or len(players) > 4:
            raise ValueError("Uma partida de Ludo requer entre 2 e 4 jogadores.")

        self.board: Board = Board()
        self.dice: Dice = Dice(seed=seed)
        self.players: list[Player] = players
        self.current_turn_index: int = 0
        self.status: str = "in_progress"  # "in_progress" | "finished"
        self.winner: Player | None = None
        self.awaiting_move: bool = False
        self.last_event: str = "Partida iniciada."

    @property
    def current_player(self) -> Player:
        return self.players[self.current_turn_index]

    @property
    def all_pieces(self) -> list:
        pieces = []
        for player in self.players:
            pieces.extend(player.pieces)
        return pieces

    def _next_turn(self) -> None:
        """Avança o turno para o próximo jogador ativo e reinicia o dado."""
        self.dice.reset_turn()
        self.awaiting_move = False
        for _ in self.players:
            self.current_turn_index = (self.current_turn_index + 1) % len(self.players)
            if self.current_player.connected:
                break

    def roll_dice(self, player_id: str) -> dict:
        """
        Executa a rolagem do dado para o jogador da vez.
        Retorna um dicionário com o resultado e os movimentos possíveis.
        """
        if self.status != "in_progress":
            raise ValueError("A partida já foi encerrada.")

        player = self.current_player
        if player.id != player_id:
            raise PermissionError("Não é o seu turno para rolar o dado.")

        if self.awaiting_move:
            raise ValueError("Você já rolou o dado; escolha uma peça para mover.")

        value = self.dice.roll()

        # Regra dos 3 seis seguidos: perde a vez imediatamente
        if self.dice.is_triple_six():
            self.last_event = f"{player.name} tirou 6 três vezes seguidas e perdeu a vez!"
            self._next_turn()
            return {
                "dice_value": value,
                "triple_six": True,
                "movable_pieces": [],
                "turn_passed": True,
                "message": self.last_event,
            }

        movable = player.get_movable_pieces(value)
        if not movable:
            self.last_event = f"{player.name} tirou {value}, mas não possui jogadas válidas."
            self._next_turn()
            return {
                "dice_value": value,
                "triple_six": False,
                "movable_pieces": [],
                "turn_passed": True,
                "message": self.last_event,
            }

        self.awaiting_move = True
        self.last_event = f"{player.name} tirou {value}."
        return {
            "dice_value": value,
            "triple_six": False,
            "movable_pieces": [p.id for p in movable],
            "turn_passed": False,
            "message": self.last_event,
        }

    def move_piece(self, player_id: str, piece_id: int) -> dict:
        """
        Move uma peça do jogador da vez utilizando o valor atual do dado.
        Aplica regras de captura, chegada ao centro e turno extra.
        """
        if self.status != "in_progress":
            raise ValueError("A partida já foi encerrada.")

        player = self.current_player
        if player.id != player_id:
            raise PermissionError("Não é o seu turno.")

        if not self.awaiting_move or self.dice.last_value is None:
            raise ValueError("Role o dado antes de mover uma peça.")

        dice_value = self.dice.last_value
        piece = player.get_piece(piece_id)

        if not piece.can_move(dice_value):
            raise ValueError("Esta peça não pode ser movida com o valor atual do dado.")

        piece.move(dice_value)
        captured_pieces = self.board.check_captures(piece, self.all_pieces)

        # Verifica vitória
        if player.has_won:
            self.status = "finished"
            self.winner = player
            self.awaiting_move = False
            self.last_event = f"{player.name} venceu a partida!"
            return {
                "moved_piece": piece.id,
                "captured": [
                    {"color": p.color, "piece_id": p.id} for p in captured_pieces
                ],
                "extra_turn": False,
                "winner": player.id,
                "message": self.last_event,
            }

        # Ganha turno extra se tirou 6, capturou adversário ou levou peça ao centro
        extra_turn = (
            dice_value == 6
            or len(captured_pieces) > 0
            or piece.is_finished
        )

        if extra_turn:
            self.awaiting_move = False
            self.dice.last_value = None
            motivos = []
            if dice_value == 6:
                motivos.append("tirou 6")
            if captured_pieces:
                motivos.append("capturou peça adversária")
            if piece.is_finished:
                motivos.append("chegou ao centro")
            self.last_event = f"{player.name} ganhou turno extra ({', '.join(motivos)})!"
        else:
            self.last_event = f"{player.name} moveu a peça {piece.id + 1}."
            self._next_turn()

        return {
            "moved_piece": piece.id,
            "captured": [
                {"color": p.color, "piece_id": p.id} for p in captured_pieces
            ],
            "extra_turn": extra_turn,
            "winner": None,
            "message": self.last_event,
        }

    def to_dict(self) -> dict:
        return {
            "status": self.status,
            "current_turn": self.current_player.id,
            "current_color": self.current_player.color,
            "awaiting_move": self.awaiting_move,
            "last_event": self.last_event,
            "winner": self.winner.id if self.winner else None,
            "dice": self.dice.to_dict(),
            "board": self.board.to_dict(),
            "players": [player.to_dict(self.board) for player in self.players],
        }
