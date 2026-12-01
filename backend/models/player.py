from models.piece import Piece


class Player:
    """Representa um jogador dentro de uma sala/partida de Ludo."""

    VALID_COLORS = ("red", "green", "yellow", "blue")

    def __init__(self, player_id: str, name: str, color: str):
        if color not in self.VALID_COLORS:
            raise ValueError(f"Cor inválida: {color}. Use uma de {self.VALID_COLORS}.")

        self.id: str = player_id
        self.name: str = name.strip() or f"Jogador {color.capitalize()}"
        self.color: str = color
        self.connected: bool = True
        self.pieces: list[Piece] = [Piece(i, color) for i in range(4)]

    @property
    def has_won(self) -> bool:
        """Retorna True quando todas as 4 peças chegaram ao centro."""
        return all(piece.is_finished for piece in self.pieces)

    @property
    def finished_count(self) -> int:
        return sum(1 for piece in self.pieces if piece.is_finished)

    def get_piece(self, piece_id: int) -> Piece:
        if piece_id < 0 or piece_id >= len(self.pieces):
            raise ValueError(f"Peça inválida: {piece_id}")
        return self.pieces[piece_id]

    def get_movable_pieces(self, dice_value: int) -> list[Piece]:
        """Lista as peças deste jogador que podem se mover com o valor tirado no dado."""
        return [piece for piece in self.pieces if piece.can_move(dice_value)]

    def reset_pieces(self) -> None:
        for piece in self.pieces:
            piece.send_to_base()

    def to_dict(self, board=None) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "color": self.color,
            "connected": self.connected,
            "finished_count": self.finished_count,
            "has_won": self.has_won,
            "pieces": [
                piece.to_dict(board.get_global_position(piece) if board else None)
                for piece in self.pieces
            ],
        }