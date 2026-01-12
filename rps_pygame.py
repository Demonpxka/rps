#!/usr/bin/env python3
"""
Pygame Rock-Paper-Scissors Elimination

Run a real-time visual simulation where agents (rocks, papers, scissors)
move around the screen and eliminate each other on collision.

Controls:
 - ESC or window close: quit
 - SPACE: pause / resume
 - R: reset

Requirements:
 - Python 3.8+
 - pygame (install with `pip install pygame`)
"""
import argparse
import random
import sys
import math
from collections import Counter

try:
    import pygame
except Exception:
    pygame = None

BEATS = {"R": "S", "P": "R", "S": "P"}
EMOJI = {"R": "🪨", "P": "📄", "S": "✂️"}


class Wall:
    """Simple wall line segment"""
    def __init__(self, x1, y1, x2, y2, thickness=3):
        self.x1 = x1
        self.y1 = y1
        self.x2 = x2
        self.y2 = y2
        self.thickness = thickness
    
    def draw(self, surface):
        pygame.draw.line(surface, (150, 150, 150), (self.x1, self.y1), (self.x2, self.y2), self.thickness)
    
    def is_point_near(self, x, y, clearance=30):
        """Check if a point is too close to the wall"""
        # Calculate closest point on wall line segment to the given point
        x1, y1, x2, y2 = self.x1, self.y1, self.x2, self.y2
        dx = x2 - x1
        dy = y2 - y1
        if dx == 0 and dy == 0:
            return ((x - x1)**2 + (y - y1)**2)**0.5 < clearance
        
        t = max(0, min(1, ((x - x1) * dx + (y - y1) * dy) / (dx*dx + dy*dy)))
        closest_x = x1 + t * dx
        closest_y = y1 + t * dy
        dist = ((x - closest_x)**2 + (y - closest_y)**2)**0.5
        return dist < clearance


