from kivy.app import App
from kivy.uix.widget import Widget
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.graphics import Color, Ellipse, Line, Rectangle
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.uix.label import Label
from kivy.core.text import Label as CoreLabel
import random, math

# Basic rules
BEATS = {"R": "S", "P": "R", "S": "P"}
KINDS = ["R","P","S"]
EMOJI = {"R": "🪨", "P": "📄", "S": "✂️"}

UI_HEIGHT = 125

class Agent:
    def __init__(self, kind, x, y, vx, vy, radius=18):
        self.kind = kind
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.radius = radius
        self.color = (1,1,1)
        if kind == 'R': self.color=(0.7,0.7,0.7)
        if kind == 'P': self.color=(0.9,0.9,0.5)
        if kind == 'S': self.color=(0.6,0.9,0.9)

class Wall:
    def __init__(self, x1,y1,x2,y2, thickness=6):
        self.x1,self.y1,self.x2,self.y2 = x1,y1,x2,y2
        self.thickness = thickness

class GameWidget(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.agents = []
        self.walls = []
        self.paused = False
        self.spawn_count = 6
        self.size_hint_y = None
        self._drag_start = None
        self.label = None
        Clock.schedule_interval(self.update, 1/60.)
        Window.bind(on_key_down=self._on_key_down)

    def on_size(self, *a):
        pass

    def add_agent(self, kind=None, pos=None):
        w,h = self.width, self.height
        if pos is None:
            x = random.uniform(30, w-30)
            y = random.uniform(UI_HEIGHT+30, h-30)
        else:
            x,y = pos
            if y < UI_HEIGHT + 20:
                y = UI_HEIGHT + 30
        kind = kind or random.choice(KINDS)
        angle = random.uniform(0, math.tau)
        speed = random.uniform(80, 140)
        vx = math.cos(angle)*speed
        vy = math.sin(angle)*speed
        a = Agent(kind, x, y, vx, vy)
        self.agents.append(a)

    def spawn_balanced(self, n):
        # spawn n agents with balanced kinds
        per = n // 3
        extra = n % 3
        seq = []
        for k in KINDS:
            seq += [k]*per
        for i in range(extra):
            seq.append(KINDS[i])
        random.shuffle(seq)
        for k in seq:
            self.add_agent(kind=k)

    def clear_agents(self):
        self.agents = []

    def on_touch_down(self, touch):
        if touch.y < UI_HEIGHT:
            return super().on_touch_down(touch)
        if 'shift' in touch.profile or touch.is_mouse_scrolling==False and touch.button=='left':
            # start wall drag (two-point)
            self._drag_start = (touch.x, touch.y)
        else:
            # spawn single
            self.add_agent(pos=(touch.x, touch.y))

    def on_touch_up(self, touch):
        if self._drag_start:
            x1,y1 = self._drag_start
            x2,y2 = touch.x, touch.y
            self.walls.append(Wall(x1,y1,x2,y2))
            self._drag_start = None

    def _on_key_down(self, window, key, scancode, codepoint, modifier):
        # space to pause
        if key == 32:
            self.paused = not self.paused
        if key == ord('r'):
            self.clear_agents()
        if key == ord('s'):
            for _ in range(self.spawn_count):
                self.add_agent()

    def update(self, dt):
        if self.paused: return
        w,h = self.width, self.height
        # step agents
        for a in list(self.agents):
            a.x += a.vx*dt
            a.y += a.vy*dt
            # boundary collision with top UI boundary
            if a.y - a.radius < UI_HEIGHT:
                a.y = UI_HEIGHT + a.radius
                a.vy = -a.vy*0.85
                a.vy += math.copysign(10, a.vy)
            # wall collisions
            for wall in self.walls:
                # point to segment distance
                px,py = a.x, a.y
                x1,y1,x2,y2 = wall.x1,wall.y1,wall.x2,wall.y2
                dx,dy = x2-x1, y2-y1
                if dx==0 and dy==0: continue
                t = ((px-x1)*dx + (py-y1)*dy) / (dx*dx + dy*dy)
                t = max(0,min(1,t))
                cx = x1 + t*dx
                cy = y1 + t*dy
                dist_sq = (px-cx)**2 + (py-cy)**2
                if dist_sq < (a.radius+wall.thickness/2)**2:
                    # simple reflection: reflect velocity over normal
                    nx = px-cx; ny = py-cy
                    norm = math.hypot(nx,ny) or 1
                    nx/=norm; ny/=norm
                    dot = a.vx*nx + a.vy*ny
                    a.vx = a.vx - 2*dot*nx
                    a.vy = a.vy - 2*dot*ny
                    a.vx *= 0.85; a.vy *= 0.85
                    # push out
                    push = (a.radius + wall.thickness/2) - math.sqrt(dist_sq)
                    a.x += nx*push; a.y += ny*push
            # screen edges
            if a.x - a.radius < 0:
                a.x = a.radius; a.vx = -a.vx*0.9
            if a.x + a.radius > w:
                a.x = w-a.radius; a.vx = -a.vx*0.9
            if a.y + a.radius > h:
                a.y = h-a.radius; a.vy = -a.vy*0.9
        # agent-agent interactions (RPS elimination on collision)
        for i in range(len(self.agents)):
            for j in range(i+1, len(self.agents)):
                a = self.agents[i]; b = self.agents[j]
                dx = a.x-b.x; dy = a.y-b.y
                d2 = dx*dx+dy*dy
                if d2 < (a.radius+b.radius)**2:
                    if BEATS[a.kind] == b.kind:
                        # a kills b
                        try: self.agents.remove(b)
                        except: pass
                    elif BEATS[b.kind] == a.kind:
                        try: self.agents.remove(a)
                        except: pass
                    else:
                        # bounce
                        a.vx, b.vx = b.vx*0.9, a.vx*0.9
                        a.vy, b.vy = b.vy*0.9, a.vy*0.9
        self.canvas.clear()
        with self.canvas:
            # draw UI background
            Color(0.14,0.14,0.14)
            Rectangle(pos=(0,0), size=(self.width, UI_HEIGHT))
            # draw border
            Color(0.4,0.4,0.4)
            Line(points=[0,UI_HEIGHT,self.width,UI_HEIGHT], width=2)
            # draw walls
            for wall in self.walls:
                Color(0.6,0.6,0.6)
                Line(points=[wall.x1, wall.y1, wall.x2, wall.y2], width=wall.thickness)
            # draw agents
            for a in self.agents:
                Color(*a.color)
                Ellipse(pos=(a.x-a.radius, a.y-a.radius), size=(a.radius*2, a.radius*2))
                # draw emoji or kind label using CoreLabel so it shows on Android
                try:
                    cl = CoreLabel(text=EMOJI.get(a.kind, a.kind), font_size=max(12, a.radius))
                    cl.refresh()
                    tex = cl.texture
                    Rectangle(texture=tex, pos=(a.x-tex.size[0]/2, a.y-tex.size[1]/2), size=tex.size)
                except Exception:
                    # fallback: nothing
                    pass
        # overlay text via parent layout (handled in App)

class RPSApp(App):
    def build(self):
        root = BoxLayout(orientation='vertical')
        top = BoxLayout(size_hint_y=None, height=UI_HEIGHT)
        self.game = GameWidget()
        # controls
        btn_spawn = Button(text='Spawn', size_hint_x=None, width=120)
        btn_spawn.bind(on_release=lambda *_: [self.game.add_agent() for _ in range(self.game.spawn_count)])
        btn_clear = Button(text='Clear', size_hint_x=None, width=120)
        btn_clear.bind(on_release=lambda *_: self.game.clear_agents())
        btn_pause = Button(text='Pause', size_hint_x=None, width=120)
        btn_pause.bind(on_release=lambda *_: setattr(self.game, 'paused', not self.game.paused))
        btn_bal = Button(text='Random Balanced', size_hint_x=None, width=160)
        btn_bal.bind(on_release=lambda *_: self.game.spawn_balanced(self.game.spawn_count))
        btn_dec = Button(text='-', size_hint_x=None, width=40)
        btn_inc = Button(text='+', size_hint_x=None, width=40)
        lbl_count = Label(text=str(self.game.spawn_count), size_hint_x=None, width=60)
        def dec(*_):
            self.game.spawn_count = max(1, self.game.spawn_count-1); lbl_count.text = str(self.game.spawn_count)
        def inc(*_):
            self.game.spawn_count = min(100, self.game.spawn_count+1); lbl_count.text = str(self.game.spawn_count)
        btn_dec.bind(on_release=dec)
        btn_inc.bind(on_release=inc)
        lbl = Label(text='RPS - touch to spawn; drag to draw wall', halign='left')
        top.add_widget(btn_spawn)
        top.add_widget(btn_bal)
        top.add_widget(btn_clear)
        top.add_widget(btn_pause)
        top.add_widget(btn_dec)
        top.add_widget(lbl_count)
        top.add_widget(btn_inc)
        top.add_widget(lbl)
        root.add_widget(top)
        root.add_widget(self.game)
        return root

if __name__ == '__main__':
    RPSApp().run()
