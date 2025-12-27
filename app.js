const canvas = document.getElementById("board");
const ctx = canvas.getContext("2d");
const statusEl = document.getElementById("status");
const newGameBtn = document.getElementById("newGame");

const COLS = 9;
const ROWS = 10;
const CELL = 60;
const MARGIN = 30;

const aiSide = "black";
let board = createInitialBoard();
let currentSide = "red";
let selected = null;
let legalMoves = [];
let aiThinking = false;
let gameOver = false;

const pieceLabels = {
  red: {
    K: "帅",
    A: "仕",
    B: "相",
    N: "马",
    R: "车",
    C: "炮",
    P: "兵"
  },
  black: {
    K: "将",
    A: "士",
    B: "象",
    N: "马",
    R: "车",
    C: "炮",
    P: "卒"
  }
};

function createInitialBoard() {
  return [
    ["r", "n", "b", "a", "k", "a", "b", "n", "r"],
    [".", ".", ".", ".", ".", ".", ".", ".", "."],
    [".", "c", ".", ".", ".", ".", ".", "c", "."],
    ["p", ".", "p", ".", "p", ".", "p", ".", "p"],
    [".", ".", ".", ".", ".", ".", ".", ".", "."],
    [".", ".", ".", ".", ".", ".", ".", ".", "."],
    ["P", ".", "P", ".", "P", ".", "P", ".", "P"],
    [".", "C", ".", ".", ".", ".", ".", "C", "."],
    [".", ".", ".", ".", ".", ".", ".", ".", "."],
    ["R", "N", "B", "A", "K", "A", "B", "N", "R"]
  ];
}

function drawBoard() {
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  ctx.fillStyle = "#f6efe3";
  ctx.fillRect(0, 0, canvas.width, canvas.height);

  ctx.strokeStyle = "#3b2a1a";
  ctx.lineWidth = 2;

  for (let r = 0; r < ROWS; r++) {
    const y = MARGIN + r * CELL;
    ctx.beginPath();
    ctx.moveTo(MARGIN, y);
    ctx.lineTo(MARGIN + CELL * (COLS - 1), y);
    ctx.stroke();
  }

  for (let c = 0; c < COLS; c++) {
    const x = MARGIN + c * CELL;
    ctx.beginPath();
    if (c === 0 || c === COLS - 1) {
      ctx.moveTo(x, MARGIN);
      ctx.lineTo(x, MARGIN + CELL * (ROWS - 1));
    } else {
      ctx.moveTo(x, MARGIN);
      ctx.lineTo(x, MARGIN + CELL * 4);
      ctx.moveTo(x, MARGIN + CELL * 5);
      ctx.lineTo(x, MARGIN + CELL * 9);
    }
    ctx.stroke();
  }

  drawPalace();
  drawRiverText();

  drawMoveHints();
  drawPieces();
}

function drawPalace() {
  ctx.strokeStyle = "#3b2a1a";
  ctx.lineWidth = 2;

  drawLine(3, 0, 5, 2);
  drawLine(5, 0, 3, 2);
  drawLine(3, 7, 5, 9);
  drawLine(5, 7, 3, 9);
}

function drawRiverText() {
  ctx.fillStyle = "#8b5a2b";
  ctx.font = "16px Palatino Linotype";
  ctx.textAlign = "center";
  ctx.fillText("CHU HE", MARGIN + CELL * 2, MARGIN + CELL * 4.5);
  ctx.fillText("HAN JIE", MARGIN + CELL * 6, MARGIN + CELL * 4.5);
}

function drawLine(c1, r1, c2, r2) {
  ctx.beginPath();
  ctx.moveTo(MARGIN + c1 * CELL, MARGIN + r1 * CELL);
  ctx.lineTo(MARGIN + c2 * CELL, MARGIN + r2 * CELL);
  ctx.stroke();
}

function drawPieces() {
  for (let r = 0; r < ROWS; r++) {
    for (let c = 0; c < COLS; c++) {
      const piece = board[r][c];
      if (piece === ".") continue;
      drawPiece(r, c, piece);
    }
  }
}

