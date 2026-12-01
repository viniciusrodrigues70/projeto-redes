import random


class Dice:
    """Representa o dado de 6 faces do Ludo e o controle de rolagens consecutivas."""

    def __init__(self, seed: int | None = None):
        self._rng = random.Random(seed)
        self.last_value: int | None = None
        self.consecutive_sixes: int = 0

    def roll(self) -> int:
        """Rola o dado (1 a 6) e atualiza a contagem de 6 seguidos."""
        value = self._rng.randint(1, 6)
        self.last_value = value

        if value == 6:
            self.consecutive_sixes += 1
        else:
            self.consecutive_sixes = 0

        return value

    def reset_turn(self) -> None:
        """Reinicia o estado do dado ao passar o turno para o próximo jogador."""
        self.last_value = None
        self.consecutive_sixes = 0

    def is_triple_six(self) -> bool:
        """Verifica se o jogador tirou 6 três vezes seguidas."""
        return self.consecutive_sixes >= 3

    def to_dict(self) -> dict:
        return {
            "last_value": self.last_value,
            "consecutive_sixes": self.consecutive_sixes,
        }