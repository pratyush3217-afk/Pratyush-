"""BHAG SAMEER BHAG! - Stage 1. Run: python main.py"""
import math, random, struct, wave
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageOps, ImageStat
from ursina import *
from ursina.shaders import basic_lighting_shader

ROOT = Path(__file__).parent
FACES = ROOT / "assets" / "characters"
SOUNDS = ROOT / "assets" / "sounds"
SCORE = ROOT / "highscore.txt"
FACES.mkdir(parents=True, exist_ok=True)
SOUNDS.mkdir(parents=True, exist_ok=True)
LANES = (-2.5, 0, 2.5)
rgb = color.rgb32

app = Ursina(title="BHAG SAMEER BHAG!", borderless=False, development_mode=False)
window.color = rgb(120, 185, 235)
window.exit_button.enabled = False
camera.position = (0, 6.5, -13)
camera.rotation_x = 17
camera.fov = 65

missing = []

def face_texture(stem):
    """Returns (texture, skin colour). The photo's edges fade into the skin colour."""
    for ext in (".webp", ".jpg", ".jpeg", ".png"):
        p = FACES / (stem + ext)
        if p.exists():
            img = ImageOps.exif_transpose(Image.open(p)).convert("RGB")
            img = ImageOps.fit(img, (512, 512), centering=(0.5, 0.35))
            skin = tuple(int(v) for v in ImageStat.Stat(img.crop((150, 220, 360, 330))).median)
            mask = Image.new("L", img.size, 0)
            ImageDraw.Draw(mask).ellipse((45, 5, 467, 507), fill=255)
            mask = mask.filter(ImageFilter.GaussianBlur(16))
            img = Image.composite(img, Image.new("RGB", img.size, skin), mask)
            return Texture(img.convert("RGBA")), rgb(*skin)
    missing.append(stem)
    img = Image.new("RGBA", (256, 256), (190, 135, 100, 255))
    ImageDraw.Draw(img).text((90, 120), "NO PHOTO", fill=(0, 0, 0, 255))
    return Texture(img), rgb(190, 135, 100)

runner_tex, runner_skin = face_texture("runner_face")
chaser_tex, chaser_skin = face_texture("chaser_face")

def box(parent, col, pos, size):
    return Entity(parent=parent, model="cube", color=col, position=pos,
                  scale=size, shader=basic_lighting_shader)

def face_mesh(r=0.47, span=62, n=12):
    """A curved patch on the front of the head that carries the photo."""
    verts, uvs, tris = [], [], []
    for j in range(n + 1):
        for i in range(n + 1):
            u, v = i / n, j / n
            yaw = math.radians((0.5 - u) * 2 * span)
            pitch = math.radians((v - 0.5) * 2 * span)
            verts.append((r * math.sin(yaw) * math.cos(pitch), r * math.sin(pitch),
                          r * math.cos(yaw) * math.cos(pitch)))
            uvs.append((u, v))
    for j in range(n):
        for i in range(n):
            a = j * (n + 1) + i
            tris += [(a, a + 1, a + n + 2), (a, a + n + 2, a + n + 1)]
    return Mesh(vertices=verts, triangles=tris, uvs=uvs)

class Person(Entity):
    def __init__(self, shirt, pants, tex, skin):
        super().__init__()
        self.body = Entity(parent=self)
        box(self.body, shirt, (0, 1.4, 0), (0.8, 0.9, 0.45))
        self.head = Entity(parent=self.body, y=2.45, scale=1.35)
        for col, pos, s in ((skin, (0, 0, 0), 0.9), (rgb(25, 18, 15), (0, 0.1, -0.07), 0.9)):
            Entity(parent=self.head, model="sphere", color=col, position=pos, scale=s)
        Entity(parent=self.head, model=face_mesh(), texture=tex, double_sided=True)
        self.legs, self.arms = [], []
        for side in (-1, 1):
            leg = Entity(parent=self.body, position=(side * 0.22, 0.95, 0))
            box(leg, pants, (0, -0.42, 0), (0.3, 0.85, 0.32))
            box(leg, rgb(240, 240, 240), (0, -0.86, 0.08), (0.32, 0.18, 0.5))
            arm = Entity(parent=self.body, position=(side * 0.55, 1.75, 0))
            box(arm, shirt, (0, -0.2, 0), (0.24, 0.45, 0.26))
            box(arm, skin, (0, -0.6, 0), (0.18, 0.4, 0.2))
            self.legs.append(leg)
            self.arms.append(arm)

    def run(self, t):
        swing = math.sin(t) * 48
        for k, side in enumerate((1, -1)):
            self.legs[k].rotation_x = swing * side
            self.arms[k].rotation_x = -swing * side

