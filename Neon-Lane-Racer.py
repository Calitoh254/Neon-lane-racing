import json
import math
import os
import random
import time

import glfw
from OpenGL.GL import *

# ============================================================
# 4-LANE ARCADE RACER - "Ultimate" single-file OpenGL edition
#
# Controls:
#   Left / A   -> move left
#   Right / D  -> move right
#   Space      -> hold NITRO
#   P          -> pause
#   R          -> restart after crash
#   F11        -> toggle fullscreen
#   Esc        -> exit
#
# Gameplay loop:
#   Dodge traffic -> chain near misses -> build combo + nitro
#   -> spend nitro for speed / score -> collect shield / nitro
#   pickups -> survive longer -> chase a persistent high score.
# ============================================================

WORLD_W, WORLD_H = 1280, 720
WINDOWED_W, WINDOWED_H = 1280, 720

ROAD_LEFT = 190
ROAD_RIGHT = 890
ROAD_W = ROAD_RIGHT - ROAD_LEFT
LANE_W = ROAD_W / 4.0
LANES = [ROAD_LEFT + LANE_W * (i + 0.5) for i in range(4)]
PLAYER_Y = 125

PLAYER_COLOR = (0.08, 0.50, 1.00)
ENEMY_COLORS = [
    (0.95, 0.18, 0.22),
    (0.96, 0.56, 0.12),
    (0.16, 0.78, 0.45),
    (0.72, 0.28, 0.95),
    (0.96, 0.82, 0.16),
    (0.18, 0.80, 0.88),
    (0.92, 0.38, 0.64),
]

SAVE_FILE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "racer_save.json"
)

# Compact 5x7 bitmap font; no extra font package or assets required.
FONT = {
    "A":["01110","10001","10001","11111","10001","10001","10001"],
    "B":["11110","10001","10001","11110","10001","10001","11110"],
    "C":["01111","10000","10000","10000","10000","10000","01111"],
    "D":["11110","10001","10001","10001","10001","10001","11110"],
    "E":["11111","10000","10000","11110","10000","10000","11111"],
    "F":["11111","10000","10000","11110","10000","10000","10000"],
    "G":["01111","10000","10000","10111","10001","10001","01111"],
    "H":["10001","10001","10001","11111","10001","10001","10001"],
    "I":["11111","00100","00100","00100","00100","00100","11111"],
    "J":["00111","00010","00010","00010","10010","10010","01100"],
    "K":["10001","10010","10100","11000","10100","10010","10001"],
    "L":["10000","10000","10000","10000","10000","10000","11111"],
    "M":["10001","11011","10101","10101","10001","10001","10001"],
    "N":["10001","11001","10101","10011","10001","10001","10001"],
    "O":["01110","10001","10001","10001","10001","10001","01110"],
    "P":["11110","10001","10001","11110","10000","10000","10000"],
    "Q":["01110","10001","10001","10001","10101","10010","01101"],
    "R":["11110","10001","10001","11110","10100","10010","10001"],
    "S":["01111","10000","10000","01110","00001","00001","11110"],
    "T":["11111","00100","00100","00100","00100","00100","00100"],
    "U":["10001","10001","10001","10001","10001","10001","01110"],
    "V":["10001","10001","10001","10001","10001","01010","00100"],
    "W":["10001","10001","10001","10101","10101","10101","01010"],
    "X":["10001","10001","01010","00100","01010","10001","10001"],
    "Y":["10001","10001","01010","00100","00100","00100","00100"],
    "Z":["11111","00001","00010","00100","01000","10000","11111"],
    "0":["01110","10001","10011","10101","11001","10001","01110"],
    "1":["00100","01100","00100","00100","00100","00100","01110"],
    "2":["01110","10001","00001","00010","00100","01000","11111"],
    "3":["11110","00001","00001","01110","00001","00001","11110"],
    "4":["00010","00110","01010","10010","11111","00010","00010"],
    "5":["11111","10000","10000","11110","00001","00001","11110"],
    "6":["01110","10000","10000","11110","10001","10001","01110"],
    "7":["11111","00001","00010","00100","01000","01000","01000"],
    "8":["01110","10001","10001","01110","10001","10001","01110"],
    "9":["01110","10001","10001","01111","00001","00001","01110"],
    ":":["00000","00100","00100","00000","00100","00100","00000"],
    ".":["00000","00000","00000","00000","00000","00110","00110"],
    "-":["00000","00000","00000","11111","00000","00000","00000"],
    "/":["00001","00010","00010","00100","01000","01000","10000"],
    "+":["00000","00100","00100","11111","00100","00100","00000"],
    "!":["00100","00100","00100","00100","00100","00000","00100"],
}

# -------------------- game state --------------------
player_lane = 1
player_x = LANES[player_lane]
player_tilt = 0.0
enemy_cars = []
particles = []
pickups = []
floating_texts = []

distance = 0.0
score = 0.0
best_score = 0
near_misses = 0
world_speed = 250.0
road_offset = 0.0
scenery_offset = 0.0

game_over = False
paused = False
crash_time = 0.0
fullscreen = True
countdown = 3.35

nitro = 45.0
nitro_held = False
nitro_active = False
shield = 0
invulnerable_timer = 0.0

combo = 1
combo_timer = 0.0
max_combo = 1
last_level = 1
banner_text = ""
banner_subtext = ""
banner_timer = 0.0
flash_timer = 0.0
next_pickup_distance = 360.0

windowed_x = 80
windowed_y = 60
windowed_w = WINDOWED_W
windowed_h = WINDOWED_H


