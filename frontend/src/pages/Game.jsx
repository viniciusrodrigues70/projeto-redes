import { useEffect, useMemo, useRef, useState } from 'react';
import Board from '../components/Board.jsx';
import GameControls from '../components/GameControls.jsx';
import PlayerPanel from '../components/PlayerPanel.jsx';

const COLORS = {
  red: 'Vermelho',
  green: 'Verde',
  yellow: 'Amarelo',
  blue: 'Azul',
};

function getServerAddress() {
  const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
  const host = import.meta.env.VITE_SERVER_HOST || window.location.hostname || 'localhost';
  const port = import.meta.env.VITE_SERVER_PORT || '5000';
  return `${protocol}//${host}:${port}`;
}

export default function Game() {
  const socketRef = useRef(null);
  const currentTurnRef = useRef(null);
  const [connectionStatus, setConnectionStatus] = useState('Conectando...');
  const [isConnected, setIsConnected] = useState(false);
  const [playerId, setPlayerId] = useState(null);
  const [playerName, setPlayerName] = useState('');
  const [roomCodeInput, setRoomCodeInput] = useState('');
  const [room, setRoom] = useState(null);
  const [roomCode, setRoomCode] = useState('');
  const [diceValue, setDiceValue] = useState(null);
  const [hasRolled, setHasRolled] = useState(false);
  const [isRolling, setIsRolling] = useState(false);
  const [movablePieceIds, setMovablePieceIds] = useState([]);
  const [selectedPiece, setSelectedPiece] = useState(null);
  const [message, setMessage] = useState('');

  useEffect(() => {
    const socket = new WebSocket(getServerAddress());
    socketRef.current = socket;

    socket.addEventListener('open', () => {
      setIsConnected(true);
      setConnectionStatus('Conectado');
    });
    socket.addEventListener('close', () => {
      setIsConnected(false);
      setConnectionStatus('Desconectado do servidor');
    });
    socket.addEventListener('error', () => {
      setIsConnected(false);
      setConnectionStatus('Não foi possível conectar ao servidor');
    });
    socket.addEventListener('message', (event) => {
      let data;
      try {
        data = JSON.parse(event.data);
      } catch {
        setMessage('O servidor enviou uma resposta inválida.');
        return;
      }

      if (data.type === 'WELCOME') {
        setPlayerId(data.player_id);
      } else if (data.type === 'ROOM_UPDATE' || data.type === 'BOARD_UPDATE' || data.type === 'GAME_OVER') {
        const nextTurn = data.room?.game?.current_turn || null;
        if (data.type === 'ROOM_UPDATE' && currentTurnRef.current && nextTurn !== currentTurnRef.current) {
          setHasRolled(false);
          setMovablePieceIds([]);
        }
        currentTurnRef.current = nextTurn;
        setRoom(data.room);
        setRoomCode(data.room_code);
        setSelectedPiece(null);
        if (data.move_result || data.type === 'GAME_OVER') {
          setHasRolled(false);
          setMovablePieceIds([]);
        }
        if (data.type === 'GAME_OVER') setMessage(data.move_result?.message || 'Partida encerrada.');
      } else if (data.type === 'DICE_RESULT') {
        setDiceValue(data.dice_value);
        setIsRolling(false);
        setHasRolled(!data.turn_passed);
        setMovablePieceIds(data.movable_pieces || []);
        setSelectedPiece(null);
        setMessage(data.message || '');
      } else if (data.type === 'ERROR') {
        setIsRolling(false);
        setMessage(data.message);
      } else if (data.type === 'LEFT_ROOM') {
        setRoom(null);
        setRoomCode('');
        currentTurnRef.current = null;
        setDiceValue(null);
        setHasRolled(false);
        setMovablePieceIds([]);
        setSelectedPiece(null);
        setMessage('Você saiu da sala.');
      }
    });

    return () => {
      socket.close();
      socketRef.current = null;
    };
  }, []);

  const send = (messageData) => {
    const socket = socketRef.current;
    if (!socket || socket.readyState !== WebSocket.OPEN) {
      setMessage('Aguarde a conexão com o servidor.');
      return false;
    }
    socket.send(JSON.stringify(messageData));
    return true;
  };

  const players = useMemo(
    () => (room?.players || []).map((player) => ({
      ...player,
      colorLabel: COLORS[player.color] || player.color,
    })),
    [room],
  );
  const activePlayer = players.find((player) => player.id === room?.game?.current_turn) || null;
  const isMyTurn = Boolean(activePlayer && activePlayer.id === playerId);
  const isHost = Boolean(room && room.host_id === playerId);

  const createRoom = (event) => {
    event.preventDefault();
    setMessage('');
    send({ type: 'CREATE_ROOM', player_name: playerName.trim() || 'Jogador 1' });
  };

  const joinRoom = (event) => {
    event.preventDefault();
    setMessage('');
    send({
      type: 'JOIN_ROOM',
      room_code: roomCodeInput.trim(),
      player_name: playerName.trim() || 'Jogador',
    });
  };

  const startGame = () => send({ type: 'START_GAME' });

  const rollDice = () => {
    setIsRolling(true);
    setMessage('');
    if (!send({ type: 'ROLL_DICE' })) setIsRolling(false);
  };

  const selectPiece = (pieceOwnerId, pieceId) => {
    if (pieceOwnerId !== playerId || !movablePieceIds.includes(pieceId)) return;
    setSelectedPiece({ playerId: pieceOwnerId, pieceId });
    setMessage('');
    send({ type: 'MOVE_PIECE', piece_id: pieceId });
  };

  const leaveRoom = () => send({ type: 'LEAVE_ROOM' });

  return (
    <div className="game-page">
      <header className="game-header">
        <div className="brand-group">
          <div className="brand-mark" aria-hidden="true"><span /><span /><span /><span /></div>
          <div>
            <h1 className="brand-title">Ludo Multiplayer</h1>
            <p className="brand-subtitle">Uma partida compartilhada pela rede</p>
          </div>
        </div>
        <span className="header-badge"><span className="header-badge-dot" />{connectionStatus}</span>
      </header>

      {!room && (
        <section className="room-join-panel" aria-label="Criar ou entrar em uma sala">
          <label className="room-field">
            Seu nome
            <input value={playerName} maxLength={24} onChange={(event) => setPlayerName(event.target.value)} placeholder="Ex.: Ana" />
          </label>
          <button type="button" className="btn btn-primary" onClick={createRoom} disabled={!isConnected}>Criar sala</button>
          <form className="join-form" onSubmit={joinRoom}>
            <label className="room-field">
              Código da sala
              <input value={roomCodeInput} maxLength={6} onChange={(event) => setRoomCodeInput(event.target.value.toUpperCase())} placeholder="ABC123" />
            </label>
            <button type="submit" className="btn btn-secondary" disabled={!isConnected || !roomCodeInput.trim()}>Entrar</button>
          </form>
        </section>
      )}

      {room && (
        <p className="room-code-banner">Código da sala: <strong>{roomCode}</strong> — compartilhe com quem vai jogar.</p>
      )}

      <main className="game-layout">
        <div className="layout-sidebar layout-sidebar--players">
          <PlayerPanel players={players} activePlayerId={activePlayer?.id} />
        </div>

        <section className="layout-board-stage" aria-label="Área do tabuleiro">
          <Board
            players={players}
            activePlayerId={activePlayer?.id}
            selectedPiece={selectedPiece}
            movablePieceIds={isMyTurn ? movablePieceIds : []}
            onSelectPiece={selectPiece}
          />
          <p className="board-helper-text">
            {!room ? 'Crie uma sala ou entre com um código para começar.' :
              room.status === 'waiting' ? 'Aguardando o anfitrião iniciar a partida.' :
                isMyTurn && hasRolled ? 'Clique em uma das suas peças destacadas para movê-la.' :
                  isMyTurn ? 'É a sua vez. Lance o dado.' : 'Aguarde a jogada do outro jogador.'}
          </p>
        </section>

        <div className="layout-sidebar layout-sidebar--controls">
          <GameControls
            activePlayer={activePlayer}
            diceValue={diceValue}
            hasRolled={hasRolled}
            isRolling={isRolling}
            isConnected={isConnected}
            isHost={isHost}
            isMyTurn={isMyTurn}
            roomStatus={room?.status}
            message={message}
            onRollDice={rollDice}
            onStartGame={startGame}
            onNewGame={leaveRoom}
          />
        </div>
      </main>
    </div>
  );
}