function drawPiece(r, c, piece) {
  const { x, y } = toCanvas(r, c);
  const isRed = isRedPiece(piece);

  ctx.beginPath();
  ctx.fillStyle = isRed ? "#fbe9e5" : "#e6e0dc";
  ctx.strokeStyle = isRed ? "#c03a2b" : "#1f1c1a";
  ctx.lineWidth = 2.5;
  ctx.arc(x, y, 22, 0, Math.PI * 2);
  ctx.fill();
  ctx.stroke();

  ctx.fillStyle = isRed ? "#c03a2b" : "#1f1c1a";
  ctx.font = "bold 18px Palatino Linotype";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  const label =
    pieceLabels[isRed ? "red" : "black"][piece.toUpperCase()] || "?";
  ctx.fillText(label, x, y + 1);

  if (selected && selected.r === r && selected.c === c) {
    ctx.beginPath();
    ctx.strokeStyle = "#d18f2b";
    ctx.lineWidth = 3;
    ctx.arc(x, y, 26, 0, Math.PI * 2);
    ctx.stroke();
  }
}

function drawMoveHints() {
  if (!selected) return;
  for (const move of legalMoves) {
    const { x, y } = toCanvas(move.r, move.c);
    ctx.beginPath();
    ctx.fillStyle = "rgba(58, 107, 89, 0.6)";
    ctx.arc(x, y, 6, 0, Math.PI * 2);
    ctx.fill();
  }
}

function toCanvas(r, c) {
  return {
    x: MARGIN + c * CELL,
    y: MARGIN + r * CELL
  };
}

function fromCanvas(x, y) {
  const c = Math.round((x - MARGIN) / CELL);
  const r = Math.round((y - MARGIN) / CELL);
  if (r < 0 || r >= ROWS || c < 0 || c >= COLS) return null;
  return { r, c };
}

function isRedPiece(piece) {
  return piece >= "A" && piece <= "Z";
}

function pieceSide(piece) {
  if (piece === ".") return null;
  return isRedPiece(piece) ? "red" : "black";
}

function isInPalace(r, c, side) {
  if (side === "red") return r >= 7 && r <= 9 && c >= 3 && c <= 5;
  return r >= 0 && r <= 2 && c >= 3 && c <= 5;
}

function crossedRiver(r, side) {
  return side === "red" ? r <= 4 : r >= 5;
}

function getLegalMoves(boardState, side) {
  const moves = [];
  for (let r = 0; r < ROWS; r++) {
    for (let c = 0; c < COLS; c++) {
      const piece = boardState[r][c];
      if (piece === "." || pieceSide(piece) !== side) continue;
      const pseudo = getPseudoMoves(boardState, r, c, piece);
      for (const move of pseudo) {
        const next = applyMove(boardState, { from: { r, c }, to: move });
        if (!isInCheck(next, side)) {
          moves.push({ from: { r, c }, to: move });
        }
      }
    }
  }
  return moves;
}

