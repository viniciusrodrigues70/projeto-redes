import Dice from './Dice.jsx';

export default function GameControls({
  activePlayer,
  diceValue,
  hasRolled,
  isRolling,
  isConnected,
  isHost,
  isMyTurn,
  roomStatus,
  message,
  onRollDice,
  onStartGame,
  onNewGame,
}) {
  const hasRoom = Boolean(roomStatus);
  const canStart = isHost && roomStatus === 'waiting';
  const canRoll = isMyTurn && !hasRolled && roomStatus === 'in_progress';

  return (
    <aside className="panel-card" aria-label="Painel de controle">
      <div className="panel-header">
        <div>
          <h2 className="panel-title">Controles</h2>
          <p className="panel-subtitle">{isConnected ? 'Conectado ao servidor' : 'Conectando ao servidor...'}</p>
        </div>
      </div>

      {activePlayer && (
        <div className={`turn-banner turn-banner--${activePlayer.color}`}>
          <span className={`turn-badge-dot turn-badge-dot--${activePlayer.color}`} />
          <div className="turn-info">
            <span className="turn-label">Turno atual</span>
            <span className="turn-player-name">{activePlayer.name} ({activePlayer.colorLabel})</span>
          </div>
        </div>
      )}

      {hasRoom && (
        <div className="dice-stage">
          <Dice value={diceValue || 1} isRolling={isRolling} />
          <div className="dice-result-box" aria-live="polite">
            {isRolling ? 'Rolando dado...' : hasRolled ? <>Resultado: <strong className="dice-result-value">{diceValue}</strong></> : 'Aguardando lançamento'}
          </div>
        </div>
      )}

      {message && <p className="game-message" role="status">{message}</p>}

      <div className="controls-actions">
        {canStart && (
          <button type="button" className="btn btn-primary" onClick={onStartGame}>
            Iniciar partida
          </button>
        )}
        {roomStatus === 'waiting' && !isHost && <p className="empty-state">Aguardando o anfitrião iniciar.</p>}
        {roomStatus === 'in_progress' && (
          <button type="button" className="btn btn-primary" onClick={onRollDice} disabled={!canRoll || isRolling}>
            {isRolling ? 'Lançando...' : 'Lançar dado'}
          </button>
        )}
        {roomStatus === 'finished' && <p className="game-message">Partida encerrada.</p>}
        {hasRoom && (
          <button type="button" className="btn btn-secondary" onClick={onNewGame} disabled={isRolling || roomStatus === 'in_progress'}>
            {roomStatus === 'in_progress' ? 'Partida em andamento' : 'Sair da sala'}
          </button>
        )}
      </div>
    </aside>
  );
}
