#!/usr/bin/env python3
"""
RPS Simulator (Windows copy)

Simulates battles between a set number of Rocks, Papers and Scissors.
Each battle randomly picks two items; the loser is removed. Ties do nothing.
Stops when only one type remains or after a safety max number of steps.
"""
import argparse
import random
from collections import Counter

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


def main():
    parser = argparse.ArgumentParser(description="Simulate battles between Rocks, Papers, and Scissors")
    parser.add_argument("--rocks", type=int, default=5, help="Initial number of Rocks")
    parser.add_argument("--papers", type=int, default=5, help="Initial number of Papers")
    parser.add_argument("--scissors", type=int, default=5, help="Initial number of Scissors")
    parser.add_argument("--seed", type=int, default=None, help="Random seed for reproducibility")
    parser.add_argument("--show-battles", action="store_true", help="Print each battle as it happens")
    args = parser.parse_args()

    counts, steps, history = simulate(args.rocks, args.papers, args.scissors, seed=args.seed, show_battles=args.show_battles)

    print("\nSimulation finished")
    print(f"Steps run: {steps}")
    print("Final counts:")
    print(f"  Rocks: {counts.get('R', 0)}")
    print(f"  Papers: {counts.get('P', 0)}")
    print(f"  Scissors: {counts.get('S', 0)}")

    # Determine winner types
    remaining = [(k, v) for k, v in counts.items() if v > 0]
    if not remaining:
        print("No items remain (all eliminated or max steps reached)")
    elif len(remaining) == 1:
        t, v = remaining[0]
        name = {"R": "Rocks", "P": "Papers", "S": "Scissors"}[t]
        print(f"Winner: {name} (count {v})")
    else:
        print("No single winner; multiple types remain")


if __name__ == "__main__":
    main()
