import unittest

from models.ludo_game import LudoGame
from models.piece import Piece
from models.player import Player


class FixedRoller:
    def __init__(self, values):
        self.values = iter(values)

    def randint(self, _minimum, _maximum):
        return next(self.values)


class PieceTests(unittest.TestCase):
    def test_piece_leaves_base_only_on_six(self):
        piece = Piece(0, "red")
        self.assertFalse(piece.can_move(5))
        self.assertTrue(piece.can_move(6))
        self.assertEqual(piece.move(6), 0)

    def test_piece_needs_exact_roll_to_finish(self):
        piece = Piece(0, "red")
        piece.steps = Piece.GOAL_POSITION - 1
        self.assertTrue(piece.can_move(1))
        self.assertFalse(piece.can_move(2))
        self.assertTrue(piece.move(1) == Piece.GOAL_POSITION)
        self.assertTrue(piece.is_finished)


class GameTests(unittest.TestCase):
    def make_game(self, rolls):
        players = [Player("red-player", "Vermelho", "red"), Player("green-player", "Verde", "green")]
        game = LudoGame(players, seed=1)
        game.dice._rng = FixedRoller(rolls)
        return game, players

    def test_six_leaves_base_and_gives_an_extra_turn(self):
        game, players = self.make_game([6])
        result = game.roll_dice(players[0].id)
        self.assertEqual(result["movable_pieces"], [0, 1, 2, 3])
        move = game.move_piece(players[0].id, 0)
        self.assertTrue(move["extra_turn"])
        self.assertEqual(players[0].pieces[0].steps, 0)
        self.assertEqual(game.current_player.id, players[0].id)

    def test_normal_move_passes_turn(self):
        game, players = self.make_game([6, 2])
        game.roll_dice(players[0].id)
        game.move_piece(players[0].id, 0)
        game.roll_dice(players[0].id)
        result = game.move_piece(players[0].id, 0)
        self.assertFalse(result["extra_turn"])
        self.assertEqual(players[0].pieces[0].steps, 2)
        self.assertEqual(game.current_player.id, players[1].id)

    def test_three_sixes_end_the_turn(self):
        game, players = self.make_game([6, 6, 6])
        game.roll_dice(players[0].id)
        game.move_piece(players[0].id, 0)
        game.roll_dice(players[0].id)
        game.move_piece(players[0].id, 0)
        result = game.roll_dice(players[0].id)
        self.assertTrue(result["triple_six"])
        self.assertEqual(game.current_player.id, players[1].id)

    def test_capture_sends_opponent_back_and_keeps_turn(self):
        game, players = self.make_game([])
        mover = players[0].pieces[0]
        target = players[1].pieces[0]
        mover.steps = 1
        target.steps = 41  # green offset 13 + 41 wraps to red position 2
        game.awaiting_move = True
        game.dice.last_value = 1
        result = game.move_piece(players[0].id, mover.id)
        self.assertEqual(result["captured"], [{"color": "green", "piece_id": 0}])
        self.assertTrue(result["extra_turn"])
        self.assertTrue(target.is_in_base)
        self.assertEqual(game.current_player.id, players[0].id)

    def test_safe_square_does_not_capture(self):
        game, players = self.make_game([])
        mover = players[0].pieces[0]
        target = players[1].pieces[0]
        mover.steps = 7
        target.steps = 47  # green offset 13 + 47 wraps to safe square 8
        game.awaiting_move = True
        game.dice.last_value = 1
        result = game.move_piece(players[0].id, mover.id)
        self.assertEqual(result["captured"], [])
        self.assertEqual(target.steps, 47)

    def test_wrong_player_cannot_roll(self):
        game, players = self.make_game([2])
        with self.assertRaises(PermissionError):
            game.roll_dice(players[1].id)

    def test_turn_skips_a_disconnected_player(self):
        game, players = self.make_game([])
        players[1].connected = False
        game.awaiting_move = True
        game.dice.last_value = 1
        players[0].pieces[0].steps = 0
        game.move_piece(players[0].id, 0)
        self.assertEqual(game.current_player.id, players[0].id)

if __name__ == "__main__":
    unittest.main()
