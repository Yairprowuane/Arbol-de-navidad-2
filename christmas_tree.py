"""Árbol navideño de caracteres con regalos interactivos y música.

Ejecuta Run.bat para iniciar. Los textos editables están señalados al principio;
Chrismas.mpeg debe quedar junto a este archivo.
"""
import math
from pathlib import Path

import numpy as np

W = H = 805
rng = np.random.default_rng(7)
PROJECT_DIR = Path(__file__).resolve().parent

# === TEXTOS DE LA INTERFAZ: PUEDES CAMBIARLOS AQUÍ ===
WINDOW_TITLE = "Una sorpresa de Navidad"
INTRO_QUESTION = "¿Me quieres?"
INTRO_DESCRIPTION = "Este es un regalo para ti."
INTRO_HEART = "♥"
YES_LABEL = "Sí"
NO_LABEL = "No"
NO_REPLIES = (
    "¿No? ¿Segura? Piénsalo tantito...",
    "Mmm... creo que lo estás pensando mucho.",
    "¡Ándale, ya ponle que sí!",
    "No te hagas del rogar, dale al «Sí».",
    "¡Ya tengo tu regalo! ¡Córrele, ven!",
    "¡Vente, que la sorpresa te está esperando!",
    "Ese «No» se mueve, pero tu regalo no se va a abrir solo.",
    "¡Ya te dije que tengo tu regalo! ¡Córrele, ven por él!",
    "Una última oportunidad... bueno, casi.",
    "¡Anda, ven por tu regalo!",
)
MUSIC_INSTRUCTION = "Doble clic para reanudar o pausar la música."
GIFT_INSTRUCTION = "Un clic para interactuar con los regalos."
INTRO_WINDOW_LABEL = "SORPRESA.EXE"
INTRO_CLOSE_LABEL = "X"
GIFT_CLOSE_LABEL = "Cerrar"
NO_HINT = "El botón «No» intentará escaparse."
MUSIC_HINT_INITIAL = "Doble clic para reproducir o pausar la música."
MUSIC_HINT_PLAYING = "Música en reproducción - doble clic para pausar."
MUSIC_HINT_PAUSED = "Música en pausa - doble clic para continuar."
MUSIC_FILENAME = "Chrismas.mpeg"

# === REGALOS: CAMBIA TÍTULOS, MENSAJES O IMÁGENES AQUÍ ===
GIFT_CONTENTS = [
    {
        "title": "El peluche de Foxy",
        "image": "file.png",
        "message": "Quería darte un pequeño detalle hecho por mí para que cada vez que lo veas te acuerdes un poquito de mí y para acompañarte en tus aventuras",
    },
    {
        "title": "El peluche de Soshiro",
        "image": "file-2.png",
        "message": "Nunca podre competir con la competencia y mucho menos a alguien que tu amas, pero te juro de corazon que prefiero mil veces alegrarte el dia, I loviu ♡.",
    },
    {
        "title": "La colección de peluches de fnaf",
        "image": "file-3.png",
        "message": "Elegi estos peluches para ti por que son hermosos y dificiles de encontrar asi como tu lo eres y representa a que nunca te abandonaran mis emociones.",
    },
    {
        "title": "Duo Dinnamico",
        "image": "file-4.png",
        "message": "Solo quize que tu regalo fuera el que mas te alegrara como shoshiro.",
    },
    {
        "title": "Una carta para ti ♡",
        "image": None,
        "message": (
            "¡Feliz Navidad! Jo JO JO JO\n\n"
            "Que nunca te falten motivos para sonreír, momentos bonitos "
            "y personas que te quieran. Ojalá esta sorpresa te recuerde "
            "todo el cariño con el que fue preparada.\n\n"
            "Con mucho cariño tu chico loko."
        ),
    },
]

# === GEOMETRÍA Y COLORES DEL ÁRBOL ===
TREE_H, TREE_R, BASE_Y, TIERS = 2.5, 1.15, -1.2, 5
CAM_DIST, FOCAL, TILT = 9.0, 2250.0 * 805 / 900, 0.22