def clamp(v, lo, hi):
    return max(lo, min(hi, v))


def load_best_score():
    global best_score
    try:
        with open(SAVE_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        best_score = max(0, int(data.get("best_score", 0)))
    except (OSError, ValueError, TypeError, json.JSONDecodeError):
        best_score = 0


def save_best_score():
    try:
        with open(SAVE_FILE, "w", encoding="utf-8") as f:
            json.dump({"best_score": int(best_score)}, f)
    except OSError:
        # High score persistence is a bonus; the game should still run if the
        # folder happens to be read-only.
        pass


def rect(x, y, w, h, c, alpha=1.0):
    glColor4f(c[0], c[1], c[2], alpha)
    glBegin(GL_QUADS)
    glVertex2f(x - w / 2, y - h / 2)
    glVertex2f(x + w / 2, y - h / 2)
    glVertex2f(x + w / 2, y + h / 2)
    glVertex2f(x - w / 2, y + h / 2)
    glEnd()


def gradient_rect(x, y, w, h, bottom, top, alpha=1.0):
    glBegin(GL_QUADS)
    glColor4f(*bottom, alpha)
    glVertex2f(x - w / 2, y - h / 2)
    glVertex2f(x + w / 2, y - h / 2)
    glColor4f(*top, alpha)
    glVertex2f(x + w / 2, y + h / 2)
    glVertex2f(x - w / 2, y + h / 2)
    glEnd()


def polygon(points, c, alpha=1.0):
    glColor4f(c[0], c[1], c[2], alpha)
    glBegin(GL_POLYGON)
    for px, py in points:
        glVertex2f(px, py)
    glEnd()


def circle(x, y, r, c, alpha=1.0, segments=24):
    glColor4f(c[0], c[1], c[2], alpha)
    glBegin(GL_TRIANGLE_FAN)
    glVertex2f(x, y)
    for i in range(segments + 1):
        a = 2 * math.pi * i / segments
        glVertex2f(x + math.cos(a) * r, y + math.sin(a) * r)
    glEnd()


def ring(x, y, r, thickness, c, alpha=1.0, segments=36):
    glColor4f(c[0], c[1], c[2], alpha)
    glBegin(GL_QUAD_STRIP)
    inner = max(0.0, r - thickness)
    for i in range(segments + 1):
        a = 2 * math.pi * i / segments
        ca, sa = math.cos(a), math.sin(a)
        glVertex2f(x + ca * r, y + sa * r)
        glVertex2f(x + ca * inner, y + sa * inner)
    glEnd()


def text_width(text, scale):
    return max(0, len(str(text)) * 6 * scale - scale)


def draw_text(text, x, y, scale=3, color=(1, 1, 1), align="left", alpha=1.0):
    text = str(text).upper()
    width = text_width(text, scale)
    if align == "center":
        x -= width / 2
    elif align == "right":
        x -= width

    glColor4f(color[0], color[1], color[2], alpha)
    cursor_x = x
    for ch in text:
        if ch == " ":
            cursor_x += 6 * scale
            continue
        pattern = FONT.get(ch)
        if pattern is None:
            cursor_x += 6 * scale
            continue
        glBegin(GL_QUADS)
        for row, bits in enumerate(pattern):
            for col, bit in enumerate(bits):
                if bit != "1":
                    continue
                px = cursor_x + col * scale
                py = y + (6 - row) * scale
                glVertex2f(px, py)
                glVertex2f(px + scale, py)
                glVertex2f(px + scale, py + scale)
                glVertex2f(px, py + scale)
        glEnd()
        cursor_x += 6 * scale


def panel(x, y, w, h, alpha=0.84, accent=(0.10, 0.65, 1.00)):
    rect(x, y, w, h, (0.025, 0.035, 0.055), alpha)
    rect(x, y + h / 2 - 2, w - 4, 3, accent, 0.78)


def draw_bar(x, y, w, h, value, maximum, fill_color, label=None):
    rect(x, y, w, h, (0.08, 0.10, 0.13), 0.92)
    pct = clamp(value / maximum if maximum else 0.0, 0.0, 1.0)
    if pct > 0:
        fw = (w - 6) * pct
        left = x - (w - 6) / 2
        rect(left + fw / 2, y, fw, h - 6, fill_color, 0.95)
    if label:
        draw_text(label, x, y - 5, 2, (0.96, 0.98, 1.0), "center")


def add_float(text, x, y, color=(1, 1, 1), life=1.1, scale=3):
    floating_texts.append({
        "text": text,
        "x": x,
        "y": y,
        "life": life,
        "max_life": life,
        "color": color,
        "scale": scale,
    })


def update_floating_texts(dt):
    alive = []
    for item in floating_texts:
        item["life"] -= dt
        if item["life"] <= 0:
            continue
        item["y"] += 34 * dt
        alive.append(item)
    floating_texts[:] = alive


def draw_floating_texts():
    for item in floating_texts:
        a = clamp(item["life"] / item["max_life"], 0.0, 1.0)
        draw_text(
            item["text"], item["x"], item["y"], item["scale"],
            item["color"], "center", a
        )


def draw_tree(x, y, s=1.0):
    circle(x + 4, y - 4, 22 * s, (0.01, 0.08, 0.03), 0.35)
    rect(x, y - 11 * s, 8 * s, 28 * s, (0.26, 0.15, 0.07), 1.0)
    circle(x, y + 9 * s, 22 * s, (0.05, 0.30, 0.09), 1.0)
    circle(x - 12 * s, y + 3 * s, 15 * s, (0.08, 0.42, 0.13), 1.0)
    circle(x + 13 * s, y + 4 * s, 16 * s, (0.06, 0.36, 0.11), 1.0)
    circle(x, y + 17 * s, 13 * s, (0.12, 0.50, 0.17), 0.95)


def draw_roadside_post(x, y):
    rect(x, y, 10, 42, (0.92, 0.94, 0.94))
    rect(x, y + 7, 10, 10, (0.92, 0.14, 0.12))


def effective_scroll_speed():
    return world_speed * (1.33 if nitro_active else 1.0)


def draw_background():
    scroll_speed = effective_scroll_speed()

    gradient_rect(
        WORLD_W / 2, WORLD_H / 2, WORLD_W, WORLD_H,
        (0.035, 0.16, 0.065), (0.08, 0.28, 0.10)
    )

    streak_alpha = clamp((scroll_speed - 220) / 500, 0.08, 0.32)
    for i in range(18):
        y = (i * 53 + scenery_offset * 1.3) % (WORLD_H + 80) - 40
        rect(86, y, 3, 30, (0.28, 0.58, 0.24), streak_alpha)
        rect(995, y + 20, 3, 34, (0.28, 0.58, 0.24), streak_alpha)

    rect(
        (ROAD_LEFT + ROAD_RIGHT) / 2 + 7, WORLD_H / 2,
        ROAD_W + 38, WORLD_H, (0.01, 0.015, 0.02), 0.45
    )
    gradient_rect(
        (ROAD_LEFT + ROAD_RIGHT) / 2, WORLD_H / 2, ROAD_W, WORLD_H,
        (0.075, 0.085, 0.095), (0.12, 0.13, 0.14)
    )

    rect(ROAD_LEFT - 13, WORLD_H / 2, 20, WORLD_H, (0.77, 0.80, 0.80))
    rect(ROAD_RIGHT + 13, WORLD_H / 2, 20, WORLD_H, (0.77, 0.80, 0.80))

    rumble_step = 54
    rumble_shift = road_offset % rumble_step
    for i in range(-2, int(WORLD_H / rumble_step) + 3):
        y = i * rumble_step + rumble_shift
        c = (0.90, 0.12, 0.11) if i % 2 == 0 else (0.96, 0.96, 0.94)
        rect(ROAD_LEFT - 13, y, 20, 35, c)
        rect(ROAD_RIGHT + 13, y, 20, 35, c)

    dash_step = 115
    dash_shift = road_offset % dash_step
    for lane_boundary in range(1, 4):
        x = ROAD_LEFT + lane_boundary * LANE_W
        for i in range(-2, int(WORLD_H / dash_step) + 3):
            y = i * dash_step + dash_shift
            rect(x, y, 8, 58, (0.92, 0.94, 0.95), 0.88)
            rect(x, y - 2, 2, 52, (1.0, 1.0, 1.0), 0.32)

    for i in range(28):
        y = (i * 37 + road_offset * 0.45) % (WORLD_H + 60) - 30
        x = ROAD_LEFT + 35 + ((i * 137) % int(ROAD_W - 70))
        rect(x, y, 2, 18, (0.22, 0.23, 0.24), 0.20)

    # Extra elongated speed lines when nitro is engaged.
    if nitro_active:
        pulse = 0.30 + 0.12 * math.sin(time.perf_counter() * 25)
        for i in range(22):
            x = ROAD_LEFT + 24 + ((i * 91) % int(ROAD_W - 48))
            y = (i * 79 + road_offset * 2.0) % (WORLD_H + 160) - 80
            rect(x, y, 3, 78 + (i % 4) * 18, (0.22, 0.75, 1.0), pulse)

    for i in range(7):
        y = (i * 150 + scenery_offset) % (WORLD_H + 180) - 90
        if i % 2 == 0:
            draw_tree(82, y, 0.75 + (i % 3) * 0.08)
        else:
            draw_roadside_post(145, y)

        y2 = (i * 165 + scenery_offset + 75) % (WORLD_H + 180) - 90
        if i % 2 == 0:
            draw_roadside_post(935, y2)
        else:
            draw_tree(1005, y2, 0.72 + (i % 3) * 0.07)


def draw_car(x, y, color, is_player=False, tilt=0.0):
    glPushMatrix()
    glTranslatef(x, y, 0)
    glRotatef(tilt, 0, 0, 1)

    rect(5, -7, 72, 116, (0.0, 0.0, 0.0), 0.32)

    for wx in (-37, 37):
        rect(wx, 27, 11, 28, (0.015, 0.018, 0.022))
        rect(wx, -29, 11, 28, (0.015, 0.018, 0.022))
        rect(wx, 27, 5, 17, (0.18, 0.19, 0.20))
        rect(wx, -29, 5, 17, (0.18, 0.19, 0.20))

    body = [
        (-29, -54), (29, -54), (36, -29), (34, 32),
        (26, 55), (-26, 55), (-34, 32), (-36, -29)
    ]
    polygon(body, color)

    shade = tuple(max(0.0, v * 0.62) for v in color)
    light = tuple(min(1.0, v * 1.24 + 0.05) for v in color)
    polygon([(-34, -28), (-29, -49), (-24, 42), (-31, 30)], shade, 0.65)
    polygon([(34, -28), (29, -49), (24, 42), (31, 30)], light, 0.36)

    polygon([(-23, -8), (23, -8), (20, 31), (-20, 31)], shade, 0.93)
    polygon([(-18, 3), (18, 3), (15, 27), (-15, 27)], (0.20, 0.43, 0.58), 0.92)
    rect(0, 16, 2, 22, (0.72, 0.88, 0.95), 0.34)

    rect(0, 43, 33, 4, light, 0.58)
    rect(0, -43, 38, 3, shade, 0.72)
    rect(-17, 51, 13, 6, (1.0, 0.96, 0.58), 0.96)
    rect(17, 51, 13, 6, (1.0, 0.96, 0.58), 0.96)
    rect(-17, -51, 13, 6, (1.0, 0.12, 0.08), 0.96)
    rect(17, -51, 13, 6, (1.0, 0.12, 0.08), 0.96)

    if is_player:
        rect(0, 0, 5, 92, (0.84, 0.96, 1.0), 0.62)
        glow = 0.20 + 0.10 * math.sin(time.perf_counter() * 14)
        circle(-16, -60, 8, (0.10, 0.60, 1.0), glow)
        circle(16, -60, 8, (0.10, 0.60, 1.0), glow)

        if nitro_active:
            flame = 20 + 8 * math.sin(time.perf_counter() * 30)
            polygon([(-24, -55), (-9, -55), (-16, -55 - flame)], (0.15, 0.76, 1.0), 0.95)
            polygon([(9, -55), (24, -55), (16, -55 - flame)], (0.15, 0.76, 1.0), 0.95)
            polygon([(-20, -56), (-12, -56), (-16, -68 - flame * 0.35)], (1.0, 0.92, 0.42), 0.92)
            polygon([(12, -56), (20, -56), (16, -68 - flame * 0.35)], (1.0, 0.92, 0.42), 0.92)

    glPopMatrix()

    if is_player and shield:
        pulse = 0.62 + 0.22 * math.sin(time.perf_counter() * 8)
        ring(x, y, 66, 4, (0.18, 0.88, 1.0), pulse)
        ring(x, y, 73, 2, (0.52, 0.95, 1.0), pulse * 0.55)


def enemy_count_for_level(level):
    return min(8, 4 + (level - 1) // 2)


def choose_spawn(existing, min_y=None):
    # Challenging, but deliberately avoids frequent impossible 4-lane walls.
    for _ in range(48):
        lane = random.randint(0, 3)
        y = random.uniform(WORLD_H + 90, WORLD_H + 460)
        if min_y is not None:
            y = max(y, min_y)

        safe = True
        close_rows = 0
        occupied_lanes = set()
        for other in existing:
            if abs(other["y"] - y) < 150 and other["lane"] == lane:
                safe = False
                break
            if abs(other["y"] - y) < 82:
                close_rows += 1
                occupied_lanes.add(other["lane"])

        # Never intentionally produce a full 4-wide wall and strongly avoid
        # 3-car walls unless there is a clear free lane.
        if close_rows >= 3 or len(occupied_lanes) >= 3:
            safe = False

        if safe:
            return lane, y

    return random.randint(0, 3), random.uniform(WORLD_H + 150, WORLD_H + 560)


def new_enemy(existing=None, initial_y=None):
    existing = existing or []
    lane, y = choose_spawn(existing, initial_y)
    return {
        "lane": lane,
        "y": y,
        "color": random.choice(ENEMY_COLORS),
        "speed_factor": random.uniform(0.88, 1.13),
        "passed": False,
        "tilt": random.uniform(-1.0, 1.0),
    }


def spawn_pickup():
    # A single readable pickup at a time keeps the road from becoming noisy.
    if pickups:
        return

    lane = random.randint(0, 3)
    kind = "nitro" if random.random() < 0.67 else "shield"
    pickups.append({
        "lane": lane,
        "y": WORLD_H + random.uniform(120, 260),
        "kind": kind,
        "phase": random.random() * math.tau,
    })


def draw_pickup(item):
    x = LANES[item["lane"]]
    y = item["y"]
    pulse = 1.0 + 0.08 * math.sin(time.perf_counter() * 7 + item["phase"])

    if item["kind"] == "nitro":
        circle(x, y, 28 * pulse, (0.07, 0.17, 0.22), 0.90)
        ring(x, y, 28 * pulse, 4, (1.0, 0.78, 0.12), 0.95)
        rect(x, y, 20, 34, (0.12, 0.72, 1.0), 0.95)
        rect(x, y + 20, 10, 7, (0.90, 0.94, 0.98), 0.95)
        draw_text("N", x, y - 7, 3, (1.0, 1.0, 1.0), "center")
    else:
        circle(x, y, 30 * pulse, (0.05, 0.18, 0.24), 0.90)
        ring(x, y, 30 * pulse, 4, (0.20, 0.90, 1.0), 0.98)
        polygon([
            (x, y + 19), (x + 18, y + 9), (x + 13, y - 14),
            (x, y - 24), (x - 13, y - 14), (x - 18, y + 9)
        ], (0.18, 0.78, 1.0), 0.92)
        polygon([
            (x, y + 12), (x + 10, y + 6), (x + 7, y - 8),
            (x, y - 14), (x - 7, y - 8), (x - 10, y + 6)
        ], (0.68, 0.96, 1.0), 0.92)


def burst(x, y, colors, count=24, speed_min=60, speed_max=230):
    for _ in range(count):
        angle = random.uniform(0, 2 * math.pi)
        speed = random.uniform(speed_min, speed_max)
        particles.append({
            "x": x + random.uniform(-16, 16),
            "y": y + random.uniform(-20, 20),
            "vx": math.cos(angle) * speed,
            "vy": math.sin(angle) * speed,
            "life": random.uniform(0.30, 0.85),
            "size": random.uniform(3, 7),
            "color": random.choice(colors),
        })


def reset():
    global player_lane, player_x, player_tilt, enemy_cars, particles, pickups
    global floating_texts, distance, score, near_misses, world_speed
    global road_offset, scenery_offset, game_over, paused, crash_time
    global countdown, nitro, nitro_held, nitro_active, shield
    global invulnerable_timer, combo, combo_timer, max_combo, last_level
    global banner_text, banner_subtext, banner_timer, flash_timer
    global next_pickup_distance

    player_lane = 1
    player_x = LANES[player_lane]
    player_tilt = 0.0
    enemy_cars = []
    particles = []
    pickups = []
    floating_texts = []

    distance = 0.0
    score = 0.0
    near_misses = 0
    world_speed = 250.0
    road_offset = 0.0
    scenery_offset = 0.0

    game_over = False
    paused = False
    crash_time = 0.0
    countdown = 3.35

    nitro = 45.0
    nitro_held = False
    nitro_active = False
    shield = 0
    invulnerable_timer = 0.0

    combo = 1
    combo_timer = 0.0
    max_combo = 1
    last_level = 1
    banner_text = "GET READY"
    banner_subtext = "CHAIN NEAR MISSES TO EARN NITRO"
    banner_timer = 2.0
    flash_timer = 0.0
    next_pickup_distance = random.uniform(320.0, 430.0)

    for i in range(4):
        enemy_cars.append(new_enemy(enemy_cars, WORLD_H + 120 + i * 190))


def crash():
    global game_over, crash_time, best_score, nitro_active, nitro_held
    if game_over:
        return

    game_over = True
    crash_time = time.perf_counter()
    nitro_active = False
    nitro_held = False
    best_score = max(best_score, int(score))
    save_best_score()

    burst(
        player_x, PLAYER_Y,
        [(1.0, 0.25, 0.05), (1.0, 0.72, 0.08), (1.0, 0.95, 0.55)],
        count=38, speed_min=70, speed_max=275
    )


def shield_hit(car):
    global shield, invulnerable_timer, score, flash_timer
    shield = 0
    invulnerable_timer = 1.15
    score += 350
    flash_timer = 0.32
    add_float("SHIELD SAVE +350", player_x, PLAYER_Y + 78, (0.30, 0.92, 1.0), 1.2, 3)
    burst(
        player_x, PLAYER_Y,
        [(0.20, 0.85, 1.0), (0.65, 0.96, 1.0), (1.0, 1.0, 1.0)],
        count=32, speed_min=80, speed_max=250
    )
    lane, y = choose_spawn([c for c in enemy_cars if c is not car], WORLD_H + 240)
    car.update({
        "lane": lane,
        "y": y,
        "color": random.choice(ENEMY_COLORS),
        "speed_factor": random.uniform(0.90, 1.12),
        "passed": False,
        "tilt": random.uniform(-1.0, 1.0),
    })


def collect_pickup(item):
    global nitro, shield, score, flash_timer

    if item["kind"] == "nitro":
        nitro = min(100.0, nitro + 42.0)
        score += 180
        flash_timer = 0.16
        add_float("NITRO +42", player_x, PLAYER_Y + 78, (1.0, 0.82, 0.18), 1.05, 3)
        burst(
            player_x, PLAYER_Y + 15,
            [(0.12, 0.72, 1.0), (1.0, 0.80, 0.18), (1.0, 1.0, 1.0)],
            count=15, speed_min=40, speed_max=145
        )
    else:
        shield = 1
        score += 220
        flash_timer = 0.22
        add_float("SHIELD READY", player_x, PLAYER_Y + 78, (0.28, 0.92, 1.0), 1.15, 3)
        burst(
            player_x, PLAYER_Y + 15,
            [(0.20, 0.88, 1.0), (0.68, 0.96, 1.0), (1.0, 1.0, 1.0)],
            count=17, speed_min=40, speed_max=150
        )


def register_near_miss():
    global near_misses, score, combo, combo_timer, max_combo, nitro

    near_misses += 1
    combo = min(6, combo + 1)
    combo_timer = 4.0
    max_combo = max(max_combo, combo)
    nitro = min(100.0, nitro + 15.0)

    level = int(distance // 500) + 1
    bonus = (110 + level * 18) * combo
    score += bonus
    add_float(
        f"NEAR MISS X{combo} +{bonus}", player_x, PLAYER_Y + 82,
        (1.0, 0.62, 0.16), 1.0, 3
    )


def update_particles(dt):
    alive = []
    for p in particles:
        p["life"] -= dt
        if p["life"] <= 0:
            continue
        p["x"] += p["vx"] * dt
        p["y"] += p["vy"] * dt
        p["vx"] *= 0.985
        p["vy"] -= 110 * dt
        alive.append(p)
    particles[:] = alive


def draw_particles():
    for p in particles:
        a = clamp(p["life"] / 0.8, 0.0, 1.0)
        rect(p["x"], p["y"], p["size"], p["size"], p["color"], a)


def update_game(dt):
    global player_x, player_tilt, distance, score, near_misses
    global world_speed, road_offset, scenery_offset, countdown
    global nitro, nitro_active, combo, combo_timer, last_level
    global banner_text, banner_subtext, banner_timer, flash_timer
    global next_pickup_distance, invulnerable_timer

    update_particles(dt)
    update_floating_texts(dt)

    if flash_timer > 0:
        flash_timer = max(0.0, flash_timer - dt)
    if banner_timer > 0:
        banner_timer = max(0.0, banner_timer - dt)
    if invulnerable_timer > 0:
        invulnerable_timer = max(0.0, invulnerable_timer - dt)

    if game_over or paused:
        return

    # Brief countdown makes restarts readable instead of dropping the player
    # directly into fast-moving traffic.
    if countdown > 0:
        countdown = max(0.0, countdown - dt)
        nitro_active = False
        return

    level = int(distance // 500) + 1
    if level != last_level:
        last_level = level
        level_bonus = 250 * level
        score += level_bonus
        nitro = min(100.0, nitro + 12.0)
        banner_text = f"LEVEL {level}"
        banner_subtext = f"CHECKPOINT +{level_bonus}"
        banner_timer = 1.75

    target_speed = min(625.0, 250.0 + (level - 1) * 37.0)
    world_speed += (target_speed - world_speed) * min(1.0, dt * 1.75)

    nitro_active = bool(nitro_held and nitro > 0.5)
    if nitro_active:
        nitro = max(0.0, nitro - 27.0 * dt)
        if nitro <= 0:
            nitro_active = False
    else:
        # Tiny passive recovery prevents an empty bar from feeling dead, while
        # near misses remain by far the fastest way to refill it.
        nitro = min(100.0, nitro + 1.5 * dt)

    scroll_speed = effective_scroll_speed()
    distance += dt * (scroll_speed * 0.062)
    score += dt * scroll_speed * (1.22 if nitro_active else 0.82) * combo

    road_offset -= scroll_speed * dt
    scenery_offset -= scroll_speed * 0.72 * dt

    target_x = LANES[player_lane]
    delta = target_x - player_x
    player_x += delta * min(1.0, dt * 13.0)
    player_tilt += (
        clamp(delta * 0.09, -7.0, 7.0) - player_tilt
    ) * min(1.0, dt * 10.0)

    if combo > 1:
        combo_timer -= dt
        if combo_timer <= 0:
            combo = 1
            combo_timer = 0.0
            add_float("COMBO LOST", player_x, PLAYER_Y + 82, (0.74, 0.78, 0.84), 0.8, 2)

    desired = enemy_count_for_level(level)
    while len(enemy_cars) < desired:
        enemy_cars.append(new_enemy(enemy_cars))

    for car in enemy_cars:
        car["y"] -= scroll_speed * car["speed_factor"] * dt
        ex = LANES[car["lane"]]
        x_gap = abs(ex - player_x)
        y_gap = abs(car["y"] - PLAYER_Y)

        if invulnerable_timer <= 0 and y_gap < 84 and x_gap < 57:
            if shield:
                shield_hit(car)
                continue
            crash()
            break

        if not car["passed"] and car["y"] < PLAYER_Y - 66:
            car["passed"] = True
            # Reward genuine close transitions. Remaining fully centered in an
            # adjacent lane does not automatically count as a near miss.
            if 58 < x_gap < 155:
                register_near_miss()

        if car["y"] < -115:
            lane, y = choose_spawn([c for c in enemy_cars if c is not car])
            car.update({
                "lane": lane,
                "y": y,
                "color": random.choice(ENEMY_COLORS),
                "speed_factor": random.uniform(0.88, 1.13),
                "passed": False,
                "tilt": random.uniform(-1.0, 1.0),
            })

    if distance >= next_pickup_distance:
        spawn_pickup()
        next_pickup_distance = distance + random.uniform(420.0, 650.0)

    for item in list(pickups):
        item["y"] -= scroll_speed * 0.94 * dt
        px = LANES[item["lane"]]
        if abs(item["y"] - PLAYER_Y) < 62 and abs(px - player_x) < 58:
            collect_pickup(item)
            pickups.remove(item)
            continue
        if item["y"] < -80:
            pickups.remove(item)


def draw_world():
    draw_background()

    for item in pickups:
        draw_pickup(item)

    for car in sorted(enemy_cars, key=lambda c: c["y"], reverse=True):
        draw_car(LANES[car["lane"]], car["y"], car["color"], False, car["tilt"])

    player_color = (1.0, 0.18, 0.12) if game_over else PLAYER_COLOR

    # Blink very lightly during post-shield invulnerability.
    if invulnerable_timer <= 0 or int(invulnerable_timer * 16) % 2 == 0:
        draw_car(player_x, PLAYER_Y, player_color, True, player_tilt)

    draw_particles()
    draw_floating_texts()


def draw_hud():
    level = int(distance // 500) + 1
    scroll_speed = effective_scroll_speed()
    kmh = int(82 + (scroll_speed - 250) * 0.32)

    panel(1090, 505, 320, 385, 0.90)
    draw_text("RACE DATA", 1090, 670, 4, (0.35, 0.82, 1.0), "center")

    draw_text("DISTANCE", 960, 626, 2, (0.62, 0.70, 0.78))
    draw_text(f"{int(distance)} M", 1220, 624, 3, (1, 1, 1), "right")

    draw_text("SPEED", 960, 588, 2, (0.62, 0.70, 0.78))
    draw_text(f"{kmh} KM/H", 1220, 586, 3,
              (0.35, 0.86, 1.0) if nitro_active else (1, 1, 1), "right")

    draw_text("LEVEL", 960, 550, 2, (0.62, 0.70, 0.78))
    draw_text(str(level), 1220, 548, 3, (1, 0.82, 0.18), "right")

    draw_text("SCORE", 960, 512, 2, (0.62, 0.70, 0.78))
    draw_text(str(int(score)), 1220, 510, 3, (1, 1, 1), "right")

    draw_text("BEST", 960, 474, 2, (0.62, 0.70, 0.78))
    draw_text(str(max(best_score, int(score))), 1220, 472, 3, (0.45, 1.0, 0.62), "right")

    draw_text("NEAR MISS", 960, 436, 2, (0.62, 0.70, 0.78))
    draw_text(str(near_misses), 1220, 434, 3, (1.0, 0.52, 0.18), "right")

    combo_color = (1.0, 0.58, 0.14) if combo > 1 else (0.72, 0.76, 0.82)
    draw_text("COMBO", 960, 398, 2, (0.62, 0.70, 0.78))
    draw_text(f"X{combo}", 1220, 396, 3, combo_color, "right")

    draw_text("NITRO", 960, 354, 2, (0.62, 0.70, 0.78))
    draw_bar(1090, 337, 260, 22, nitro, 100.0,
             (0.14, 0.74, 1.0) if nitro_active else (0.10, 0.58, 0.94))

    shield_text = "READY" if shield else "EMPTY"
    shield_color = (0.30, 0.94, 1.0) if shield else (0.54, 0.58, 0.64)
    draw_text("SHIELD", 960, 306, 2, (0.62, 0.70, 0.78))
    draw_text(shield_text, 1220, 304, 2, shield_color, "right")

    panel(1090, 145, 320, 245, 0.87)
    draw_text("CONTROLS", 1090, 245, 4, (0.35, 0.82, 1.0), "center")
    draw_text("LEFT / A  MOVE LEFT", 960, 205, 2, (0.88, 0.92, 0.96))
    draw_text("RIGHT / D MOVE RIGHT", 960, 174, 2, (0.88, 0.92, 0.96))
    draw_text("SPACE     HOLD NITRO", 960, 143, 2, (1.0, 0.82, 0.22))
    draw_text("P         PAUSE", 960, 112, 2, (0.88, 0.92, 0.96))
    draw_text("F11       FULLSCREEN", 960, 81, 2, (0.88, 0.92, 0.96))
    draw_text("ESC       EXIT", 960, 50, 2, (0.88, 0.92, 0.96))

    rect(player_x, 35, 76, 5,
         (0.16, 0.82, 1.0) if nitro_active else (0.15, 0.72, 1.0), 0.76)

    # Compact combo timer below the road. It gives the player a clear reason
    # to attempt the next risky dodge before the chain expires.
    if combo > 1:
        pct = clamp(combo_timer / 4.0, 0.0, 1.0)
        bar_w = 230
        rect(540, 28, bar_w, 12, (0.04, 0.05, 0.07), 0.82)
        fw = (bar_w - 4) * pct
        rect(540 - (bar_w - 4) / 2 + fw / 2, 28, fw, 8, (1.0, 0.52, 0.12), 0.93)
        draw_text(f"COMBO X{combo}", 540, 45, 2, (1.0, 0.68, 0.20), "center")


def draw_countdown_overlay():
    if countdown <= 0 or game_over:
        return

    rect(540, 360, 420, 170, (0.01, 0.02, 0.035), 0.72)
    if countdown > 3.0:
        label = "READY"
    elif countdown > 2.0:
        label = "3"
    elif countdown > 1.0:
        label = "2"
    elif countdown > 0.25:
        label = "1"
    else:
        label = "GO!"

    color = (1.0, 0.84, 0.18) if label == "GO!" else (0.42, 0.86, 1.0)
    scale = 8 if len(label) <= 2 else 6
    draw_text(label, 540, 365, scale, color, "center")


def draw_banner():
    if banner_timer <= 0 or countdown > 2.8:
        return

    a = clamp(banner_timer / 0.45, 0.0, 1.0)
    rect(540, 610, 430, 76, (0.015, 0.025, 0.04), 0.78 * a)
    rect(540, 648, 430, 3, (1.0, 0.72, 0.16), 0.90 * a)
    draw_text(banner_text, 540, 620, 4, (1.0, 0.82, 0.20), "center", a)
    draw_text(banner_subtext, 540, 590, 2, (0.86, 0.92, 0.98), "center", a)


def draw_pause_overlay():
    rect(WORLD_W / 2, WORLD_H / 2, WORLD_W, WORLD_H, (0.0, 0.0, 0.0), 0.44)
    panel(540, 360, 430, 185, 0.94)
    draw_text("PAUSED", 540, 405, 6, (0.42, 0.85, 1.0), "center")
    draw_text("PRESS P TO CONTINUE", 540, 340, 3, (0.92, 0.95, 1.0), "center")
    draw_text("SPACE NITRO / ARROWS STEER", 540, 305, 2, (0.66, 0.72, 0.80), "center")


def draw_game_over_overlay():
    elapsed = time.perf_counter() - crash_time if crash_time else 1.0
    fade = clamp(elapsed * 3.0, 0.0, 1.0)

    rect(WORLD_W / 2, WORLD_H / 2, WORLD_W, WORLD_H, (0.02, 0.0, 0.0), 0.50 * fade)
    panel(540, 365, 590, 350, 0.96 * fade, accent=(1.0, 0.15, 0.12))

    draw_text("CRASHED", 540, 470, 7, (1.0, 0.22, 0.16), "center", fade)
    draw_text(f"DISTANCE {int(distance)} M", 540, 405, 3, (0.94, 0.96, 1.0), "center", fade)
    draw_text(f"SCORE {int(score)}", 540, 366, 3, (0.94, 0.96, 1.0), "center", fade)
    draw_text(f"NEAR MISSES {near_misses}   MAX COMBO X{max_combo}",
              540, 328, 2, (1.0, 0.66, 0.20), "center", fade)
    draw_text("CLICK R TO PLAY AGAIN", 540, 273, 4, (1.0, 0.84, 0.18), "center", fade)
    draw_text("ESC TO EXIT", 540, 231, 2, (0.68, 0.74, 0.80), "center", fade)


def draw_flash():
    if flash_timer <= 0:
        return
    a = clamp(flash_timer / 0.32, 0.0, 1.0) * 0.18
    rect(WORLD_W / 2, WORLD_H / 2, WORLD_W, WORLD_H, (0.40, 0.90, 1.0), a)


def set_projection(window):
    fb_w, fb_h = glfw.get_framebuffer_size(window)
    if fb_w <= 0 or fb_h <= 0:
        return

    scale = min(fb_w / WORLD_W, fb_h / WORLD_H)
    vp_w = int(WORLD_W * scale)
    vp_h = int(WORLD_H * scale)
    vp_x = (fb_w - vp_w) // 2
    vp_y = (fb_h - vp_h) // 2

    glViewport(vp_x, vp_y, vp_w, vp_h)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    glOrtho(0, WORLD_W, 0, WORLD_H, -1, 1)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()


def mode_values(mode):
    try:
        return mode.size.width, mode.size.height, mode.refresh_rate
    except AttributeError:
        return mode[0][0], mode[0][1], mode[2]


def toggle_fullscreen(window):
    global fullscreen, windowed_x, windowed_y, windowed_w, windowed_h

    monitor = glfw.get_primary_monitor()
    mode = glfw.get_video_mode(monitor)
    mw, mh, rr = mode_values(mode)

    if fullscreen:
        try:
            windowed_x, windowed_y = glfw.get_window_pos(window)
            windowed_w, windowed_h = glfw.get_window_size(window)
        except Exception:
            pass
        glfw.set_window_monitor(
            window, None, windowed_x, windowed_y,
            windowed_w, windowed_h, 0
        )
        fullscreen = False
    else:
        glfw.set_window_monitor(window, monitor, 0, 0, mw, mh, rr)
        fullscreen = True


def key_callback(window, key, scancode, action, mods):
    global player_lane, paused, nitro_held

    # SPACE needs release events, while most controls only need presses.
    if key == glfw.KEY_SPACE:
        if action == glfw.PRESS and not game_over and not paused and countdown <= 0:
            nitro_held = True
        elif action == glfw.RELEASE:
            nitro_held = False
        return

    if action not in (glfw.PRESS, glfw.REPEAT):
        return

    if key == glfw.KEY_ESCAPE:
        glfw.set_window_should_close(window, True)
        return

    if key == glfw.KEY_F11 and action == glfw.PRESS:
        toggle_fullscreen(window)
        return

    if key == glfw.KEY_P and action == glfw.PRESS and not game_over:
        paused = not paused
        nitro_held = False
        return

    if game_over:
        if key == glfw.KEY_R and action == glfw.PRESS:
            reset()
        return

    if paused or countdown > 0:
        return

    if key in (glfw.KEY_LEFT, glfw.KEY_A):
        player_lane = max(0, player_lane - 1)
    elif key in (glfw.KEY_RIGHT, glfw.KEY_D):
        player_lane = min(3, player_lane + 1)


def init_gl():
    glClearColor(0.01, 0.015, 0.02, 1.0)
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    glDisable(GL_DEPTH_TEST)


def main():
    global fullscreen, best_score

    if not glfw.init():
        raise SystemExit("Could not initialize GLFW")

    glfw.window_hint(glfw.RESIZABLE, glfw.TRUE)
    glfw.window_hint(glfw.SAMPLES, 4)

    monitor = glfw.get_primary_monitor()
    mode = glfw.get_video_mode(monitor)
    mw, mh, _ = mode_values(mode)

    window = glfw.create_window(mw, mh, "4-Lane Arcade Racer: Ultimate", monitor, None)
    if not window:
        glfw.terminate()
        raise SystemExit("Could not create GLFW window")

    fullscreen = True
    glfw.make_context_current(window)
    glfw.swap_interval(1)
    glfw.set_key_callback(window, key_callback)

    init_gl()
    load_best_score()
    reset()

    last = time.perf_counter()

    while not glfw.window_should_close(window):
        now = time.perf_counter()
        dt = min(now - last, 1.0 / 20.0)
        last = now

        glfw.poll_events()
        update_game(dt)

        glClear(GL_COLOR_BUFFER_BIT)
        set_projection(window)

        glPushMatrix()
        if game_over and crash_time:
            t = time.perf_counter() - crash_time
            if t < 0.34:
                strength = (1.0 - t / 0.34) * 8.0
                glTranslatef(
                    random.uniform(-strength, strength),
                    random.uniform(-strength, strength), 0
                )
        elif nitro_active:
            # Very subtle boost vibration; enough to feel fast without making
            # steering visually difficult.
            glTranslatef(random.uniform(-1.2, 1.2), random.uniform(-0.8, 0.8), 0)

        draw_world()
        glPopMatrix()

        draw_hud()
        draw_banner()
        draw_countdown_overlay()
        draw_flash()

        if paused:
            draw_pause_overlay()
        if game_over:
            draw_game_over_overlay()

        glfw.swap_buffers(window)

    best_score = max(best_score, int(score))
    save_best_score()
    glfw.terminate()


if __name__ == "__main__":
    main()