function getPseudoMoves(boardState, r, c, piece) {
  const moves = [];
  const side = pieceSide(piece);
  const type = piece.toUpperCase();

  if (type === "R") {
    addStraightMoves(boardState, r, c, side, moves, false);
  } else if (type === "C") {
    addStraightMoves(boardState, r, c, side, moves, true);
  } else if (type === "N") {
    const jumps = [
      { dr: -2, dc: -1, br: -1, bc: 0 },
      { dr: -2, dc: 1, br: -1, bc: 0 },
      { dr: 2, dc: -1, br: 1, bc: 0 },
      { dr: 2, dc: 1, br: 1, bc: 0 },
      { dr: -1, dc: -2, br: 0, bc: -1 },
      { dr: 1, dc: -2, br: 0, bc: -1 },
      { dr: -1, dc: 2, br: 0, bc: 1 },
      { dr: 1, dc: 2, br: 0, bc: 1 }
    ];
    for (const jump of jumps) {
      const nr = r + jump.dr;
      const nc = c + jump.dc;
      const br = r + jump.br;
      const bc = c + jump.bc;
      if (!inBounds(nr, nc) || boardState[br][bc] !== ".") continue;
      if (canLand(boardState, nr, nc, side)) moves.push({ r: nr, c: nc });
    }
  } else if (type === "B") {
    const steps = [
      { dr: -2, dc: -2 },
      { dr: -2, dc: 2 },
      { dr: 2, dc: -2 },
      { dr: 2, dc: 2 }
    ];
    for (const step of steps) {
      const nr = r + step.dr;
      const nc = c + step.dc;
      const br = r + step.dr / 2;
      const bc = c + step.dc / 2;
      if (!inBounds(nr, nc)) continue;
      if (boardState[br][bc] !== ".") continue;
      if (side === "red" && nr < 5) continue;
      if (side === "black" && nr > 4) continue;
      if (canLand(boardState, nr, nc, side)) moves.push({ r: nr, c: nc });
    }
  } else if (type === "A") {
    const steps = [
      { dr: -1, dc: -1 },
      { dr: -1, dc: 1 },
      { dr: 1, dc: -1 },
      { dr: 1, dc: 1 }
    ];
    for (const step of steps) {
      const nr = r + step.dr;
      const nc = c + step.dc;
      if (!inBounds(nr, nc)) continue;
      if (!isInPalace(nr, nc, side)) continue;
      if (canLand(boardState, nr, nc, side)) moves.push({ r: nr, c: nc });
    }
  } else if (type === "K") {
    const steps = [
      { dr: -1, dc: 0 },
      { dr: 1, dc: 0 },
      { dr: 0, dc: -1 },
      { dr: 0, dc: 1 }
    ];
    for (const step of steps) {
      const nr = r + step.dr;
      const nc = c + step.dc;
      if (!inBounds(nr, nc)) continue;
      if (!isInPalace(nr, nc, side)) continue;
      if (canLand(boardState, nr, nc, side)) moves.push({ r: nr, c: nc });
    }
    const other = findGeneral(boardState, side === "red" ? "black" : "red");
    if (other && other.c === c && clearPath(boardState, r, c, other.r, other.c)) {
      moves.push({ r: other.r, c: other.c });
    }
  } else if (type === "P") {
    const forward = side === "red" ? -1 : 1;
    const nr = r + forward;
    if (inBounds(nr, c) && canLand(boardState, nr, c, side)) {
      moves.push({ r: nr, c: c });
    }
    if (crossedRiver(r, side)) {
      for (const dc of [-1, 1]) {
        const nc = c + dc;
        if (inBounds(r, nc) && canLand(boardState, r, nc, side)) {
          moves.push({ r: r, c: nc });
        }
      }
    }
  }

  return moves;
}

function addStraightMoves(boardState, r, c, side, moves, isCannon) {
  const dirs = [
    { dr: -1, dc: 0 },
    { dr: 1, dc: 0 },
    { dr: 0, dc: -1 },
    { dr: 0, dc: 1 }
  ];

  for (const dir of dirs) {
    let nr = r + dir.dr;
    let nc = c + dir.dc;
    let jumped = false;
    while (inBounds(nr, nc)) {
      const target = boardState[nr][nc];
      if (!isCannon) {
        if (target === ".") {
          moves.push({ r: nr, c: nc });
        } else {
          if (pieceSide(target) !== side) moves.push({ r: nr, c: nc });
          break;
        }
      } else {
        if (!jumped) {
          if (target === ".") {
            moves.push({ r: nr, c: nc });
          } else {
            jumped = true;
          }
        } else {
          if (target !== ".") {
            if (pieceSide(target) !== side) moves.push({ r: nr, c: nc });
            break;
          }
        }
      }
      nr += dir.dr;
      nc += dir.dc;
    }
  }
}