GOLD = (255, 205, 70)
RED = (230, 45, 50)
BAUBLES = [RED, GOLD, (70, 130, 255), (255, 125, 190), (255, 150, 40), (170, 90, 230)]

# Posición, tamaño, giro, colores y momento de aparición de cada regalo.
GIFT_LAYOUT = [
    (200, 1.20, (.55, .42, .50), 25, (150, 100, 210), GOLD, 0.00),
    (250, 1.05, (.42, .55, .42), -15, (60, 170, 90), RED, 0.25),
    (320, 1.30, (.60, .40, .50), 40, RED, GOLD, 0.50),
    (10, 1.20, (.45, .35, .45), 10, (60, 100, 230), RED, 0.75),
    (80, 1.25, (.50, .45, .50), -30, (235, 120, 40), GOLD, 1.00),
]


def rot_y(p, a):
    c, s = math.cos(a), math.sin(a)
    return p @ np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]).T


def tree_radius(h):
    """Calcula el radio de la copa según la altura, con capas caídas."""
    frac = (h * TIERS) % 1.0
    return TREE_R * (1 - h) * (0.62 + 0.38 * (1 - frac))


def sphere(center, radius, n):
    v = rng.normal(size=(n, 3))
    v /= np.linalg.norm(v, axis=1, keepdims=True)
    return np.asarray(center) + v * radius


def box_surface(size, n):
    """Genera puntos al azar sobre una caja y devuelve las normales de sus caras."""
    sx, sy, sz = size
    areas = np.array([sy * sz, sy * sz, sx * sz, sx * sz, sx * sy, sx * sy])
    face = rng.choice(6, n, p=areas / areas.sum())
    pts = rng.uniform(-.5, .5, (n, 3)) * np.array(size)
    nrm = np.zeros((n, 3))
    for f in range(6):
        m = face == f
        axis, sign = f // 2, (1 if f % 2 else -1)
        pts[m, axis] = sign * size[axis] / 2
        nrm[m, axis] = sign
    return pts, nrm


class Cloud:
    """Reúne puntos con su posición, color y momento de aparición."""

    def __init__(self):
        self._p, self._c, self._t = [], [], []

    def add(self, pts, color, t0):
        pts = np.asarray(pts, float).reshape(-1, 3)
        n = len(pts)
        self._p.append(pts)
        self._c.append(np.broadcast_to(np.asarray(color, float), (n, 3)).copy())
        self._t.append(np.broadcast_to(np.asarray(t0, float), (n,)).copy())

    def finish(self):
        self.pos = np.concatenate(self._p)
        self.col = np.clip(np.concatenate(self._c), 0, 255)
        self.t0 = np.concatenate(self._t)
        return self


