import json

from protocol.message_types import (
    CREATE_ROOM,
    ERROR,
    JOIN_ROOM,
    LEAVE_ROOM,
    MOVE_PIECE,
    ROLL_DICE,
    START_GAME,
)


class MessageHandler:
    REQUIRED_FIELDS = {
        CREATE_ROOM: set(),
        JOIN_ROOM: {"room_code"},
        LEAVE_ROOM: set(),
        START_GAME: set(),
        ROLL_DICE: set(),
        MOVE_PIECE: {"piece_id"},
    }

    def decode(self, raw_message):
        try:
            message = json.loads(raw_message)
        except (json.JSONDecodeError, TypeError):
            return None, self._error("Mensagem JSON inválida.")

        if not isinstance(message, dict):
            return None, self._error("A mensagem deve ser um objeto JSON.")

        message_type = message.get("type")
        if not isinstance(message_type, str):
            return None, self._error("O campo 'type' é obrigatório.")

        required_fields = self.REQUIRED_FIELDS.get(message_type)
        if required_fields is None:
            return None, self._error("Tipo de mensagem desconhecido.")

        missing_fields = required_fields.difference(message)
        if missing_fields:
            fields = ", ".join(sorted(missing_fields))
            return None, self._error(f"Campos obrigatórios ausentes: {fields}.")

        if message_type == JOIN_ROOM and not isinstance(message["room_code"], str):
            return None, self._error("O campo 'room_code' deve ser um texto.")

        if "player_name" in message and not isinstance(message["player_name"], str):
            return None, self._error("O campo 'player_name' deve ser um texto.")

        if message_type == MOVE_PIECE and (
            isinstance(message["piece_id"], bool)
            or not isinstance(message["piece_id"], int)
        ):
            return None, self._error("O campo 'piece_id' deve ser um número inteiro.")

        return message, None
    
    def encode(self, data: dict) -> str:
        return json.dumps(data, ensure_ascii=False)
    
    @staticmethod
    def _error(message):
        return {"type": ERROR, "message": message}