class Agent(pygame.sprite.Sprite):
    def __init__(self, kind, pos, vel, size=16):
        super().__init__()
        self.kind = kind
        self.size = size
        # Try to render emoji; fall back to colored circle with letter if emoji font not available
        surf_size = max(32, size * 3)
        self.image = pygame.Surface((surf_size, surf_size), pygame.SRCALPHA)
        emoji_char = EMOJI.get(kind, kind)
        try:
            # Prefer an emoji-capable system font on Windows
            font_name = None
            # Try common emoji-capable fonts
            for f in ("Segoe UI Emoji", "Segoe UI Symbol", "EmojiOne Mozilla", "Apple Color Emoji"):
                try:
                    test = pygame.font.SysFont(f, int(size * 1.6))
                    if test:
                        font_name = f
                        break
                except Exception:
                    continue
            if font_name is None:
                font = pygame.font.SysFont(None, int(size * 1.6))
            else:
                font = pygame.font.SysFont(font_name, int(size * 1.6))
            text_surf = font.render(emoji_char, True, (255, 255, 255))
            text_rect = text_surf.get_rect(center=(surf_size // 2, surf_size // 2))
            self.image.blit(text_surf, text_rect)
        except Exception:
            # Fallback: draw colored circle with letter
            color = {"R": (200, 60, 60), "P": (60, 60, 200), "S": (60, 180, 60)}[kind]
            pygame.draw.circle(self.image, color, (surf_size // 2, surf_size // 2), size)
            try:
                label = pygame.font.SysFont(None, int(size * 1.0)).render(kind, True, (240, 240, 240))
                lr = label.get_rect(center=(surf_size // 2, surf_size // 2))
                self.image.blit(label, lr)
            except Exception:
                pass

        self.rect = self.image.get_rect(center=pos)
        self.vel = pygame.math.Vector2(vel)
        self.radius = size // 2
        self.direction_timer = 0  # Frames to stick with current direction
        self.decision_vel = None  # Committed velocity direction

    def update(self, bounds):
        self.rect.x += int(self.vel.x)
        self.rect.y += int(self.vel.y)
        w, h = bounds
        if self.rect.left < 0:
            self.rect.left = 0
            self.vel.x *= -1
        if self.rect.right > w:
            self.rect.right = w
            self.vel.x *= -1
        if self.rect.top < 0:
            self.rect.top = 0
            self.vel.y *= -1
        if self.rect.bottom > h:
            self.rect.bottom = h
            self.vel.y *= -1


def make_agents(rocks, papers, scissors, width, height, size, speed, seed=None, stationary_ratio=0.0):
    if seed is not None:
        random.seed(seed)
    agents = pygame.sprite.Group()
    def rand_pos():
        return (random.randint(size, width - size), random.randint(size, height - size))

    def rand_vel():
        # Guarantee strong movement - minimum 1.0x speed, maximum 1.5x speed
        angle = random.uniform(0, 2 * math.pi)
        speed_val = random.uniform(speed * 1.0, speed * 1.5)
        return (speed_val * math.cos(angle), speed_val * math.sin(angle))

    def add(kind, n):
        for _ in range(n):
            vel = rand_vel()  # All agents always get velocity
            a = Agent(kind, rand_pos(), vel, size=size)
            a.mobile = True  # All are mobile
            agents.add(a)

    add('R', rocks)
    add('P', papers)
    add('S', scissors)
    return agents


def spawn_agents_avoiding_walls(agents, kinds, counts, walls, width, height, size, speed, stationary_ratio=0.0):
    """Spawn agents while avoiding walls - all mobile by default"""
    def rand_vel_simple():
        # Guarantee strong movement - minimum 1.0x speed, maximum 1.5x speed
        angle = random.uniform(0, 2 * math.pi)
        speed_val = random.uniform(speed * 1.0, speed * 1.5)
        return (speed_val * math.cos(angle), speed_val * math.sin(angle))
    
    def get_safe_pos(max_attempts=50):
        """Find a position not on any wall or UI area"""
        ui_height = 125  # UI area height
        for _ in range(max_attempts):
            x = random.randint(size, width - size)
            y = random.randint(ui_height + size, height - size)  # Avoid UI area
            # Check if position is safe from all walls
            safe = True
            for wall in walls:
                if wall.is_point_near(x, y, clearance=30):
                    safe = False
                    break
            if safe:
                return (x, y)
        # Fallback if no safe position found
        return (random.randint(size, width - size), random.randint(ui_height + size, height - size))
    
    for kind, count in zip(kinds, counts):
        for _ in range(count):
            vel = rand_vel_simple()  # Always give initial velocity
            a = Agent(kind, get_safe_pos(), vel, size=size)
            a.mobile = True  # All spawned agents are mobile
            agents.add(a)


def run_game(rocks=10, papers=10, scissors=10, width=800, height=600, size=14, speed=2.0, seed=None):
    if pygame is None:
        print('pygame is required. Install with: pip install pygame')
        return

    pygame.init()
    screen = pygame.display.set_mode((width, height))
    pygame.display.set_caption('RPS Elimination')
    clock = pygame.time.Clock()

    agents = make_agents(rocks, papers, scissors, width, height, size, speed, seed)

    font = pygame.font.SysFont(None, 24)
    paused = False
    stationary_ratio = 0.2
    detect_radius = 120
    click_debounce_timer = 0  # Debounce timer to prevent multiple spawns per click
    walls = []  # List of wall objects
    wall_drawing = False  # Are we currently drawing a wall?
    wall_start_pos = None  # Starting position of wall being drawn
    spawn_count = 5  # How many of each type to spawn with random spawn button

    while True:
        # Decrease debounce timer
        if click_debounce_timer > 0:
            click_debounce_timer -= 1
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    return
                if event.key == pygame.K_SPACE:
                    paused = not paused
                if event.key == pygame.K_r:
                    agents = make_agents(rocks, papers, scissors, width, height, size, speed, seed)
                if event.key == pygame.K_c:
                    walls = []  # Clear all walls
                if event.key == pygame.K_s:
                    # Spawn random agents with count input
                    try:
                        input_str = ""
                        print(f"Enter number of each type to spawn (current: {spawn_count}): ", end="", flush=True)
                        # Simple input handling - wait for number input from terminal
                        # For now, use a dialog or just increment
                        spawn_count = max(1, spawn_count)
                        spawn_agents_avoiding_walls(agents, ['R', 'P', 'S'], [spawn_count, spawn_count, spawn_count], walls, width, height, size, speed, stationary_ratio)
                    except Exception as e:
                        pass

        # UI handling
        mx, my = pygame.mouse.get_pos()
        # Use mouse button DOWN/UP for wall drawing with shift
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                mods = pygame.key.get_mods()
                if mods & pygame.KMOD_SHIFT:
                    # Start drawing wall
                    wall_drawing = True
                    wall_start_pos = event.pos
        
        if event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1:
                mods = pygame.key.get_mods()
                if wall_drawing and wall_start_pos:
                    # Finish drawing wall
                    wall_drawing = False
                    wall_end_pos = event.pos
                    if wall_start_pos != wall_end_pos:  # Only create if there's distance
                        walls.append(Wall(wall_start_pos[0], wall_start_pos[1], wall_end_pos[0], wall_end_pos[1]))
                    wall_start_pos = None
                elif click_debounce_timer == 0:
                    ex, ey = event.pos
                    # check top-left buttons
                    bx = 8
                    bw = 80
                    bh = 32
                    clicked_ui = False
                    
                    # Random Spawn button
                    spawn_rect = pygame.Rect(bx, 8, bw, bh)
                    if spawn_rect.collidepoint(ex, ey):
                        spawn_agents_avoiding_walls(agents, ['R', 'P', 'S'], [spawn_count, spawn_count, spawn_count], walls, width, height, size, speed, stationary_ratio)
                        clicked_ui = True
                        click_debounce_timer = 5
                    
                    # Clear button
                    clear_rect = pygame.Rect(bx + bw + 6, 8, bw, bh)
                    if clear_rect.collidepoint(ex, ey):
                        agents.empty()
                        clicked_ui = True
                        click_debounce_timer = 5
                    
                    # Pause toggle
                    pause_rect = pygame.Rect(bx + 2 * (bw + 6), 8, bw, bh)
                    if pause_rect.collidepoint(ex, ey):
                        paused = not paused
                        clicked_ui = True
                        click_debounce_timer = 5
                    
                    # +/- buttons for spawn count
                    count_y = 50
                    minus_rect = pygame.Rect(bx + 140, count_y, 30, 24)
                    if minus_rect.collidepoint(ex, ey):
                        spawn_count = max(1, spawn_count - 1)
                        clicked_ui = True
                        click_debounce_timer = 5
                    
                    plus_rect = pygame.Rect(bx + 210, count_y, 30, 24)
                    if plus_rect.collidepoint(ex, ey):
                        spawn_count = spawn_count + 1
                        clicked_ui = True
                        click_debounce_timer = 5

        if not paused:
            # simple AI: chase prey, flee predators, wander otherwise
            sprites = agents.sprites()
            for a in sprites:
                if not getattr(a, 'mobile', True):
                    continue
                # find nearest prey and predator
                prey = None
                pred = None
                prey_dist = pred_dist = 1e9
                for b in sprites:
                    if a is b:
                        continue
                    dx = b.rect.centerx - a.rect.centerx
                    dy = b.rect.centery - a.rect.centery
                    d2 = dx*dx + dy*dy
                    if d2 < prey_dist and BEATS[a.kind] == b.kind:
                        prey = b
                        prey_dist = d2
                    if d2 < pred_dist and BEATS[b.kind] == a.kind:
                        pred = b
                        pred_dist = d2

                # Decrease direction timer
                a.direction_timer -= 1
                if a.direction_timer <= 0:
                    a.decision_vel = None

                # convert squared distances
                target_vel = None
                if pred is not None and pred_dist <= detect_radius*detect_radius:
                    # flee - move away from predator
                    vx = a.rect.centerx - pred.rect.centerx
                    vy = a.rect.centery - pred.rect.centery
                    target_vel = pygame.math.Vector2(vx, vy)
                elif prey is not None and prey_dist <= detect_radius*detect_radius:
                    # chase - move toward prey
                    vx = prey.rect.centerx - a.rect.centerx
                    vy = prey.rect.centery - a.rect.centery
                    target_vel = pygame.math.Vector2(vx, vy)
                
                # Smooth velocity transitions with commitment
                if target_vel is not None:
                    if target_vel.length() == 0:
                        target_vel = pygame.math.Vector2(random.uniform(-1,1), random.uniform(-1,1))
                    target_vel.scale_to_length(speed)
                    
                    # If no committed direction or time expired, make a new decision
                    if a.decision_vel is None:
                        # Commit to this direction for 15 frames (1/4 second at 60fps)
                        a.decision_vel = target_vel
                        a.direction_timer = 15
                    
                    # Use committed direction
                    a.vel = a.decision_vel
                else:
                    # wander - add small random nudges for smooth wandering
                    a.vel += pygame.math.Vector2(random.uniform(-0.2,0.2), random.uniform(-0.2,0.2))
                    if a.vel.length() > speed:
                        a.vel.scale_to_length(speed)
                    elif a.vel.length() < speed * 0.7:
                        # Maintain minimum speed
                        a.vel.scale_to_length(speed * 0.8)

            agents.update((width, height))

            # Handle UI boundary collision - agents can't go into UI area
            ui_boundary = 125
            for agent in agents.sprites():
                ax, ay = agent.rect.centerx, agent.rect.centery
                collision_dist = agent.radius + 2
                
                if ay - collision_dist < ui_boundary:
                    # Push agent down from UI boundary
                    agent.rect.centery = ui_boundary + collision_dist
                    
                    # Reflect velocity - bounce off the horizontal boundary
                    if agent.vel.y < 0:
                        agent.vel.y = -agent.vel.y * 0.85
                    
                    agent.vel.y += speed * 0.2  # Small force to push away

            # Handle wall collisions - simple bounce physics
            for agent in agents.sprites():
                for wall in walls:
                    # Collision: if agent touches wall, bounce and change direction
                    x1, y1, x2, y2 = wall.x1, wall.y1, wall.x2, wall.y2
                    ax, ay = agent.rect.centerx, agent.rect.centery
                    
                    # Calculate closest point on wall line segment
                    dx = x2 - x1
                    dy = y2 - y1
                    if dx == 0 and dy == 0:
                        continue
                    
                    t = max(0, min(1, ((ax - x1) * dx + (ay - y1) * dy) / (dx*dx + dy*dy)))
                    closest_x = x1 + t * dx
                    closest_y = y1 + t * dy
                    
                    dist_sq = (ax - closest_x)**2 + (ay - closest_y)**2
                    collision_dist = agent.radius + wall.thickness + 2
                    
                    if dist_sq < collision_dist**2:
                        dist = dist_sq**0.5
                        if dist > 0:
                            # Calculate normal to wall (perpendicular)
                            nx = (ax - closest_x) / dist
                            ny = (ay - closest_y) / dist
                        else:
                            nx = 1
                            ny = 0
                        
                        # Push agent away from wall
                        push_dist = collision_dist - dist + 3
                        agent.rect.centerx += nx * push_dist
                        agent.rect.centery += ny * push_dist
                        
                        # Reflect velocity - bounce effect with less damping for smoother movement
                        dot = agent.vel.x * nx + agent.vel.y * ny
                        if dot < 0:  # Only reflect if moving into wall
                            agent.vel.x = (agent.vel.x - 2 * dot * nx) * 0.85
                            agent.vel.y = (agent.vel.y - 2 * dot * ny) * 0.85
                        
                        # Add small force perpendicular to wall to escape stuck positions
                        agent.vel.x += nx * speed * 0.2
                        agent.vel.y += ny * speed * 0.2

            # Detect collisions and resolve
            collisions = pygame.sprite.groupcollide(agents, agents, False, False, pygame.sprite.collide_circle)
            processed = set()
            for a, coll in collisions.items():
                for b in coll:
                    if a is b:
                        continue
                    if not a.alive() or not b.alive():
                        continue
                    pair = tuple(sorted((id(a), id(b))))
                    if pair in processed:
                        continue
                    processed.add(pair)
                    if a.kind == b.kind:
                        continue
                    if BEATS[a.kind] == b.kind:
                        b.kill()
                    else:
                        a.kill()

        screen.fill((20, 20, 20))
        agents.draw(screen)
        
        # Draw walls
        for wall in walls:
            wall.draw(screen)
        
        # Draw wall currently being drawn
        if wall_drawing and wall_start_pos:
            pygame.draw.line(screen, (100, 200, 100), wall_start_pos, pygame.mouse.get_pos(), 3)

        # Draw UI background and border
        ui_bg_rect = pygame.Rect(0, 0, width, 125)
        pygame.draw.rect(screen, (35, 35, 35), ui_bg_rect)
        pygame.draw.line(screen, (100, 100, 100), (0, 125), (width, 125), 2)

        # Draw UI buttons
        bx = 8
        bw = 80
        bh = 32
        
        # Random Spawn button
        spawn_rect = pygame.Rect(bx, 8, bw, bh)
        pygame.draw.rect(screen, (60, 100, 60), spawn_rect)
        pygame.draw.rect(screen, (80, 140, 80), spawn_rect, 2)
        spawn_text = font.render('Spawn', True, (220, 220, 220))
        spawn_text_rect = spawn_text.get_rect(center=(spawn_rect.centerx, spawn_rect.centery))
        screen.blit(spawn_text, spawn_text_rect)
        
        # Clear button
        clear_rect = pygame.Rect(bx + bw + 6, 8, bw, bh)
        pygame.draw.rect(screen, (100, 40, 40), clear_rect)
        pygame.draw.rect(screen, (140, 60, 60), clear_rect, 2)
        clear_text = font.render('Clear', True, (220, 220, 220))
        clear_text_rect = clear_text.get_rect(center=(clear_rect.centerx, clear_rect.centery))
        screen.blit(clear_text, clear_text_rect)
        
        # Pause toggle
        pause_rect = pygame.Rect(bx + 2 * (bw + 6), 8, bw, bh)
        pygame.draw.rect(screen, (40, 60, 100), pause_rect)
        pygame.draw.rect(screen, (60, 100, 150), pause_rect, 2)
        pause_text = font.render('Pause' if not paused else 'Resume', True, (220, 220, 220))
        pause_text_rect = pause_text.get_rect(center=(pause_rect.centerx, pause_rect.centery))
        screen.blit(pause_text, pause_text_rect)
        
        # Spawn count controls
        count_y = 50
        count_text = font.render(f'Count: {spawn_count}', True, (220, 220, 220))
        screen.blit(count_text, (bx, count_y))
        
        minus_rect = pygame.Rect(bx + 140, count_y, 30, 24)
        pygame.draw.rect(screen, (40, 40, 40), minus_rect)
        pygame.draw.rect(screen, (80, 80, 80), minus_rect, 1)
        screen.blit(font.render('-', True, (220, 220, 220)), (minus_rect.x+8, minus_rect.y+4))
        
        count_display_rect = pygame.Rect(bx + 175, count_y, 30, 24)
        pygame.draw.rect(screen, (30, 30, 30), count_display_rect)
        pygame.draw.rect(screen, (80, 80, 80), count_display_rect, 1)
        screen.blit(font.render(str(spawn_count), True, (220, 220, 220)), (count_display_rect.x+9, count_display_rect.y+4))
        
        plus_rect = pygame.Rect(bx + 210, count_y, 30, 24)
        pygame.draw.rect(screen, (40, 40, 40), plus_rect)
        pygame.draw.rect(screen, (80, 80, 80), plus_rect, 1)
        screen.blit(font.render('+', True, (220, 220, 220)), (plus_rect.x+8, plus_rect.y+4))

        # Draw counts and settings
        counts = Counter([s.kind for s in agents.sprites()])
        info = f"R: {counts.get('R',0)}  P: {counts.get('P',0)}  S: {counts.get('S',0)}"
        txt = font.render(info, True, (230, 230, 230))
        screen.blit(txt, (bx, 85))
        
        controls = "SPACE: pause  |  R: reset  |  C: clear walls  |  Shift+drag: draw"
        screen.blit(font.render(controls, True, (180,180,180)), (bx, 100))

        # Check for end condition
        kinds = set([s.kind for s in agents.sprites()])
        if len(kinds) <= 1 and not paused:
            if len(kinds) == 1:
                winner = next(iter(kinds))
                win_text = f"Winner: { {'R':'Rocks','P':'Papers','S':'Scissors'}[winner]}"
            else:
                win_text = "No survivors"
            wtxt = font.render(win_text + " (press R to restart)", True, (255, 220, 80))
            screen.blit(wtxt, (8, 36))

        pygame.display.flip()
        clock.tick(60)


def main():
    parser = argparse.ArgumentParser(description='Pygame RPS elimination')
    parser.add_argument('--rocks', type=int, default=10)
    parser.add_argument('--papers', type=int, default=10)
    parser.add_argument('--scissors', type=int, default=10)
    parser.add_argument('--width', type=int, default=900)
    parser.add_argument('--height', type=int, default=700)
    parser.add_argument('--size', type=int, default=16, help='agent size in pixels')
    parser.add_argument('--speed', type=float, default=2.0, help='max initial speed')
    parser.add_argument('--seed', type=int, default=None)
    args = parser.parse_args()

    run_game(args.rocks, args.papers, args.scissors, args.width, args.height, args.size, args.speed, args.seed)


if __name__ == '__main__':
    main()