def build_scene():
    """Construye el árbol, la nieve, los adornos y los cinco regalos."""
    cloud = Cloud()

    # Base de nieve
    n = 34000
    r = 1.8 * np.sqrt(rng.random(n))
    a = rng.random(n) * 2 * np.pi
    pts = np.stack([r * np.cos(a), np.full(n, BASE_Y - 0.02), r * np.sin(a)], 1)
    shade = 190 + rng.random((n, 1)) * 60
    cloud.add(pts, np.hstack([shade * .85, shade * .93, shade]), r * 0.35)

    # Tronco
    n = 120
    a = rng.random(n) * 2 * np.pi
    pts = np.stack([.13 * np.cos(a), BASE_Y + rng.random(n) * .3, .13 * np.sin(a)], 1)
    cloud.add(pts, (110, 70, 40), 0.2)

    # Copa del árbol: aparece desde abajo hacia arriba
    n = 22000
    h = rng.random(n) ** 0.85
    a = rng.random(n) * 2 * np.pi
    r = tree_radius(h) * (1 - rng.random(n) ** 3 * 0.85)
    pts = np.stack([r * np.cos(a), BASE_Y + h * TREE_H, r * np.sin(a)], 1)
    k = rng.random((n, 1))
    col = np.hstack([15 + 35 * k, 105 + 125 * k, 25 + 40 * k])
    cloud.add(pts, col, 0.4 + h * 2.8 + rng.random(n) * .25)

    # Guirnalda en espiral
    n = 3500
    h = np.sort(rng.uniform(0.07, 0.90, n))
    ang = h * 5.5 * 2 * np.pi
    r = tree_radius(h) * 1.04
    pts = np.stack([r * np.cos(ang), BASE_Y + h * TREE_H + rng.uniform(-.02, .02, n), r * np.sin(ang)], 1)
    cloud.add(pts, np.array(RED) * rng.uniform(.8, 1.1, (n, 1)), 3.4 + (h - .07) * 2.2)

    # Esferas de colores
    for i in range(20):
        h, a = rng.uniform(0.08, 0.85), rng.uniform(0, 2 * np.pi)
        r = tree_radius(h) * 0.97
        c = (r * math.cos(a), BASE_Y + h * TREE_H - .03, r * math.sin(a))
        cloud.add(sphere(c, .1, 260), BAUBLES[i % len(BAUBLES)], 4.6 + i * .12)

    # Estrella de la punta
    n, cy = 800, BASE_Y + TREE_H + 0.13
    star = []
    while len(star) < n:
        x, y = rng.uniform(-1, 1, 2)
        ang, rad = math.atan2(y, x), math.hypot(x, y)
        d = abs((ang - math.pi / 2 + math.pi / 5) % (2 * math.pi / 5) - math.pi / 5)
        if rad <= 1.0 + (0.42 - 1.0) * d / (math.pi / 5):
            star.append((x * .19, cy + y * .19, rng.uniform(-.04, .04)))
    cloud.add(star, (255, 215, 80), 4.2)

    # Regalos con listones cruzados y moños
    for deg, dist, size, yaw, color, rib, delay in GIFT_LAYOUT:
        a, y = math.radians(deg), math.radians(yaw)
        sx, sy, sz = size
        base = np.array([dist * math.cos(a), BASE_Y + sy / 2, dist * math.sin(a)])
        pts, nrm = box_surface(size, 3200)
        w = .06 * (sx + sz) / 1.0
        is_rib = ((np.abs(pts[:, 0]) < w) & (nrm[:, 0] == 0)) | ((np.abs(pts[:, 2]) < w) & (nrm[:, 2] == 0))
        col = np.where(is_rib[:, None], np.array(rib, float), np.array(color, float))
        col = col * rng.uniform(.85, 1.1, (len(pts), 1))
        t0 = 5.4 + delay + (pts[:, 1] / sy + .5) * .4 + is_rib * .35
        cloud.add(rot_y(pts, y) + base, col, t0)
        for sgn in (-1, 1):
            bow = sphere((sgn * .07, sy / 2 + .03, 0), .055, 40)
            cloud.add(rot_y(bow, y) + base, rib, 6.6 + delay)

    return cloud.finish()


def project(pos, angle):
    """Gira los puntos, inclina la cámara y aplica la perspectiva."""
    p = rot_y(pos, angle)
    c, s = math.cos(TILT), math.sin(TILT)
    y = p[:, 1] * c - p[:, 2] * s
    z = p[:, 1] * s + p[:, 2] * c
    k = FOCAL / (CAM_DIST - z)
    return W / 2 + p[:, 0] * k, H / 2 - y * k, z


# === DIBUJO DE LA ESCENA Y NIEVE ===
import time

# La pantalla usa celdas de caracteres de 5 x 7 píxeles. Los puntos se ordenan
# por profundidad y cada celda se dibuja con un carácter de color.
CW, CH = 5, 7
COLS, ROWS = W // CW, H // CH            # 161 x 115 cells for 805 x 805 px
GLYPH_ROWS = {
    "0": [".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."],
    "1": ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "#": [".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."],
    "$": ["..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."],
    "%": ["##..#", "##..#", "...#.", "..#..", ".#...", "#..##", "#..##"],
    "&": [".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"],
    "*": [".....", "#.#.#", ".###.", "#####", ".###.", "#.#.#", "....."],
    "+": [".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."],
    "=": [".....", ".....", "#####", ".....", "#####", ".....", "....."],
    "@": [".###.", "#...#", "#.###", "#.#.#", "#.###", "#....", ".###."],
}
GL = np.array([[[c == "#" for c in row] for row in GLYPH_ROWS[ch]] for ch in "01#$%&*+=@"])
GL = np.concatenate([GL, np.zeros((1, CH, CW), bool)])      # last entry = empty cell (index -1)
NSNOW = 380