# ---------- world ----------
Entity(model="cube", color=rgb(105, 135, 80), position=(0, -0.7, 60), scale=(70, 0.4, 170))
Entity(model="cube", color=rgb(100, 88, 76), position=(0, -0.3, 60), scale=(8.4, 0.5, 170))
for side in (-1, 1):
    Entity(model="cube", color=rgb(150, 145, 138), position=(side * 5.6, 0, 60), scale=(2.6, 0.7, 170))
    Entity(model="cube", color=rgb(245, 200, 30), position=(side * 4.4, 0.37, 60), scale=(0.2, 0.05, 170))
for x in LANES:
    for dx in (-0.65, 0.65):
        Entity(model="cube", color=rgb(185, 190, 200), position=(x + dx, 0.03, 60), scale=(0.12, 0.14, 170))

scroll = []  # (entity, loop length)
for i in range(60):
    scroll.append((box(scene, rgb(65, 45, 32), (0, -0.03, i * 2 - 15), (7.8, 0.08, 0.6)), 120))
walls = [(180, 85, 60), (225, 180, 105), (90, 135, 165), (150, 110, 150), (85, 150, 125)]
for side in (-1, 1):
    for i in range(10):
        b = Entity(position=(side * random.uniform(11, 13), 0, i * 12 - 10))
        h = random.uniform(6, 13)
        box(b, rgb(*random.choice(walls)), (0, h / 2, 0), (6, h, 9))
        box(b, rgb(70, 55, 50), (0, h + 0.2, 0), (6.4, 0.4, 9.4))
        for y in range(2, int(h), 3):
            box(b, rgb(45, 65, 95), (-side * 3.02, y, 0), (0.1, 1.3, 7))
        scroll.append((b, 120))
    for i in range(6):
        p = Entity(position=(side * 6.3, 0, i * 20))
        box(p, rgb(55, 60, 65), (0, 2.5, 0), (0.18, 5, 0.18))
        box(p, rgb(255, 230, 140), (-side * 0.5, 5, 0), (1.1, 0.25, 0.4))
        if i % 3 == 0:  # railway signal
            box(p, rgb(30, 30, 30), (0, 3.6, -0.2), (0.5, 1, 0.3))
            box(p, rgb(40, 220, 80), (0, 3.8, -0.38), (0.25, 0.25, 0.1))
        scroll.append((p, 120))

runner = Person(rgb(175, 125, 45), rgb(35, 40, 60), runner_tex, runner_skin)
chaser = Person(rgb(210, 45, 45), rgb(60, 50, 40), chaser_tex, chaser_skin)

