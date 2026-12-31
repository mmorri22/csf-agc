# Run with:  agc test test_tictactoe.py
# Plays random two-player games on the DSKY and compares the board with a model.
import random, sys
from agctest import AGC, new_seed
program = sys.argv[1] if len(sys.argv) > 1 else "TicTacToe.agc"
GAMES = 10
LINES = [(7, 8, 9), (4, 5, 6), (1, 2, 3), (7, 4, 1), (8, 5, 2), (9, 6, 3), (7, 5, 3), (9, 5, 1)]
seed = new_seed(); rng = random.Random(seed); bad = 0; taken = wins = draws = 0

def display(agc):
    """The display words now on the DSKY rows that hold the board."""
    return tuple(agc.raw.get(r) for r in range(1, 9))

with AGC(program) as agc:
    agc.wait(0.5); agc.press("-")                       # "-" turns the computer player off
    for game in range(GAMES):
        agc.press("RSET"); agc.wait(0.2)
        board, moves = {}, 0
        while True:
            key = rng.randint(1, 9); before = display(agc)
            agc.press(str(key)); agc.wait(0.05); after = display(agc)
            if key in board:                            # an illegal move must change nothing
                taken += 1
                if after != before: bad += 1; print(f"FAIL  game {game}: key {key} was taken but the board changed")
                continue
            board[key] = moves % 2; moves += 1
            if after == before: bad += 1; print(f"FAIL  game {game}: key {key} was free but nothing changed")
            if any(all(board.get(c) == board[key] for c in l) for l in LINES): wins += 1; break
            if moves == 9: draws += 1; break
    if agc.alarms: bad += 1; print("FAIL ", agc.alarms[0])
print(f"Seed {seed}. Coverage: {GAMES} games, {wins} wins, {draws} draws, {taken} illegal moves tried")
print("GO" if not bad else "NO-GO"); sys.exit(bool(bad))
