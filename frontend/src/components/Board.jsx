const BASES = [
  { color: 'red', label: 'Vermelho', gridRow: '1 / 7', gridColumn: '1 / 7' },
  { color: 'green', label: 'Verde', gridRow: '1 / 7', gridColumn: '10 / 16' },
  { color: 'yellow', label: 'Amarelo', gridRow: '10 / 16', gridColumn: '10 / 16' },
  { color: 'blue', label: 'Azul', gridRow: '10 / 16', gridColumn: '1 / 7' },
];

// Caminho da trilha principal, começando na saída vermelha.
const TRACK_PATH = [
  [6, 1], [6, 2], [6, 3], [6, 4], [6, 5], [5, 6], [4, 6], [3, 6], [2, 6],
  [1, 6], [0, 6], [0, 7], [0, 8], [1, 8], [2, 8], [3, 8], [4, 8], [5, 8],
  [6, 9], [6, 10], [6, 11], [6, 12], [6, 13], [6, 14], [7, 14], [8, 14],
  [8, 13], [8, 12], [8, 11], [8, 10], [8, 9], [9, 8], [10, 8], [11, 8],
  [12, 8], [13, 8], [14, 8], [14, 7], [14, 6], [13, 6], [12, 6], [11, 6],
  [10, 6], [9, 6], [8, 5], [8, 4], [8, 3], [8, 2], [8, 1], [8, 0], [7, 0],
  [6, 0],
];

const START_CELLS = {
  '6,1': 'red',
  '1,8': 'green',
  '8,13': 'yellow',
  '13,6': 'blue',
};

const SAFE_CELLS = new Set([
  '6,1', '1,8', '8,13', '13,6', '2,6', '6,12', '12,8', '8,2',
]);

const HOME_PATHS = {
  red: [[7, 1], [7, 2], [7, 3], [7, 4], [7, 5], [7, 6]],
  green: [[1, 7], [2, 7], [3, 7], [4, 7], [5, 7], [6, 7]],
  yellow: [[7, 13], [7, 12], [7, 11], [7, 10], [7, 9], [7, 8]],
  blue: [[13, 7], [12, 7], [11, 7], [10, 7], [9, 7], [8, 7]],
};

function isInsideBase(row, col) {
  const inTop = row >= 0 && row <= 5;
  const inBottom = row >= 9 && row <= 14;
  const inLeft = col >= 0 && col <= 5;
  const inRight = col >= 9 && col <= 14;
  return (inTop || inBottom) && (inLeft || inRight);
}

function isInsideCenter(row, col) {
  return row >= 6 && row <= 8 && col >= 6 && col <= 8;
}

function homeColorAt(row, col) {
  if (row === 7 && col >= 1 && col <= 5) return 'red';
  if (col === 7 && row >= 1 && row <= 5) return 'green';
  if (row === 7 && col >= 9 && col <= 13) return 'yellow';
  if (col === 7 && row >= 9 && row <= 13) return 'blue';
  return null;
}

function getPieceCell(player, piece) {
  if (piece.finished) return [7, 7];
  if (piece.in_home_stretch) {
    const path = HOME_PATHS[player.color];
    return path[Math.max(0, Math.min(piece.steps - 51, path.length - 1))];
  }
  if (piece.board_position !== null && piece.board_position !== undefined) {
    return TRACK_PATH[piece.board_position];
  }
  return null;
}

function PieceButton({ player, piece, selected, movable, onSelect, small = false }) {
  const key = `${player.id}:${piece.id}`;
  return (
    <button
      type="button"
      className={`ludo-piece ludo-piece--${player.color} ${
        selected ? 'ludo-piece--selected' : ''
      } ${small ? 'ludo-piece--small' : ''} ${movable ? 'ludo-piece--movable' : ''}`}
      onClick={() => onSelect(player.id, piece.id)}
      disabled={!movable}
      aria-label={`Peça ${piece.id + 1} de ${player.name}`}
      aria-pressed={selected}
      title={movable ? 'Clique para mover esta peça' : `Peça ${piece.id + 1}`}
      data-piece-key={key}
    />
  );
}