# ---------- sound (original, generated on first run) ----------
def tone(name, freqs, length=0.08):
    p = SOUNDS / f"{name}.wav"
    if not p.exists():
        with wave.open(str(p), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(22050)
            n = int(22050 * length)
            for f in freqs:
                w.writeframes(b"".join(struct.pack("<h", int(
                    9000 * (1 - i / n) * math.sin(2 * math.pi * f * i / 22050))) for i in range(n)))
    return Audio(name, autoplay=False)

sfx = {"coin": tone("s_coin", (990, 1320)), "jump": tone("s_jump", (300, 450, 600), 0.05),
       "hit": tone("s_hit", (160, 100), 0.15), "over": tone("s_over", (440, 370, 310, 220), 0.25)}

# ---------- UI ----------
hud = Text(position=window.top_left + Vec2(0.02, -0.02), scale=1.3)
Text("BHAG SAMEER BHAG!", position=(0, 0.47), origin=(0, 0), scale=2, color=color.yellow)
msg = Text("", position=(0, 0.34), origin=(0, 0), scale=1.7, color=color.white)
Text("A/D: lane   SPACE: jump   S: slide   P: pause   R: restart   ESC: exit",
     position=(0, -0.47), origin=(0, 0), scale=0.9)
for tex, y in ((runner_tex, -0.08), (chaser_tex, -0.2)):
    Entity(parent=camera.ui, model="quad", texture=tex, scale=0.1,
           position=window.top_right + Vec2(-0.08, y))
panel = Entity(parent=camera.ui, model="quad", color=color.rgba32(15, 10, 30, 225),
               scale=(1, 0.55), z=1, enabled=False)
end_text = Text("", origin=(0, 0), position=(0, 0.02), scale=1.6, z=-1, enabled=False)

CHASE = ["BHAAG SAMEER BHAAG!", "PAKADNE WALA HOON!", "AB KAHAN BHAGEGA?",
         "SAMEER, RUK JA!", "TOO SLOW BRO!"]
OUCH = ["ARRE BHAI, DEKH KE!", "AANKHEIN GHAR PE CHHOD AAYA?", "OUCH! Woh aa gaya!"]
ROASTS = ["Bhaagna tere bas ki baat nahi!", "Agli baar cardio kar ke aana.",
          "Itni jaldi? Chai bhi thandi nahi hui!"]

g, things = {}, []

def say(text, secs=2):
    msg.text = text
    g["msg"] = secs

def reset():
    for o in things:
        destroy(o)
    things.clear()
    g.update(lane=1, y=0, vy=0, slide=0, speed=14, dist=0, coins=0, gap=6.0,
             safe=0, t=0, msg=0, next=4, spawn=0, over=False, paused=False,
             best=int(SCORE.read_text()) if SCORE.exists() else 0)
    runner.position, runner.rotation = (0, 0, 0), (0, 0, 0)
    chaser.position, chaser.rotation = (0.6, 0, -6), (0, 0, 0)
    panel.enabled = end_text.enabled = False
    if missing:
        say("Photo missing: " + ", ".join(missing), 6)
    else:
        say("BHAAG SAMEER BHAAG!")

def obstacle(kind, x, z):
    o = Entity(position=(x, 0, z))
    o.kind, o.done, o.half = kind, False, 0.3
    if kind == "train":
        o.half = 3.5
        box(o, random.choice([rgb(200, 55, 45), rgb(40, 100, 180), rgb(30, 135, 100)]), (0, 1.8, 0), (2.1, 2.8, 7))
        box(o, rgb(240, 220, 160), (0, 2.1, 0), (2.14, 0.7, 6.4))
        box(o, rgb(35, 50, 75), (0, 2.4, -3.52), (1.6, 0.9, 0.05))
        box(o, rgb(40, 40, 45), (0, 0.25, 0), (1.9, 0.4, 6.6))
    elif kind == "barrier":  # jump over
        box(o, rgb(240, 120, 20), (0, 0.75, 0), (2, 0.5, 0.3))
        for dx in (-0.8, 0.8):
            box(o, rgb(60, 60, 60), (dx, 0.3, 0), (0.15, 0.6, 0.15))
    else:  # bar: slide under
        box(o, rgb(230, 40, 140), (0, 1.9, 0), (2.2, 0.8, 0.3))
        for dx in (-1.1, 1.1):
            box(o, rgb(60, 60, 60), (dx, 1.2, 0), (0.15, 2.4, 0.15))
    things.append(o)

def spawn_row():
    free = random.randrange(3)
    others = [i for i in range(3) if i != free]
    for i in random.sample(others, 2 if g["dist"] > 150 else 1):
        obstacle(random.choice(["train", "barrier", "bar"]), LANES[i], 75)
    for k in range(4):
        c = Entity(model="sphere", color=rgb(255, 205, 20), scale=(0.65, 0.65, 0.18),
                   position=(LANES[free], 1, 75 + k * 2), shader=basic_lighting_shader)
        c.kind, c.done, c.half = "coin", False, 0.3
        things.append(c)

def game_over():
    g["over"] = True
    sfx["over"].play()
    best = max(int(g["dist"]), int(SCORE.read_text()) if SCORE.exists() else 0)
    SCORE.write_text(str(best))
    # catching pose: both turn to the camera
    runner.position, runner.rotation = (-0.7, 0, 0), (0, 180, 12)
    chaser.position, chaser.rotation = (0.7, 0, -0.3), (0, 180, -12)
    chaser.arms[0].rotation_x = chaser.arms[1].rotation_x = -110
    runner.body.scale_y = chaser.body.scale_y = 1
    runner.head.rotation_y = chaser.head.rotation_y = 0
    msg.text = ""
    panel.enabled = end_text.enabled = True
    end_text.text = (f"SAMEER HAS BEEN CAUGHT!\nGAME OVER BRO :D\n\n"
                     f"Distance: {int(g['dist'])} m\nCoins: {g['coins']}\nBest: {best} m\n\n"
                     f"{random.choice(ROASTS)}\nPress R to run again")
    panel.y = -0.02

def input(key):
    if key == "escape":
        application.quit()
    if key == "r":
        reset()
    if g["over"]:
        return
    if key == "p":
        g["paused"] = not g["paused"]
        msg.text = "PAUSED" if g["paused"] else ""
    if g["paused"]:
        return
    if key in ("a", "left arrow"):
        g["lane"] = max(0, g["lane"] - 1)
    if key in ("d", "right arrow"):
        g["lane"] = min(2, g["lane"] + 1)
    if key in ("space", "up arrow") and g["y"] == 0:
        g["vy"], g["slide"] = 11, 0
        sfx["jump"].play()
    if key in ("s", "down arrow"):
        g["slide"] = 0.75
        if g["y"] > 0:
            g["vy"] = -18

def update():
    if g["over"] or g["paused"]:
        return
    dt = min(time.dt, 1 / 30)
    g["t"] += dt
    g["speed"] = min(30, g["speed"] + 0.18 * dt)
    move = g["speed"] * dt
    g["dist"] += move
    for e, loop in scroll:
        e.z -= move
        if e.z < -18:
            e.z += loop
    # runner
    g["vy"] -= 30 * dt
    g["y"] = max(0, g["y"] + g["vy"] * dt)
    if g["y"] == 0:
        g["vy"] = 0
    g["slide"] = max(0, g["slide"] - dt)
    sliding = g["slide"] > 0 and g["y"] == 0
    target = LANES[g["lane"]]
    runner.x = lerp(runner.x, target, min(1, 16 * dt))
    runner.y = g["y"]
    runner.rotation_z = (target - runner.x) * 9  # lean into lane change
    runner.run(g["t"] * g["speed"] * 0.8)
    runner.body.scale_y = 0.48 if sliding else 1
    if g["y"] > 0:
        runner.legs[0].rotation_x, runner.legs[1].rotation_x = -65, 35
    # both glance back/at the camera now and then
    runner.head.rotation_y = 180 if g["t"] % 6 > 4.8 else 0
    chaser.head.rotation_y = 180 if g["t"] % 7 > 5.5 else 0
    # chaser
    g["gap"] = min(6, g["gap"] + 0.15 * dt)
    chaser.x = lerp(chaser.x, runner.x + 0.6, min(1, 5 * dt))
    chaser.z = lerp(chaser.z, -g["gap"], min(1, 4 * dt))
    chaser.y = abs(math.sin(g["t"] * 10)) * 0.15
    chaser.run(g["t"] * 13)
    # spawning and collisions
    g["spawn"] -= move
    if g["spawn"] <= 0:
        spawn_row()
        g["spawn"] = max(20, g["speed"] * 1.1)
    g["safe"] = max(0, g["safe"] - dt)
    runner.visible = g["safe"] == 0 or int(g["t"] * 12) % 2 == 0
    for o in things[:]:
        o.z -= move
        if o.kind == "coin":
            o.rotation_y += 220 * dt
        touching = abs(o.x - runner.x) < 1.2 and abs(o.z) < o.half + 0.4
        if touching and not o.done:
            if o.kind == "coin":
                if g["y"] < 1.5:
                    g["coins"] += 1
                    sfx["coin"].play()
                    things.remove(o)
                    destroy(o)
                    continue
            elif g["safe"] == 0 and (o.kind == "train"
                    or (o.kind == "barrier" and g["y"] < 0.9)
                    or (o.kind == "bar" and not sliding)):
                o.done = True
                g["safe"] = 1.2
                g["gap"] -= 2.4
                sfx["hit"].play()
                camera.shake(duration=0.25, magnitude=0.4)
                say(random.choice(OUCH))
                if g["gap"] <= 1.5:
                    runner.visible = True
                    game_over()
                    return
        if o.z < -16:
            things.remove(o)
            destroy(o)
    # messages
    g["msg"] -= dt
    g["next"] -= dt
    if g["next"] <= 0:
        say(random.choice(CHASE))
        g["next"] = random.uniform(5, 9)
    elif g["msg"] <= 0:
        msg.text = ""
    hud.text = f"Distance: {int(g['dist'])} m\nCoins: {g['coins']}\nBest: {g['best']} m"

reset()
app.run()