function canLand(boardState, r, c, side) {
  const target = boardState[r][c];
  return target === "." || pieceSide(target) !== side;
}

function inBounds(r, c) {
  return r >= 0 && r < ROWS && c >= 0 && c < COLS;
}

function applyMove(boardState, move) {
  const next = boardState.map(row => row.slice());
  const piece = next[move.from.r][move.from.c];
  next[move.from.r][move.from.c] = ".";
  next[move.to.r][move.to.c] = piece;
  return next;
}

function findGeneral(boardState, side) {
  const target = side === "red" ? "K" : "k";
  for (let r = 0; r < ROWS; r++) {
    for (let c = 0; c < COLS; c++) {
      if (boardState[r][c] === target) return { r, c };
    }
  }
  return null;
}

function isInCheck(boardState, side) {
  const general = findGeneral(boardState, side);
  if (!general) return true;
  return isSquareAttacked(boardState, general.r, general.c, side === "red" ? "black" : "red");
}

function isSquareAttacked(boardState, r, c, bySide) {
  const enemyGeneral = findGeneral(boardState, bySide);
  if (enemyGeneral && enemyGeneral.c === c && clearPath(boardState, enemyGeneral.r, enemyGeneral.c, r, c)) {
    return true;
  }

  if (attackedByRookOrCannon(boardState, r, c, bySide, false)) return true;
  if (attackedByRookOrCannon(boardState, r, c, bySide, true)) return true;

  const horseChecks = [
    { dr: -2, dc: -1, br: -1, bc: 0 },
    { dr: -2, dc: 1, br: -1, bc: 0 },
    { dr: 2, dc: -1, br: 1, bc: 0 },
    { dr: 2, dc: 1, br: 1, bc: 0 },
    { dr: -1, dc: -2, br: 0, bc: -1 },
    { dr: 1, dc: -2, br: 0, bc: -1 },
    { dr: -1, dc: 2, br: 0, bc: 1 },
    { dr: 1, dc: 2, br: 0, bc: 1 }
  ];
  for (const check of horseChecks) {
    const nr = r + check.dr;
    const nc = c + check.dc;
    const br = r + check.br;
    const bc = c + check.bc;
    if (!inBounds(nr, nc) || boardState[br][bc] !== ".") continue;
    const piece = boardState[nr][nc];
    if (pieceSide(piece) === bySide && piece.toUpperCase() === "N") return true;
  }

  const elephantChecks = [
    { dr: -2, dc: -2 },
    { dr: -2, dc: 2 },
    { dr: 2, dc: -2 },
    { dr: 2, dc: 2 }
  ];
  for (const check of elephantChecks) {
    const nr = r + check.dr;
    const nc = c + check.dc;
    const br = r + check.dr / 2;
    const bc = c + check.dc / 2;
    if (!inBounds(nr, nc)) continue;
    if (boardState[br][bc] !== ".") continue;
    const piece = boardState[nr][nc];
    if (pieceSide(piece) !== bySide || piece.toUpperCase() !== "B") continue;
    if (bySide === "red" && r < 5) continue;
    if (bySide === "black" && r > 4) continue;
    return true;
  }

  const advisorChecks = [
    { dr: -1, dc: -1 },
    { dr: -1, dc: 1 },
    { dr: 1, dc: -1 },
    { dr: 1, dc: 1 }
  ];
  for (const check of advisorChecks) {
    const nr = r + check.dr;
    const nc = c + check.dc;
    if (!inBounds(nr, nc)) continue;
    const piece = boardState[nr][nc];
    if (pieceSide(piece) !== bySide || piece.toUpperCase() !== "A") continue;
    if (!isInPalace(nr, nc, bySide)) continue;
    return true;
  }

  const generalChecks = [
    { dr: -1, dc: 0 },
    { dr: 1, dc: 0 },
    { dr: 0, dc: -1 },
    { dr: 0, dc: 1 }
  ];
  for (const check of generalChecks) {
    const nr = r + check.dr;
    const nc = c + check.dc;
    if (!inBounds(nr, nc)) continue;
    const piece = boardState[nr][nc];
    if (pieceSide(piece) !== bySide || piece.toUpperCase() !== "K") continue;
    if (!isInPalace(nr, nc, bySide)) continue;
    return true;
  }

  if (bySide === "red") {
    if (inBounds(r + 1, c)) {
      const piece = boardState[r + 1][c];
      if (piece === "P") return true;
    }
    if (inBounds(r, c - 1)) {
      const piece = boardState[r][c - 1];
      if (piece === "P" && crossedRiver(r, "red")) return true;
    }
    if (inBounds(r, c + 1)) {
      const piece = boardState[r][c + 1];
      if (piece === "P" && crossedRiver(r, "red")) return true;
    }
  } else {
    if (inBounds(r - 1, c)) {
      const piece = boardState[r - 1][c];
      if (piece === "p") return true;
    }
    if (inBounds(r, c - 1)) {
      const piece = boardState[r][c - 1];
      if (piece === "p" && crossedRiver(r, "black")) return true;
    }
    if (inBounds(r, c + 1)) {
      const piece = boardState[r][c + 1];
      if (piece === "p" && crossedRiver(r, "black")) return true;
    }
  }

  return false;
}