def render(scene, snow, t, angle):
    """Dibuja la escena en una imagen RGB para el instante indicado."""
    vis = np.nonzero(scene.t0 <= t)[0]
    x, y, z = project(scene.pos[vis], angle)
    order = np.argsort(z)                                    # far -> near
    vis, x, y, z = vis[order], x[order], y[order], z[order]

    cx, cy = (x // CW).astype(np.int32), (y // CH).astype(np.int32)
    ok = (cx >= 0) & (cx < COLS) & (cy >= 0) & (cy < ROWS)
    vis, z, cell = vis[ok], z[ok], (cy * COLS + cx)[ok]

    shade = np.clip(0.45 + 0.55 * (z + 2.2) / 4.4, 0.45, 1.0)
    gid = np.full(ROWS * COLS, -1, np.int8)
    col = np.zeros((ROWS * COLS, 3), np.uint8)
    gid[cell] = (vis % 10).astype(np.int8)                   # nearest (last) point wins the cell
    col[cell] = (scene.col[vis] * shade[:, None]).astype(np.uint8)

    # Amplía las celdas a píxeles, oscureciendo el fondo de cada carácter
    mask = GL[gid.reshape(ROWS, COLS)].transpose(0, 2, 1, 3).reshape(H, W)
    px = np.repeat(np.repeat(col.reshape(ROWS, COLS, 3), CH, 0), CW, 1)
    mul = np.where(mask, 256, 97).astype(np.uint16)
    img = ((px.astype(np.uint16) * mul[..., None]) >> 8).astype(np.uint8)

    # Copos blancos dibujados encima de la escena
    sx, sy, sz = project(snow, angle)
    sx, sy = sx.astype(np.int32), sy.astype(np.int32)
    v = (255 * np.clip(0.5 + 0.5 * (sz + 2.2) / 4.4, 0.5, 1.0)).astype(np.uint8)
    for dx in (0, 1):
        for dy in (0, 1):
            m = (sx + dx >= 0) & (sx + dx < W) & (sy + dy >= 0) & (sy + dy < H)
            img[(sy + dy)[m], (sx + dx)[m]] = v[m, None]
    return img


# === VENTANAS, INTERACCIONES Y AUDIO ===
def main():
    import random
    import tkinter as tk
    from tkinter import messagebox
    import pygame

    pygame.init()

    scene = build_scene()
    snow = np.stack([rng.uniform(-3, 3, NSNOW), rng.uniform(BASE_Y, 2.4, NSNOW),
                     rng.uniform(-3, 3, NSNOW)], 1)
    fall, phase = rng.uniform(.25, .7, NSNOW), rng.uniform(0, 6.28, NSNOW)

    root = tk.Tk()
    root.withdraw()
    root.title(WINDOW_TITLE)
    root.resizable(False, False)
    screen_x = max(0, (root.winfo_screenwidth() - W) // 2)
    screen_y = max(0, (root.winfo_screenheight() - H) // 2)
    root.geometry(f"{W}x{H}+{screen_x}+{screen_y}")
    canvas = tk.Canvas(root, width=W, height=H, bg="black", highlightthickness=0)
    canvas.pack()
    photo = tk.PhotoImage(width=W, height=H)
    canvas.create_image(0, 0, image=photo, anchor="nw")
    hint = canvas.create_text(
        W // 2, H - 12, text=MUSIC_HINT_INITIAL,
        fill="#f3e8b0", font=("Courier New", 10), anchor="s",
    )

    state = {
        "t": 0.0, "angle": 0.0, "paused": False, "started": False,
        "last": time.time(),
    }
    music = {"loaded": False, "playing": False, "paused": False}
    gift_hitboxes = []

    def close():
        if pygame.mixer.get_init():
            pygame.mixer.quit()
        root.destroy()

    def key(e):
        if e.keysym == "Escape":
            close()
        elif e.keysym == "space":
            state["paused"] = not state["paused"]
        elif e.keysym.lower() == "r":
            state["t"] = 0.0

    root.bind("<Key>", key)
    root.protocol("WM_DELETE_WINDOW", close)

    # Ventana que muestra la imagen pixelada o la carta de cada regalo
    def show_gift(index):
        content = GIFT_CONTENTS[index]
        window = tk.Toplevel(root)
        window.title(content["title"])
        window.configure(bg="#080b14")
        window.resizable(False, False)
        window.transient(root)
        window.grab_set()
        window.geometry("640x680")

        title = tk.Label(
            window, text=content["title"], fg="#ffe58a", bg="#080b14",
            font=("Courier New", 17, "bold"),
        )
        title.pack(pady=(16, 8))

        if content["image"]:
            image_path = PROJECT_DIR / content["image"]
            try:
                image = tk.PhotoImage(file=str(image_path))
            except tk.TclError as error:
                messagebox.showerror(
                    "No se pudo abrir la imagen",
                    f"No se pudo cargar {image_path.name}:\n{error}",
                    parent=window,
                )
                window.destroy()
                return

            columns = 56
            rows = max(12, min(
                32, int(columns * image.height() / image.width() * 0.55)
            ))
            art = tk.Text(
                window, width=columns, height=rows, wrap="none",
                bg="#080b14", fg="#f0f0f0", insertbackground="#f0f0f0",
                font=("Courier New", 9), relief="flat", borderwidth=0,
                padx=4, pady=4,
            )
            art.pack(padx=10, pady=4)
            ramp = " .:-=+*#%@"
            color_tags = set()
            for row in range(rows):
                source_y = min(image.height() - 1, int((row + 0.5) * image.height() / rows))
                for column in range(columns):
                    source_x = min(image.width() - 1, int((column + 0.5) * image.width() / columns))
                    red, green, blue = image.get(source_x, source_y)
                    brightness = 0.2126 * red + 0.7152 * green + 0.0722 * blue
                    glyph = ramp[int((255 - brightness) * (len(ramp) - 1) / 255)]
                    if glyph == " ":
                        art.insert("end", glyph)
                        continue
                    levels = tuple(min(3, value // 64) for value in (red, green, blue))
                    tag = "rgb" + "".join(str(level) for level in levels)
                    if tag not in color_tags:
                        color = "#{:02x}{:02x}{:02x}".format(
                            *(level * 85 for level in levels)
                        )
                        art.tag_configure(tag, foreground=color)
                        color_tags.add(tag)
                    art.insert("end", glyph, tag)
                art.insert("end", "\n")
            art.configure(state="disabled")
        else:
            letter = tk.Text(
                window, width=56, height=16, wrap="word",
                bg="#fff8e6", fg="#241b16", font=("Courier New", 11),
                padx=18, pady=16, relief="flat", borderwidth=0,
            )
            letter.pack(padx=22, pady=10)
            letter.insert("1.0", content["message"])
            letter.configure(state="disabled")

        if content["image"]:
            message = tk.Label(
                window, text=content["message"], fg="#e8e8e8", bg="#080b14",
                font=("Courier New", 10), wraplength=560, justify="center",
            )
            message.pack(pady=(6, 8))

        tk.Button(
            window, text=GIFT_CLOSE_LABEL, command=window.destroy,
            fg="#101010", bg="#ffe58a", activebackground="#fff1bc",
            font=("Courier New", 10, "bold"), relief="raised", borderwidth=2,
        ).pack(pady=(4, 14))

    def update_gift_hitboxes():
        gift_hitboxes.clear()
        for index, gift in enumerate(GIFT_LAYOUT):
            deg, dist, size, yaw = gift[:4]
            delay = gift[6]
            if state["t"] < 5.4 + delay:
                continue
            a, y = math.radians(deg), math.radians(yaw)
            sx, sy, sz = size
            base = np.array([dist * math.cos(a), BASE_Y + sy / 2, dist * math.sin(a)])
            corners = np.array([
                (x, y_corner, z)
                for x in (-sx / 2, sx / 2)
                for y_corner in (-sy / 2, sy / 2)
                for z in (-sz / 2, sz / 2)
            ])
            screen_x, screen_y, _ = project(rot_y(corners, y) + base, state["angle"])
            gift_hitboxes.append((
                index,
                float(screen_x.min() - 8), float(screen_y.min() - 8),
                float(screen_x.max() + 8), float(screen_y.max() + 8),
            ))

    gift_click_job = {"id": None}

    def open_delayed_gift(index):
        gift_click_job["id"] = None
        show_gift(index)

    def on_click(event):
        selected = None
        closest_distance = float("inf")
        for index, left, top, right, bottom in gift_hitboxes:
            if left <= event.x <= right and top <= event.y <= bottom:
                center_x, center_y = (left + right) / 2, (top + bottom) / 2
                distance = (event.x - center_x) ** 2 + (event.y - center_y) ** 2
                if distance < closest_distance:
                    selected = index
                    closest_distance = distance
        if selected is not None:
            if gift_click_job["id"] is not None:
                root.after_cancel(gift_click_job["id"])
            gift_click_job["id"] = root.after(
                250, lambda gift=selected: open_delayed_gift(gift)
            )

    # Doble clic: iniciar, pausar o reanudar la canción
    def toggle_music(event):
        event.widget.focus_set()
        if gift_click_job["id"] is not None:
            root.after_cancel(gift_click_job["id"])
            gift_click_job["id"] = None
        music_path = PROJECT_DIR / MUSIC_FILENAME
        if not music["loaded"]:
            if not music_path.is_file():
                messagebox.showerror(
                    "No se encontró la música",
                    f"Coloca {MUSIC_FILENAME} en la misma carpeta que christmas_tree.py.",
                    parent=root,
                )
                return
            try:
                if pygame.mixer.get_init() is None:
                    pygame.mixer.init()
                pygame.mixer.music.load(str(music_path))
            except pygame.error as error:
                messagebox.showerror(
                    "No se pudo reproducir la música",
                    f"pygame no pudo abrir {MUSIC_FILENAME}:\n{error}",
                    parent=root,
                )
                return
            music["loaded"] = True

        if music["paused"]:
            pygame.mixer.music.unpause()
            music.update(playing=True, paused=False)
            canvas.itemconfigure(hint, text=MUSIC_HINT_PLAYING)
        elif music["playing"]:
            pygame.mixer.music.pause()
            music.update(playing=False, paused=True)
            canvas.itemconfigure(hint, text=MUSIC_HINT_PAUSED)
        else:
            pygame.mixer.music.play(-1)
            music.update(playing=True, paused=False)
            canvas.itemconfigure(hint, text=MUSIC_HINT_PLAYING)

    canvas.bind("<Button-1>", on_click)
    canvas.bind("<Double-Button-1>", toggle_music)

    def frame():
        if not state["started"]:
            return
        start = time.time()
        dt, state["last"] = start - state["last"], start
        if state["paused"]:
            dt = 0.0
        state["t"] += dt
        state["angle"] += dt * 0.5

        snow[:, 1] -= fall * dt
        snow[:, 0] += np.sin(state["t"] * 1.3 + phase) * .15 * dt
        gone = snow[:, 1] < BASE_Y
        snow[gone, 1] = 2.4
        snow[gone, 0] = rng.uniform(-3, 3, gone.sum())

        update_gift_hitboxes()
        img = render(scene, snow, state["t"], state["angle"])
        photo.configure(data=b"P6 %d %d 255\n" % (W, H) + img.tobytes())
        root.after(max(1, int(1000 / 30 - (time.time() - start) * 1000)), frame)   # objetivo: 30 FPS

    # Pantalla de bienvenida; sus textos configurables están al principio del archivo
    def start_tree():
        intro.destroy()
        root.deiconify()
        state["started"] = True
        state["last"] = time.time()
        canvas.focus_set()
        root.after(0, frame)

    intro = tk.Toplevel(root)
    intro.title(WINDOW_TITLE)
    intro.configure(bg="#050505")
    intro.resizable(False, False)
    intro_width, intro_height = 460, 360
    intro.geometry(
        f"{intro_width}x{intro_height}+"
        f"{max(0, (root.winfo_screenwidth() - intro_width) // 2)}+"
        f"{max(0, (root.winfo_screenheight() - intro_height) // 2)}"
    )
    intro_frame = tk.Frame(
        intro, bg="#050505", highlightbackground="#f4f4f4", highlightthickness=2,
    )
    intro_frame.pack(fill="both", expand=True, padx=2, pady=2)
    title_bar = tk.Frame(intro_frame, bg="#111111", height=30)
    title_bar.pack(fill="x")
    title_bar.pack_propagate(False)
    tk.Label(
        title_bar, text=f"  {INTRO_WINDOW_LABEL}", fg="#ffffff", bg="#111111",
        font=("Courier New", 10, "bold"), anchor="w",
    ).pack(side="left", fill="y")
    close_button = tk.Button(
        title_bar, text=INTRO_CLOSE_LABEL, command=close, fg="#ffffff", bg="#111111",
        activebackground="#333333", activeforeground="#ffffff",
        font=("Courier New", 10, "bold"), padx=10, relief="flat",
    )
    close_button.pack(side="right", fill="y")
    tk.Label(
        intro_frame, text=INTRO_QUESTION, fg="#ffffff", bg="#050505",
        font=("Courier New", 23, "bold"),
    ).pack(pady=(44, 8))
    description_row = tk.Frame(intro_frame, bg="#050505")
    description_row.pack(pady=(0, 10))
    tk.Label(
        description_row, text=INTRO_DESCRIPTION, fg="#c8c8c8", bg="#050505",
        font=("Courier New", 10),
    ).pack(side="left")
    tk.Label(
        description_row, text=INTRO_HEART, fg="#ff6b81", bg="#050505",
        font=("Segoe UI Symbol", 15, "bold"),
    ).pack(side="left", padx=(5, 0))
    tk.Label(
        intro_frame, text=MUSIC_INSTRUCTION, fg="#a9d8ff", bg="#050505",
        font=("Courier New", 9),
    ).pack(pady=(0, 4))
    tk.Label(
        intro_frame, text=GIFT_INSTRUCTION, fg="#a9d8ff", bg="#050505",
        font=("Courier New", 9),
    ).pack(pady=(0, 14))

    actions = tk.Frame(intro_frame, bg="#050505", width=390, height=55)
    actions.pack(pady=(0, 0))
    actions.pack_propagate(False)
    yes_button = tk.Button(
        actions, text=YES_LABEL, command=start_tree,
        fg="#101010", bg="#f4f4f4", activebackground="#dddddd",
        font=("Courier New", 11, "bold"), relief="raised", borderwidth=2,
    )
    yes_button.place(x=65, y=8, width=100, height=38)
    no_button = tk.Button(
        actions, text=NO_LABEL, fg="#101010", bg="#f4f4f4",
        activebackground="#dddddd", font=("Courier New", 11, "bold"),
        relief="raised", borderwidth=2,
    )
    no_button.place(x=225, y=8, width=85, height=38)

    no_count = {"value": 0}
    feedback = tk.Label(
        intro_frame, text=NO_HINT,
        fg="#a9d8ff", bg="#050505", font=("Courier New", 9),
    )
    feedback.pack(pady=(8, 0))

    def dodge_no(event):
        button = event.widget
        max_x = actions.winfo_width() - button.winfo_width() - 5
        new_x = random.randint(170, max(170, max_x))
        new_y = random.randint(0, max(0, actions.winfo_height() - button.winfo_height()))
        button.place(x=new_x, y=new_y)
        reply = NO_REPLIES[no_count["value"] % len(NO_REPLIES)]
        no_count["value"] += 1
        feedback.configure(text=reply)

    no_button.bind("<Enter>", dodge_no)
    no_button.bind("<Button-1>", dodge_no)

    intro.protocol("WM_DELETE_WINDOW", close)
    intro.lift()
    intro.focus_force()
    root.mainloop()


if __name__ == "__main__":
    main()