function buildTrackCells() {
  const cells = [];
  for (let row = 0; row < 15; row += 1) {
    for (let col = 0; col < 15; col += 1) {
      if (isInsideBase(row, col) || isInsideCenter(row, col)) continue;
      const key = `${row},${col}`;
      const startColor = START_CELLS[key];
      const homeColor = homeColorAt(row, col);
      const safe = SAFE_CELLS.has(key);
      const color = startColor || homeColor;
      cells.push(
        <div
          key={key}
          className={`board-cell ${color ? `board-cell--${color}` : ''} ${safe ? 'board-cell--safe' : ''}`}
          style={{ gridRow: row + 1, gridColumn: col + 1 }}
          title={startColor ? `Saída ${startColor}` : safe ? 'Casa segura' : undefined}
        >
          {safe && <span className="cell-icon cell-icon--star" aria-hidden="true">★</span>}
        </div>,
      );
    }
  }
  return cells;
}

const TRACK_CELLS = buildTrackCells();

export default function Board({
  players,
  activePlayerId,
  selectedPiece,
  movablePieceIds,
  onSelectPiece,
}) {
  const playersByColor = Object.fromEntries(players.map((player) => [player.color, player]));
  const boardPieces = [];

  for (const player of players) {
    for (const piece of player.pieces) {
      if (piece.in_base) continue;
      const cell = getPieceCell(player, piece);
      if (!cell) continue;
      boardPieces.push({ player, piece, row: cell[0], col: cell[1] });
    }
  }

  return (
    <div className="board-frame">
      <div className="ludo-board" role="grid" aria-label="Tabuleiro de Ludo">
        {BASES.map((base) => {
          const player = playersByColor[base.color];
          const isActive = player?.id === activePlayerId;
          const basePieces = player?.pieces.filter((piece) => piece.in_base) || [];
          return (
            <div
              key={base.color}
              className={`board-base board-base--${base.color} ${isActive ? 'board-base--active' : ''}`}
              style={{ gridRow: base.gridRow, gridColumn: base.gridColumn }}
              aria-label={`Área inicial ${base.label}`}
            >
              <div className="base-yard">
                {[0, 1, 2, 3].map((slotIndex) => {
                  const piece = basePieces.find((item) => item.id === slotIndex);
                  const movable = Boolean(
                    player && player.id === activePlayerId &&
                    movablePieceIds.includes(slotIndex),
                  );
                  return (
                    <div key={slotIndex} className={`base-slot base-slot--${base.color}`}>
                      {piece && player && (
                        <PieceButton
                          player={player}
                          piece={piece}
                          selected={selectedPiece?.playerId === player.id && selectedPiece.pieceId === piece.id}
                          movable={movable}
                          onSelect={onSelectPiece}
                        />
                      )}
                    </div>
                  );
                })}
              </div>
            </div>
          );
        })}

        {TRACK_CELLS}
        <div className="board-center" style={{ gridRow: '7 / 10', gridColumn: '7 / 10' }} aria-label="Centro do tabuleiro">
          <div className="board-center-emblem">LUDO</div>
        </div>

        {boardPieces.map(({ player, piece, row, col }) => {
          const movable = player.id === activePlayerId && movablePieceIds.includes(piece.id);
          return (
            <div
              key={`${player.id}:${piece.id}`}
              className="board-piece-cell"
              style={{ gridRow: row + 1, gridColumn: col + 1 }}
            >
              <PieceButton
                player={player}
                piece={piece}
                selected={selectedPiece?.playerId === player.id && selectedPiece.pieceId === piece.id}
                movable={movable}
                onSelect={onSelectPiece}
                small
              />
            </div>
          );
        })}
      </div>
    </div>
  );
}
