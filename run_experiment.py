"""
COMP3220 Track B: full minimax, DL-Heuristic and DL-Null on Tic-Tac-Toe.
The game, search and heuristic are published code (aima_published.py).
The table and charts are made by save_results.py.
Run:  python run_experiment.py
"""
import math
import random
import time

from aima_published import TicTacToe, linear_eval, minimax_value
from save_results import save_results


# ---------- 1. The game, with a counter ----------
class CountingTicTacToe(TicTacToe):
    """The published game, plus a count of the positions the search visits."""
    visited = 0

    def terminal_test(self, state):       # minimax calls this once per position
        self.visited += 1
        return super().terminal_test(state)


game = CountingTicTacToe()


# ---------- 2. The two ways to score a cut-off position ----------
def heuristic_for(player):
    """DL-Heuristic: count open lines. Divided by 100 so it never beats a real win (1)."""
    if player == "X":
        return lambda state: linear_eval(state) / 100
    return lambda state: -linear_eval(state) / 100


def null_for(player):
    """DL-Null (the control): always 0."""
    return lambda state: 0


# ---------- 3. The three agents: name, scoring method, depth limit ----------
AGENTS = [("Full minimax", null_for, math.inf)]   # never cut off, so never uses its scoring
AGENTS += [(f"DL-Heuristic({d})", heuristic_for, d) for d in range(1, 9)]
AGENTS += [(f"DL-Null({d})", null_for, d) for d in range(1, 9)]


def decide(state, scoring, depth):
    """Score every legal move with minimax and return the best ones (ties included)."""
    player = state.to_move
    scores = {}
    for move in state.moves:
        after = game.result(state, move)
        scores[move] = minimax_value(game, after, player, depth - 1, scoring(player))
    best = max(scores.values())
    return [move for move in scores if scores[move] == best]


# ---------- 4. The answer key, used only for grading ----------
def key(state):
    return frozenset(state.board.items())


def is_over(state):
    return state.utility != 0 or not state.moves


true_value = {}     # position -> 1 if X wins with perfect play, 0 draw, -1 if O wins
positions = []      # every position where a move can be made


def solve(state):
    """Fill in the answer key for this position and everything after it."""
    if key(state) not in true_value:
        if is_over(state):
            true_value[key(state)] = state.utility
        else:
            positions.append(state)
            values = [solve(game.result(state, move)) for move in state.moves]
            true_value[key(state)] = max(values) if state.to_move == "X" else min(values)
    return true_value[key(state)]


def optimal_moves(state):
    """The moves that keep the true value of the position."""
    return [move for move in state.moves
            if true_value[key(game.result(state, move))] == true_value[key(state)]]


# ---------- 5. Experiment 1: one decision in every position ----------
def run_positions(scoring, depth):
    choices, quality = {}, 0
    game.visited = 0
    seconds = 0
    for state in positions:
        start = time.perf_counter()
        best = decide(state, scoring, depth)
        seconds += time.perf_counter() - start
        game.visited += 1                 # the current position itself
        if state == game.initial:
            opening_nodes = game.visited
        choices[key(state)] = best
        good = optimal[key(state)]
        quality += sum(move in good for move in best) / len(best)
    n = len(positions)
    return choices, [opening_nodes, round(game.visited / n, 1),
                     round(1000 * seconds / n, 3), round(100 * quality / n, 1)]


# ---------- 6. Experiment 2: full games ----------
def run_games(choices, opponent, n):
    """Play n games, as X in the first half and O in the second. Returns win, draw, loss %."""
    rng = random.Random(3220)
    wins = draws = losses = 0
    for i in range(n):
        side = "X" if i < n // 2 else "O"
        state = game.initial
        while not is_over(state):
            if state.to_move == side:
                options = choices[key(state)]
            elif opponent == "random":
                options = state.moves
            else:
                options = optimal[key(state)]
            state = game.result(state, rng.choice(options))
        result = game.utility(state, side)
        wins += result == 1
        draws += result == 0
        losses += result == -1
    return [round(100 * count / n, 1) for count in (wins, draws, losses)]


# ---------- 7. Run everything ----------
solve(game.initial)
optimal = {key(state): optimal_moves(state) for state in positions}
print("Legal positions:", len(true_value), " non-terminal:", len(positions))   # 5478 and 4520

table = {}
for name, scoring, depth in AGENTS:
    choices, measures = run_positions(scoring, depth)
    table[name] = (measures + run_games(choices, "random", 1000)
                   + run_games(choices, "perfect", 200))
    print(name, table[name], flush=True)

save_results(table, len(true_value), len(positions))