function attackedByRookOrCannon(boardState, r, c, bySide, isCannon) {
  const dirs = [
    { dr: -1, dc: 0 },
    { dr: 1, dc: 0 },
    { dr: 0, dc: -1 },
    { dr: 0, dc: 1 }
  ];

  for (const dir of dirs) {
    let nr = r + dir.dr;
    let nc = c + dir.dc;
    let seen = 0;
    while (inBounds(nr, nc)) {
      const piece = boardState[nr][nc];
      if (piece !== ".") {
        seen += 1;
        if (!isCannon) {
          if (seen === 1 && pieceSide(piece) === bySide && piece.toUpperCase() === "R") {
            return true;
          }
          break;
        }
        if (isCannon && seen === 2 && pieceSide(piece) === bySide && piece.toUpperCase() === "C") {
          return true;
        }
        if (seen >= 2) break;
      }
      nr += dir.dr;
      nc += dir.dc;
    }
  }
  return false;
}

function clearPath(boardState, r1, c1, r2, c2) {
  if (c1 === c2) {
    const step = r2 > r1 ? 1 : -1;
    for (let r = r1 + step; r !== r2; r += step) {
      if (boardState[r][c1] !== ".") return false;
    }
    return true;
  }
  if (r1 === r2) {
    const step = c2 > c1 ? 1 : -1;
    for (let c = c1 + step; c !== c2; c += step) {
      if (boardState[r1][c] !== ".") return false;
    }
    return true;
  }
  return false;
}

function handleClick(event) {
  if (gameOver || aiThinking) return;
  const rect = canvas.getBoundingClientRect();
  const scaleX = canvas.width / rect.width;
  const scaleY = canvas.height / rect.height;
  const pos = fromCanvas(
    (event.clientX - rect.left) * scaleX,
    (event.clientY - rect.top) * scaleY
  );
  if (!pos) return;

  const piece = board[pos.r][pos.c];
  const side = pieceSide(piece);

  if (selected) {
    const move = legalMoves.find(m => m.r === pos.r && m.c === pos.c);
    if (move) {
      makeMove(selected, move);
      return;
    }
  }

  if (piece !== "." && side === currentSide) {
    selected = { r: pos.r, c: pos.c };
    legalMoves = getLegalMoves(board, currentSide)
      .filter(m => m.from.r === pos.r && m.from.c === pos.c)
      .map(m => m.to);
  } else {
    selected = null;
    legalMoves = [];
  }
  drawBoard();
}

