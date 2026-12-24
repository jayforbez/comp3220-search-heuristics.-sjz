# COMP3220 Track B: Tic-Tac-Toe experiment on published code

Compares full minimax, DL-Heuristic (depth-limited minimax with a heuristic)
and DL-Null (the same depth limit with no knowledge, the control).

## Run it
1. Install Python 3.9 or newer.
2. `pip install matplotlib`
3. `python run_experiment.py` (a minute or two)

Table 2, Figures 1 and 2 and `run_info.txt` are written to `results/`.

## What is published and what is ours
| File | Origin |
|---|---|
| `aima_published.py` | Copied unchanged from github.com/aimacode/aima-python, commit 98a0908, MIT licence. Links to the exact lines are in the file. |
| `run_experiment.py` | Our addition, drafted with Claude (Anthropic): the agents and the two experiments. |
| `save_results.py` | Our addition, drafted with Claude (Anthropic): the table and charts only. |

Our additions: a position counter, the DL-Null evaluation (always 0), the
division of the heuristic by 100, move grading, the games, and the output.

The division is needed because the published heuristic can reach 10 while the
published game scores a win as 1. Unscaled, the agent can prefer a promising
position to an actual win.

Heuristic (from X's side): 3*X2 + X1 - (3*O2 + O1), where Xn is the number of
lines with exactly n X's and no O.
