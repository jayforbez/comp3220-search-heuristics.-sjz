"""Saves the table, the two charts and the system details. No experiment logic here."""
import csv
import os
import platform

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HEADER = ["Agent", "Nodes, opening move", "Mean nodes", "Mean ms", "Optimal-move rate %",
          "Random: win %", "draw %", "loss %", "Perfect: win %", "draw %", "loss %"]


def line_chart(filename, ylabel, lines, log=False):
    plt.figure(figsize=(6.5, 4.3))
    for label, style, values in lines:
        plt.plot(range(1, 9), values, style, label=label)
    if log:
        plt.yscale("log")
    plt.xlabel("Depth limit (plies)")
    plt.ylabel(ylabel)
    plt.legend(fontsize=8)
    plt.savefig(filename, dpi=200, bbox_inches="tight")
    plt.close()


def save_results(table, legal, non_terminal):
    os.makedirs("results", exist_ok=True)

    with open("results/run_info.txt", "w") as f:
        f.write(f"Python {platform.python_version()}, {platform.platform()}\n"
                f"Legal positions: {legal}, non-terminal: {non_terminal}\n")

    with open("results/table2.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(HEADER)
        for name in table:
            writer.writerow([name] + table[name])

    def column(agent, i):
        return [table[f"{agent}({d})"][i] for d in range(1, 9)]

    full = table["Full minimax"]
    line_chart("results/figure1_nodes.png", "Nodes visited per decision (log scale)", [
        ("Depth-limited, opening move", "bo-", column("DL-Heuristic", 0)),
        ("Full minimax, opening move", "b--", [full[0]] * 8),
        ("Depth-limited, mean of all positions", "rs-", column("DL-Heuristic", 1)),
        ("Full minimax, mean of all positions", "r--", [full[1]] * 8)], log=True)
    line_chart("results/figure2_quality.png", "Optimal-move rate (%)", [
        ("DL-Heuristic", "bo-", column("DL-Heuristic", 3)),
        ("DL-Null (control)", "rs--", column("DL-Null", 3))])
    print("Done. Files are in the results folder.")
