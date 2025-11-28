from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import chess
import chess.engine

STOCKFISH_PATH = "/usr/local/bin/stockfish"
engine = chess.engine.SimpleEngine.popen_uci(STOCKFISH_PATH)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class BestMoveRequest(BaseModel):
    fen: str
    level: int = 5


class BestMoveResponse(BaseModel):
    from_square: str
    to_square: str
    uci: str


@app.post("/best-move", response_model=BestMoveResponse)
def best_move(req: BestMoveRequest):
    board = chess.Board(req.fen)
    depth = max(3, min(15, req.level + 2))
    result = engine.play(board, chess.engine.Limit(depth=depth))
    move = result.move
    uci = move.uci()
    return BestMoveResponse(
        from_square=uci[0:2],
        to_square=uci[2:4],
        uci=uci,
    )


@app.on_event("shutdown")
def shutdown_event():
    engine.quit()
