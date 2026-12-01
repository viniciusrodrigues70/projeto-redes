import json
import unittest

from protocol.message_handler import MessageHandler
from protocol.message_types import (
    CREATE_ROOM,
    ERROR,
    JOIN_ROOM,
    MOVE_PIECE,
    ROLL_DICE,
    START_GAME,
)


class MessageHandlerTests(unittest.TestCase):
    def setUp(self):
        self.handler = MessageHandler()

    def test_accepts_supported_client_messages(self):
        messages = [
            {"type": CREATE_ROOM, "player_name": "Ana"},
            {"type": JOIN_ROOM, "room_code": "ABC123", "player_name": "Bia"},
            {"type": START_GAME},
            {"type": ROLL_DICE},
            {"type": MOVE_PIECE, "piece_id": 2},
        ]
        for message in messages:
            with self.subTest(message=message):
                decoded, error = self.handler.decode(json.dumps(message))
                self.assertEqual(decoded, message)
                self.assertIsNone(error)

    def test_rejects_invalid_json_and_non_objects(self):
        for raw in ("{", "[]", "null"):
            with self.subTest(raw=raw):
                decoded, error = self.handler.decode(raw)
                self.assertIsNone(decoded)
                self.assertEqual(error["type"], ERROR)

    def test_rejects_missing_and_invalid_fields(self):
        messages = [
            '{"type":"JOIN_ROOM"}',
            '{"type":"MOVE_PIECE","piece_id":"1"}',
            '{"type":"MOVE_PIECE","piece_id":true}',
            '{"type":"CREATE_ROOM","player_name":4}',
            '{"type":"UNKNOWN"}',
        ]
        for raw in messages:
            with self.subTest(raw=raw):
                decoded, error = self.handler.decode(raw)
                self.assertIsNone(decoded)
                self.assertEqual(error["type"], ERROR)

    def test_encode_keeps_portuguese_text(self):
        encoded = self.handler.encode({"message": "É a vez do jogador"})
        self.assertIn("É", encoded)


if __name__ == "__main__":
    unittest.main()