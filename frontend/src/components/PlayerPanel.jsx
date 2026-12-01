export default function PlayerPanel({ players, activePlayerId }) {
  return (
    <aside className="panel-card" aria-label="Painel dos jogadores">
      <div className="panel-header">
        <div>
          <h2 className="panel-title">Jogadores</h2>
          <p className="panel-subtitle">Peças fora da base: voltas e chegadas</p>
        </div>
      </div>

      {players.length === 0 ? (
        <p className="empty-state">Crie uma sala ou entre com um código.</p>
      ) : (
        <div className="player-list">
          {players.map((player) => {
            const inBase = player.pieces.filter((piece) => piece.in_base).length;
            const finished = player.pieces.filter((piece) => piece.finished).length;
            const isActive = player.id === activePlayerId;
            return (
              <div
                key={player.id}
                className={`player-card player-card--${player.color} ${isActive ? 'player-card--active' : ''}`}
                aria-current={isActive ? 'true' : undefined}
              >
                <div className="player-identity">
                  <span className={`player-swatch player-swatch--${player.color}`} aria-hidden="true" />
                  <div className="player-meta">
                    <span className="player-name">{player.name}</span>
                    <span className="player-color-label">{player.connected ? 'Conectado' : 'Desconectado'}</span>
                  </div>
                </div>
                <div className="player-counts">
                  <span>Base {inBase}</span>
                  <span>Casa {finished}/4</span>
                  {isActive && <span className="active-pill">Na vez</span>}
                </div>
              </div>
            );
          })}
        </div>
      )}
    </aside>
  );
}
