#!/usr/bin/env python3
"""
Visual RPS Simulator

Run with `--visualize` to see an animated scatter of agents.
If matplotlib is not installed, the script will instruct how to install it.
"""
import argparse
import random
from collections import Counter
from typing import List, Tuple

BEATS = {"R": "S", "P": "R", "S": "P"}


def simulate(rocks: int, papers: int, scissors: int, seed=None, show_battles=False, max_steps=500000):
    items = ["R"] * rocks + ["P"] * papers + ["S"] * scissors
    if seed is not None:
        random.seed(seed)

    steps = 0
    no_change_count = 0
    max_no_change = 20000

    history = []

    if len(items) < 2:
        return Counter(items), steps, history

    while steps < max_steps:
        types = set(items)
        if len(types) <= 1:
            break

        a_idx, b_idx = random.sample(range(len(items)), 2)
        a = items[a_idx]
        b = items[b_idx]

        if a == b:
            no_change_count += 1
            steps += 1
            if no_change_count >= max_no_change:
                break
            continue

        # determine winner and remove loser
        if BEATS[a] == b:
            winner, loser_idx = a, b_idx
        else:
            winner, loser_idx = b, a_idx

        loser = items.pop(loser_idx)
        history.append((a, b, winner))
        no_change_count = 0
        steps += 1

        if show_battles:
            print(f"Battle {steps}: {a} vs {b} -> {winner} wins (removed {loser})")

    return Counter(items), steps, history


def visualize_simulation(rocks: int, papers: int, scissors: int, seed=None, interval_ms: int = 200, max_steps=500000):
    try:
        import matplotlib.pyplot as plt
    except Exception as e:
        raise RuntimeError("matplotlib is required for visualization: pip install matplotlib") from e

    if seed is not None:
        random.seed(seed)

    items: List[dict] = []
    for _ in range(rocks):
        items.append({"type": "R", "pos": (random.random(), random.random())})
    for _ in range(papers):
        items.append({"type": "P", "pos": (random.random(), random.random())})
    for _ in range(scissors):
        items.append({"type": "S", "pos": (random.random(), random.random())})

    color_map = {"R": "red", "P": "blue", "S": "green"}

    fig, ax = plt.subplots(figsize=(6, 6))
    ax.set_title("RPS Elimination Simulation")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    scatter = None

    steps = 0
    no_change_count = 0
    max_no_change = 20000

    def draw_items(highlight: Tuple[int, int] = None):
        nonlocal scatter
        xs = [p["pos"][0] for p in items]
        ys = [p["pos"][1] for p in items]
        cols = [color_map[p["type"]] for p in items]
        if scatter is None:
            scatter = ax.scatter(xs, ys, c=cols, s=80)
        else:
            scatter.set_offsets(list(zip(xs, ys)))
            scatter.set_color(cols)
        if highlight is not None and 0 <= highlight[0] < len(items) and 0 <= highlight[1] < len(items):
            a = items[highlight[0]]
            b = items[highlight[1]]
            ax.plot([a["pos"][0], b["pos"][0]], [a["pos"][1], b["pos"][1]], color="k", linewidth=0.8)

    plt.ion()
    draw_items()
    plt.show()

    while steps < max_steps:
        types = set([p["type"] for p in items])
        if len(types) <= 1:
            break

        a_idx, b_idx = random.sample(range(len(items)), 2)
        a = items[a_idx]["type"]
        b = items[b_idx]["type"]

        if a == b:
            no_change_count += 1
            steps += 1
            if no_change_count >= max_no_change:
                break
            draw_items((a_idx, b_idx))
            plt.pause(interval_ms / 1000.0)
            ax.lines.clear()
            continue

        if BEATS[a] == b:
            winner, loser_idx = a, b_idx
        else:
            winner, loser_idx = b, a_idx

        # remove loser
        items.pop(loser_idx)
        steps += 1
        no_change_count = 0

        draw_items((a_idx, b_idx))
        plt.pause(interval_ms / 1000.0)
        ax.lines.clear()

    plt.ioff()
    draw_items()
    plt.show(block=True)

    final_counts = Counter([p["type"] for p in items])
    return final_counts, steps, None


def main():
    parser = argparse.ArgumentParser(description="Visual RPS Simulator")
    parser.add_argument("--rocks", type=int, default=5)
    parser.add_argument("--papers", type=int, default=5)
    parser.add_argument("--scissors", type=int, default=5)
    parser.add_argument("--seed", type=int, default=None)
    parser.add_argument("--show-battles", action="store_true")
    parser.add_argument("--visualize", action="store_true", help="Show an animated visualization (requires matplotlib)")
    parser.add_argument("--interval", type=int, default=200, help="Visualization frame interval in ms")
    args = parser.parse_args()

    if args.visualize:
        counts, steps, _ = visualize_simulation(args.rocks, args.papers, args.scissors, seed=args.seed, interval_ms=args.interval)
    else:
        counts, steps, _ = simulate(args.rocks, args.papers, args.scissors, seed=args.seed, show_battles=args.show_battles)

    print("\nSimulation finished")
    print(f"Steps run: {steps}")
    print("Final counts:")
    print(f"  Rocks: {counts.get('R', 0)}")
    print(f"  Papers: {counts.get('P', 0)}")
    print(f"  Scissors: {counts.get('S', 0)}")


if __name__ == "__main__":
    main()
