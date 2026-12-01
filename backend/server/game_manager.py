import secrets
import string
import threading

from protocol.message_types import (
    BOARD_UPDATE,
    CREATE_ROOM,
    DICE_RESULT,
    ERROR,
    GAME_OVER,
    JOIN_ROOM,
    LEAVE_ROOM,
    LEFT_ROOM,
    MOVE_PIECE,
    ROOM_UPDATE,
    ROLL_DICE,
    START_GAME,
)
from models.room import Room


class GameManager:
    """Controla salas e envia as atualizações das partidas."""

    ROOM_CAPACITY = Room.MAX_PLAYERS

    def __init__(self, connection_manager):
        self.connection_manager = connection_manager
        self.rooms: dict[str, Room] = {}
        self.player_rooms: dict[str, str] = {}
        self.lock = threading.RLock()

    def handle_message(self, player_id: str, message: dict) -> dict | None:
        """Executa uma mensagem do cliente e devolve um erro, se houver."""
        message_type = message.get("type")

        if message_type == CREATE_ROOM:
            return self.create_room(player_id, message.get("player_name", ""))
        if message_type == JOIN_ROOM:
            return self.join_room(
                player_id,
                message.get("room_code"),
                message.get("player_name", ""),
            )
        if message_type == LEAVE_ROOM:
            return self.leave_room(player_id)
        if message_type == START_GAME:
            return self.start_game(player_id)
        if message_type == ROLL_DICE:
            return self.roll_dice(player_id)
        if message_type == MOVE_PIECE:
            return self.move_piece(player_id, message.get("piece_id"))

        return self._error("Esta operação não está disponível.")

    def create_room(self, player_id: str, player_name: str = "") -> dict | None:
        with self.lock:
            if player_id in self.player_rooms:
                return self._error("Você já participa de uma sala.")

            room_code = self._create_room_code()
            room = Room(room_code, room_code, player_id, player_name or "Jogador 1")
            self.rooms[room_code] = room
            self.player_rooms[player_id] = room_code

        self._send_room_update(room_code)
        return None

    def join_room(
        self, player_id: str, room_code: str, player_name: str = ""
    ) -> dict | None:
        if not isinstance(room_code, str) or not room_code.strip():
            return self._error("Informe um código de sala válido.")

        room_code = room_code.strip().upper()
        with self.lock:
            if player_id in self.player_rooms:
                return self._error("Você já participa de uma sala.")

            room = self.rooms.get(room_code)
            if room is None:
                return self._error("Sala não encontrada.")
            try:
                room.add_player(player_id, player_name or f"Jogador {len(room.players) + 1}")
            except ValueError as error:
                return self._error(str(error))
            self.player_rooms[player_id] = room_code

        self._send_room_update(room_code)
        return None

    def start_game(self, player_id: str) -> dict | None:
        with self.lock:
            room = self._get_player_room(player_id)
            if room is None:
                return self._error("Entre em uma sala antes de iniciar a partida.")
            try:
                room.start_game(player_id)
            except (PermissionError, ValueError) as error:
                return self._error(str(error))
            self._send_game_update(room, BOARD_UPDATE)
        return None

    def roll_dice(self, player_id: str) -> dict | None:
        with self.lock:
            room = self._get_player_room(player_id)
            if room is None or room.game is None:
                return self._error("A partida ainda não começou.")
            try:
                result = room.game.roll_dice(player_id)
            except (PermissionError, ValueError) as error:
                return self._error(str(error))
            result_message = {"type": DICE_RESULT, **result}
            self.connection_manager.broadcast(room.players_ids, result_message)
            self._send_game_update(room, BOARD_UPDATE)
        return None

    def move_piece(self, player_id: str, piece_id: int) -> dict | None:
        if isinstance(piece_id, bool) or not isinstance(piece_id, int):
            return self._error("O número da peça deve ser um inteiro entre 0 e 3.")

        with self.lock:
            room = self._get_player_room(player_id)
            if room is None or room.game is None:
                return self._error("A partida ainda não começou.")
            try:
                result = room.game.move_piece(player_id, piece_id)
            except (PermissionError, ValueError) as error:
                return self._error(str(error))
            message_type = GAME_OVER if result.get("winner") else BOARD_UPDATE
            self._send_game_update(room, message_type, result)
        return None

    def remove_player(self, player_id: str) -> None:
        with self.lock:
            room_code = self.player_rooms.pop(player_id, None)
            if room_code is None:
                return
            room = self.rooms.get(room_code)
            if room is None:
                return
            room.remove_player(player_id)
            if (
                room.game is not None
                and room.game.status == "in_progress"
                and room.game.current_player.id == player_id
            ):
                room.game._next_turn()
            if room.players and all(not player.connected for player in room.players):
                self.rooms.pop(room_code, None)
                return
            if room.is_empty:
                self.rooms.pop(room_code, None)
                return

        self._send_room_update(room_code)

    def leave_room(self, player_id: str) -> dict:
        with self.lock:
            room_code = self.player_rooms.get(player_id)
            if room_code is None:
                return self._error("Você não participa de uma sala.")
            room = self.rooms.get(room_code)
            if room and room.game is not None and room.game.status == "in_progress":
                return self._error("Espere a partida terminar antes de sair da sala.")
            self.player_rooms.pop(player_id, None)
            if room is not None:
                room.remove_player(player_id)
                if room.is_empty:
                    self.rooms.pop(room_code, None)
                    room = None
        if room is not None:
            self._send_room_update(room_code)
        return {"type": LEFT_ROOM}

    def get_room_players(self, room_code: str) -> list[str]:
        with self.lock:
            room = self.rooms.get(room_code)
            return list(room.players_ids) if room else []

    def _get_player_room(self, player_id: str) -> Room | None:
        room_code = self.player_rooms.get(player_id)
        return self.rooms.get(room_code) if room_code else None

    def _create_room_code(self) -> str:
        alphabet = string.ascii_uppercase + string.digits
        while True:
            code = "".join(secrets.choice(alphabet) for _ in range(6))
            if code not in self.rooms:
                return code

    def _send_room_update(self, room_code: str) -> None:
        with self.lock:
            room = self.rooms.get(room_code)
            if room is None:
                return
            message = {
                "type": ROOM_UPDATE,
                "room_code": room_code,
                "room": room.to_dict(),
            }
            players = list(room.players_ids)
        self.connection_manager.broadcast(players, message)

    def _send_game_update(
        self, room: Room, message_type: str, move_result: dict | None = None
    ) -> None:
        with self.lock:
            message = {
                "type": message_type,
                "room_code": room.id,
                "room": room.to_dict(),
            }
            if move_result is not None:
                message["move_result"] = move_result
            players = list(room.players_ids)
        self.connection_manager.broadcast(players, message)

    @staticmethod
    def _error(message: str) -> dict:
        return {"type": ERROR, "message": message}
