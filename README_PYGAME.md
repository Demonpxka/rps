# Pygame RPS Simulator

Run the Pygame-based Rock-Paper-Scissors elimination simulation.

Requirements:

- Python 3.8+
- pygame

Install:

```bash
pip install pygame
```

Run:

```bash
python "C:\Users\Heng Leaph\rps_pygame.py" --rocks 30 --papers 20 --scissors 20 --seed 1
```

Controls:

- `SPACE`: pause / resume
- `R`: reset
- `ESC`: quit

Notes:

- Agents are drawn as colored circles (R=red, P=blue, S=green).
- When two agents collide, the RPS rule removes the loser.
- The game ends when only one type remains; press `R` to restart.
