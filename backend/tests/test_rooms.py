import unittest

from models.room import Room
from protocol.message_types import BOARD_UPDATE, DICE_RESULT, ERROR, ROOM_UPDATE, START_GAME
from server.game_manager import GameManager


class FakeConnectionManager:
    def __init__(self):
        self.messages = []

    def broadcast(self, player_ids, message):
        self.messages.append((list(player_ids), message))


class FixedRoller:
    def __init__(self, values):
        self.values = iter(values)

    def randint(self, _minimum, _maximum):
        return next(self.values)


class RoomTests(unittest.TestCase):
    def make_room(self):
        return Room("ABC123", "Sala ABC123", "host", "Anfitrião")

    def test_players_get_unique_colors_and_room_has_capacity_four(self):
        room = self.make_room()
        players = [room.get_player("host")]
        players.extend(room.add_player(f"p{i}", f"Jogador {i}") for i in range(2, 5))
        self.assertEqual([player.color for player in players], ["red", "green", "yellow", "blue"])
        self.assertTrue(room.is_full)
        with self.assertRaises(ValueError):
            room.add_player("extra", "Extra")

    def test_only_host_can_start_and_two_players_are_required(self):
        room = self.make_room()
        with self.assertRaises(ValueError):
            room.start_game("host")
        room.add_player("guest", "Convidado")
        with self.assertRaises(PermissionError):
            room.start_game("guest")
        game = room.start_game("host", seed=1)
        self.assertEqual(game.status, "in_progress")

    def test_removing_host_while_waiting_assigns_next_host(self):
        room = self.make_room()
        room.add_player("guest", "Convidado")
        room.remove_player("host")
        self.assertEqual(room.host_id, "guest")
        self.assertEqual(room.players_ids, ["guest"])

    def test_disconnect_during_game_keeps_player_and_marks_offline(self):
        room = self.make_room()
        room.add_player("guest", "Convidado")
        room.start_game("host", seed=1)
        room.remove_player("guest")
        self.assertFalse(room.get_player("guest").connected)


class GameManagerTests(unittest.TestCase):
    def setUp(self):
        self.connections = FakeConnectionManager()
        self.manager = GameManager(self.connections)

    def create_two_player_room(self):
        self.manager.create_room("host", "Ana")
        room_code = next(iter(self.manager.rooms))
        self.manager.join_room("guest", room_code, "Bia")
        return room_code

    def test_create_join_and_room_updates(self):
        room_code = self.create_two_player_room()
        self.assertEqual(self.manager.player_rooms["guest"], room_code)
        self.assertEqual(self.manager.rooms[room_code].players_ids, ["host", "guest"])
        self.assertEqual(self.connections.messages[-1][1]["type"], ROOM_UPDATE)

    def test_room_code_is_required_and_unknown_room_is_rejected(self):
        self.assertEqual(self.manager.join_room("guest", " ")["type"], ERROR)
        self.assertEqual(self.manager.join_room("guest", "UNKNOWN")["type"], ERROR)

    def test_game_actions_require_start_and_host_starts(self):
        room_code = self.create_two_player_room()
        self.assertEqual(self.manager.roll_dice("host")["type"], ERROR)
        self.assertEqual(self.manager.handle_message("guest", {"type": START_GAME})["type"], ERROR)
        self.assertIsNone(self.manager.handle_message("host", {"type": START_GAME}))
        self.assertEqual(self.manager.rooms[room_code].status, "in_progress")
        self.assertEqual(self.connections.messages[-1][1]["type"], BOARD_UPDATE)

    def test_roll_is_shared_with_everyone_and_move_updates_board(self):
        room_code = self.create_two_player_room()
        self.manager.start_game("host")
        self.manager.rooms[room_code].game.dice._rng = FixedRoller([6])
        self.assertIsNone(self.manager.roll_dice("host"))
        self.assertEqual(self.connections.messages[-2][1]["type"], DICE_RESULT)
        self.assertEqual(self.connections.messages[-1][1]["type"], BOARD_UPDATE)
        self.assertIsNone(self.manager.move_piece("host", 0))
        self.assertEqual(self.connections.messages[-1][1]["type"], BOARD_UPDATE)
        self.assertTrue(self.manager.rooms[room_code].game.current_player.id == "host")

    def test_player_cannot_join_more_than_one_room_and_can_leave(self):
        room_code = self.create_two_player_room()
        self.assertEqual(self.manager.create_room("guest")["type"], ERROR)
        self.assertEqual(self.manager.leave_room("guest")["type"], "LEFT_ROOM")
        self.assertNotIn("guest", self.manager.player_rooms)
        self.assertEqual(self.manager.rooms[room_code].host_id, "host")

    def test_disconnect_skips_players_turn_and_removes_empty_game(self):
        room_code = self.create_two_player_room()
        self.manager.start_game("host")
        game = self.manager.rooms[room_code].game
        self.manager.remove_player("host")
        self.assertEqual(game.current_player.id, "guest")
        self.manager.remove_player("guest")
        self.assertNotIn(room_code, self.manager.rooms)

if __name__ == "__main__":
    unittest.main()