function makeMove(from, to) {
  board = applyMove(board, { from, to });
  selected = null;
  legalMoves = [];
  currentSide = currentSide === "red" ? "black" : "red";

  if (checkGameOver()) return;

  drawBoard();
  updateStatus();

  if (currentSide === aiSide) {
    aiThinking = true;
    statusEl.textContent = "AI thinking...";
    setTimeout(() => {
      const move = findBestMove(board, aiSide, 3);
      if (move) {
        board = applyMove(board, move);
      }
      currentSide = currentSide === "red" ? "black" : "red";
      aiThinking = false;
      checkGameOver();
      drawBoard();
      updateStatus();
    }, 120);
  }
}

function checkGameOver() {
  const moves = getLegalMoves(board, currentSide);
  if (moves.length > 0) return false;

  gameOver = true;
  const inCheck = isInCheck(board, currentSide);
  const winner = currentSide === "red" ? "Black" : "Red";
  statusEl.textContent = inCheck ? `${winner} wins by checkmate.` : `${winner} wins by stalemate.`;
  return true;
}

function updateStatus() {
  if (gameOver) return;
  const inCheck = isInCheck(board, currentSide);
  const sideLabel = currentSide === "red" ? "Red" : "Black";
  statusEl.textContent = inCheck ? `${sideLabel} to move - Check!` : `${sideLabel} to move.`;
}

function evaluateBoard(boardState) {
  const values = {
    K: 100000,
    R: 500,
    N: 300,
    B: 250,
    A: 250,
    C: 350,
    P: 100
  };
  let score = 0;
  for (let r = 0; r < ROWS; r++) {
    for (let c = 0; c < COLS; c++) {
      const piece = boardState[r][c];
      if (piece === ".") continue;
      const base = values[piece.toUpperCase()] || 0;
      let bonus = 0;
      if (piece.toUpperCase() === "P") {
        if (pieceSide(piece) === "red") {
          bonus = (9 - r) * 4;
        } else {
          bonus = r * 4;
        }
      }
      const value = base + bonus;
      score += pieceSide(piece) === "black" ? value : -value;
    }
  }
  return score;
}

function findBestMove(boardState, side, depth) {
  const moves = getLegalMoves(boardState, side);
  if (moves.length === 0) return null;
  let bestMove = null;
  let bestScore = side === "black" ? -Infinity : Infinity;

  for (const move of moves) {
    const next = applyMove(boardState, move);
    const score = minimax(next, depth - 1, -Infinity, Infinity, side === "red" ? "black" : "red");
    if (side === "black") {
      if (score > bestScore) {
        bestScore = score;
        bestMove = move;
      }
    } else {
      if (score < bestScore) {
        bestScore = score;
        bestMove = move;
      }
    }
  }
  return bestMove;
}

function minimax(boardState, depth, alpha, beta, side) {
  const moves = getLegalMoves(boardState, side);
  if (depth === 0 || moves.length === 0) {
    if (moves.length === 0) {
      const inCheck = isInCheck(boardState, side);
      if (side === "black") return inCheck ? -100000 : -80000;
      return inCheck ? 100000 : 80000;
    }
    return evaluateBoard(boardState);
  }

  if (side === "black") {
    let maxEval = -Infinity;
    for (const move of moves) {
      const next = applyMove(boardState, move);
      const evalScore = minimax(next, depth - 1, alpha, beta, "red");
      maxEval = Math.max(maxEval, evalScore);
      alpha = Math.max(alpha, evalScore);
      if (beta <= alpha) break;
    }
    return maxEval;
  }

  let minEval = Infinity;
  for (const move of moves) {
    const next = applyMove(boardState, move);
    const evalScore = minimax(next, depth - 1, alpha, beta, "black");
    minEval = Math.min(minEval, evalScore);
    beta = Math.min(beta, evalScore);
    if (beta <= alpha) break;
  }
  return minEval;
}

function resetGame() {
  board = createInitialBoard();
  currentSide = "red";
  selected = null;
  legalMoves = [];
  aiThinking = false;
  gameOver = false;
  drawBoard();
  updateStatus();
}

canvas.addEventListener("click", handleClick);
newGameBtn.addEventListener("click", resetGame);

resetGame();
