class Piece:
    """Representa uma das 4 peças de um jogador no Ludo."""

    BASE_POSITION = -1
    MAIN_TRACK_STEPS = 51     # Passos antes de entrar na reta final (0 a 50 = 51 casas)
    HOME_STRETCH_END = 56     # Última casa da reta final antes do centro
    GOAL_POSITION = 57        # Centro do tabuleiro (peça concluída)

    def __init__(self, piece_id: int, color: str):
        if piece_id not in (0, 1, 2, 3):
            raise ValueError("piece_id deve ser entre 0 e 3.")

        self.id: int = piece_id
        self.color: str = color
        # -1 = na base | 0..50 = trilha principal | 51..56 = reta final | 57 = concluída
        self.steps: int = self.BASE_POSITION

    @property
    def is_in_base(self) -> bool:
        return self.steps == self.BASE_POSITION

    @property
    def is_finished(self) -> bool:
        return self.steps == self.GOAL_POSITION

    @property
    def is_in_home_stretch(self) -> bool:
        return self.MAIN_TRACK_STEPS <= self.steps < self.GOAL_POSITION

    @property
    def is_on_main_track(self) -> bool:
        return 0 <= self.steps < self.MAIN_TRACK_STEPS

    def can_move(self, dice_value: int) -> bool:
        """Verifica se a peça pode realizar um movimento válido com o valor do dado."""
        if dice_value < 1 or dice_value > 6 or self.is_finished:
            return False

        if self.is_in_base:
            return dice_value == 6

        return (self.steps + dice_value) <= self.GOAL_POSITION

    def move(self, dice_value: int) -> int:
        """Executa o movimento da peça e retorna a nova quantidade de passos."""
        if not self.can_move(dice_value):
            raise ValueError(
                f"Movimento inválido para a peça {self.id} ({self.color}) com dado {dice_value}."
            )

        if self.is_in_base:
            self.steps = 0
        else:
            self.steps += dice_value

        return self.steps

    def send_to_base(self) -> None:
        """Retorna a peça para a base inicial após ser capturada."""
        self.steps = self.BASE_POSITION

    def to_dict(self, board_position: int | None = None) -> dict:
        return {
            "id": self.id,
            "color": self.color,
            "steps": self.steps,
            "board_position": board_position,
            "in_base": self.is_in_base,
            "in_home_stretch": self.is_in_home_stretch,
            "finished": self.is_finished,
        }