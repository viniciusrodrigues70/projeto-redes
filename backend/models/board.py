from models.piece import Piece


class Board:
    """Gerencia o tabuleiro de 52 casas, casas seguras, retas finais e capturas."""

    TRACK_SIZE = 52

    # Índice inicial na trilha principal (0..51) para cada cor (sentido horário)
    START_OFFSETS: dict[str, int] = {
        "red": 0,
        "green": 13,
        "yellow": 26,
        "blue": 39,
    }

    # Casas seguras onde peças adversárias não podem ser capturadas
    # (4 casas de saída + 4 casas estrela padrão do Ludo)
    SAFE_SQUARES: set[int] = {0, 8, 13, 21, 26, 34, 39, 47}

    def get_global_position(self, piece: Piece) -> int | None:
        """
        Converte os passos relativos de uma peça na trilha principal para a
        posição global (0..51). Retorna None se estiver na base, reta final ou centro.
        """
        if not piece.is_on_main_track:
            return None

        offset = self.START_OFFSETS[piece.color]
        return (offset + piece.steps) % self.TRACK_SIZE

    def is_safe_square(self, global_pos: int | None) -> bool:
        """Indica se a posição global é uma casa segura."""
        if global_pos is None:
            return True
        return global_pos in self.SAFE_SQUARES

    def get_pieces_at(self, global_pos: int, all_pieces: list[Piece]) -> list[Piece]:
        """Retorna todas as peças atualmente sobre uma casa global."""
        return [
            p for p in all_pieces
            if p.is_on_main_track and self.get_global_position(p) == global_pos
        ]

    def check_captures(self, moved_piece: Piece, all_pieces: list[Piece]) -> list[Piece]:
        """
        Verifica se a peça movida capturou peças adversárias na nova posição.
        Retorna a lista de peças capturadas (já enviadas de volta à base).
        """
        global_pos = self.get_global_position(moved_piece)
        if global_pos is None or self.is_safe_square(global_pos):
            return []

        captured: list[Piece] = []
        for other in all_pieces:
            if other.color != moved_piece.color and other.is_on_main_track:
                if self.get_global_position(other) == global_pos:
                    other.send_to_base()
                    captured.append(other)

        return captured

    def to_dict(self) -> dict:
        return {
            "track_size": self.TRACK_SIZE,
            "start_offsets": self.START_OFFSETS,
            "safe_squares": sorted(self.SAFE_SQUARES),
        }