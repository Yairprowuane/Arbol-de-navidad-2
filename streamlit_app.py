import base64
import json
import mimetypes
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

PROJECT_DIR = Path(__file__).resolve().parent

st.set_page_config(
    page_title="Una sorpresa de Navidad",
    page_icon="🎄",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
        #MainMenu, header, footer, [data-testid="stToolbar"], [data-testid="stHeader"] {
            display: none !important;
        }
        .stApp {
            background-color: #050505 !important;
        }
        .block-container {
            padding: 0 !important;
            max-width: 100% !important;
        }
        iframe {
            border: none !important;
            display: block !important;
            width: 100vw !important;
            height: 100vh !important;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


def file_to_data_uri(filename: str) -> str:
    path = PROJECT_DIR / filename
    if not path.is_file():
        raise FileNotFoundError(f"No se encontró el recurso requerido: {path}")
    mime = (
        "audio/mpeg"
        if filename.lower().endswith(".mpeg")
        else mimetypes.guess_type(str(path))[0]
    )
    if not mime:
        mime = "audio/mpeg" if filename.lower().endswith(".mpeg") else "image/png"
    b64 = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{b64}"


GIFTS = [
    {
        "title": "El peluche de Foxy",
        "image": file_to_data_uri("file.png"),
        "message": "Quería darte un pequeño detalle hecho por mí para que cada vez que lo veas te acuerdes un poquito de mí y para acompañarte en tus aventuras",
    },
    {
        "title": "El peluche de Soshiro",
        "image": file_to_data_uri("file-2.png"),
        "message": "Nunca podre competir con la competencia y mucho menos a alguien que tu amas, pero te juro de corazon que prefiero mil veces alegrarte el dia, I loviu ♡.",
    },
    {
        "title": "La colección de peluches de fnaf",
        "image": file_to_data_uri("file-3.png"),
        "message": "Elegi estos peluches para ti por que son hermosos y dificiles de encontrar asi como tu lo eres y representa a que nunca te abandonaran mis emociones.",
    },
    {
        "title": "Duo Dinnamico",
        "image": file_to_data_uri("file-4.png"),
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

AUDIO_URI = file_to_data_uri("Chrismas.mpeg")

HTML_APP = f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; user-select: none; }}
  body {{
    background: #050505;
    color: #fff;
    font-family: "Courier New", Courier, monospace;
    display: flex;
    justify-content: center;
    align-items: center;
    min-height: 100vh;
    overflow: hidden;
  }}
  #intro-window {{
    width: min(460px, 92vw);
    background: #050505;
    border: 2px solid #f4f4f4;
    box-shadow: 0 0 35px rgba(255, 255, 255, 0.12);
    z-index: 10;
  }}
  .title-bar {{
    background: #111111;
    height: 30px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0 10px;
    border-bottom: 1px solid #222;
    font-weight: bold;
    font-size: 13px;
  }}
  .intro-body {{
    padding: 36px 20px 26px;
    text-align: center;
  }}
  .intro-body h1 {{
    font-size: 30px;
    margin-bottom: 10px;
  }}
  .desc {{
    color: #c8c8c8;
    font-size: 14px;
    margin-bottom: 12px;
  }}
  .heart {{
    color: #ff6b81;
    font-size: 19px;
  }}
  .hint-blue {{
    color: #a9d8ff;
    font-size: 12px;
    margin-bottom: 5px;
  }}
  .actions {{
    position: relative;
    width: 100%;
    height: 75px;
    margin-top: 14px;
  }}
  .btn {{
    background: #f4f4f4;
    color: #101010;
    border: 2px outset #ffffff;
    font-family: "Courier New", monospace;
    font-weight: bold;
    font-size: 15px;
    cursor: pointer;
    position: absolute;
  }}
  .btn:active {{ border-style: inset; }}
  #btn-yes {{
    width: 105px;
    height: 38px;
    left: 16%;
    top: 16px;
  }}
  #btn-no {{
    width: 90px;
    height: 38px;
    left: 58%;
    top: 16px;
    transition: left 0.08s ease, top 0.08s ease;
  }}
  #no-feedback {{
    color: #a9d8ff;
    font-size: 12px;
    margin-top: 8px;
    min-height: 18px;
  }}
  #scene-container {{
    display: none;
    position: relative;
    width: min(805px, 98vw, 98vh);
    height: min(805px, 98vw, 98vh);
    justify-content: center;
    align-items: center;
  }}
  canvas {{
    width: 100%;
    height: 100%;
    object-fit: contain;
    background: #000;
    cursor: pointer;
    border: 1px solid #1a1a1a;
    outline: none;
  }}
  #music-hint {{
    position: absolute;
    bottom: 12px;
    left: 50%;
    transform: translateX(-50%);
    color: #f3e8b0;
    font-size: 13px;
    background: rgba(0, 0, 0, 0.65);
    padding: 4px 12px;
    border-radius: 6px;
    pointer-events: none;
    white-space: nowrap;
  }}
  #gift-modal {{
    display: none;
    position: fixed;
    inset: 0;
    background: rgba(0, 0, 0, 0.78);
    justify-content: center;
    align-items: center;
    z-index: 50;
    padding: 14px;
  }}
  .modal-card {{
    background: #080b14;
    border: 2px solid #ffe58a;
    width: min(640px, 95vw);
    max-height: 92vh;
    overflow-y: auto;
    padding: 20px;
    text-align: center;
    box-shadow: 0 0 30px rgba(255, 229, 138, 0.2);
  }}
  .modal-title {{
    color: #ffe58a;
    font-size: 21px;
    font-weight: bold;
    margin-bottom: 12px;
  }}
  #ascii-art {{
    font-family: "Courier New", monospace;
    font-size: clamp(6px, 1.45vw, 10px);
    line-height: 1.05;
    letter-spacing: 1px;
    white-space: pre;
    overflow-x: auto;
    background: #05070e;
    padding: 10px;
    margin: 0 auto 14px;
    display: inline-block;
    border: 1px solid #1d253b;
  }}
  .letter-box {{
    background: #fff8e6;
    color: #241b16;
    padding: 20px;
    text-align: left;
    white-space: pre-wrap;
    font-size: 14px;
    line-height: 1.5;
    margin-bottom: 14px;
  }}
  .modal-msg {{
    color: #e8e8e8;
    font-size: 13px;
    line-height: 1.45;
    margin-bottom: 16px;
  }}
  .close-btn {{
    background: #ffe58a;
    color: #101010;
    border: 2px outset #fff5cc;
    padding: 7px 22px;
    font-family: "Courier New", monospace;
    font-weight: bold;
    cursor: pointer;
  }}
</style>
</head>
<body>

<div id="intro-window">
  <div class="title-bar">
    <span>SORPRESA.EXE</span>
    <span>X</span>
  </div>
  <div class="intro-body">
    <h1>¿Me quieres?</h1>
    <div class="desc">Este es un regalo para ti. <span class="heart">♥</span></div>
    <div class="hint-blue">Doble clic en el árbol para reproducir o pausar la música.</div>
    <div class="hint-blue">Un clic sobre los regalos para abrirlos.</div>
    <div class="actions" id="actions-box">
      <button class="btn" id="btn-yes">Sí</button>
      <button class="btn" id="btn-no">No</button>
    </div>
    <div id="no-feedback">El botón «No» intentará escaparse.</div>
  </div>
</div>

<div id="scene-container">
  <canvas id="tree-canvas" width="805" height="805" tabindex="0"></canvas>
  <div id="music-hint">Doble clic para reproducir o pausar la música.</div>
</div>

<div id="gift-modal">
  <div class="modal-card">
    <div class="modal-title" id="modal-title"></div>
    <div id="modal-body"></div>
    <div class="modal-msg" id="modal-msg"></div>
    <button class="close-btn" id="modal-close">Cerrar</button>
  </div>
</div>

<audio id="bg-music" loop preload="auto" src="{AUDIO_URI}"></audio>

<script>
const GIFTS = {json.dumps(GIFTS)};
const NO_REPLIES = new Array(
  "¿No? ¿Segura? Piénsalo tantito...",
  "Mmm... creo que lo estás pensando mucho.",
  "¡Ándale, ya ponle que sí!",
  "No te hagas del rogar, dale al «Sí».",
  "¡Ya tengo tu regalo! ¡Córrele, ven!",
  "¡Vente, que la sorpresa te está esperando!",
  "Ese «No» se mueve, pero tu regalo no se va a abrir solo.",
  "¡Ya te dije que tengo tu regalo! ¡Córrele, ven por él!",
  "Una última oportunidad... bueno, casi.",
  "¡Anda, ven por tu regalo!"
);

let noCount = 0;
const btnNo = document.getElementById("btn-no");
const actionsBox = document.getElementById("actions-box");
const noFeedback = document.getElementById("no-feedback");

function dodgeNo(e) {{
  if (e) e.preventDefault();
  const maxX = Math.max(10, actionsBox.clientWidth - btnNo.offsetWidth - 8);
  const maxY = Math.max(4, actionsBox.clientHeight - btnNo.offsetHeight - 4);
  const nx = Math.floor(Math.random() * maxX);
  const ny = Math.floor(Math.random() * maxY);
  btnNo.style.left = nx + "px";
  btnNo.style.top = ny + "px";
  noFeedback.textContent = NO_REPLIES[noCount % NO_REPLIES.length];
  noCount++;
}}
btnNo.addEventListener("mouseenter", dodgeNo);
btnNo.addEventListener("touchstart", dodgeNo, {{ passive: false }});
btnNo.addEventListener("click", dodgeNo);

const audio = document.getElementById("bg-music");
const musicHint = document.getElementById("music-hint");
let started = false;

document.getElementById("btn-yes").addEventListener("click", () => {{
  document.getElementById("intro-window").style.display = "none";
  document.getElementById("scene-container").style.display = "flex";
  started = true;
  lastTime = performance.now();
  canvas.focus();
  requestAnimationFrame(loop);
}});

const W = 805, H = 805;
const CW = 5, CH = 7;
const COLS = Math.floor(W / CW), ROWS = Math.floor(H / CH);
const TREE_H = 2.5, TREE_R = 1.15, BASE_Y = -1.2, TIERS = 5;
const CAM_DIST = 9.0, FOCAL = 2250.0 * 805 / 900, TILT = 0.22;
const CHARS = new Array("0", "1", "#", "$", "%", "&", "*", "+", "=", "@");
const GLYPH_ROWS = {{
"0": new Array(".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
"1": new Array("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
"#": new Array(".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."),
"$": new Array("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
"%": new Array("##..#", "##..#", "...#.", "..#..", ".#...", "#..##", "#..##"),
"&": new Array(".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
"*": new Array(".....", "#.#.#", ".###.", "#####", ".###.", "#.#.#", "....."),
"+": new Array(".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
"=": new Array(".....", ".....", "#####", ".....", "#####", ".....", "....."),
"@": new Array(".###.", "#...#", "#.###", "#.#.#", "#.###", "#....", ".###.")
}};
const GOLD = new Array(255, 205, 70);
const RED = new Array(230, 45, 50);
const BAUBLES = new Array(
RED,
GOLD,
new Array(70, 130, 255),
new Array(255, 125, 190),
new Array(255, 150, 40),
new Array(170, 90, 230)
);
const GIFT_LAYOUT = new Array(
new Array(200, 1.20, new Array(0.55, 0.42, 0.50), 25, new Array(150, 100, 210), GOLD, 0.00),
new Array(250, 1.05, new Array(0.42, 0.55, 0.42), -15, new Array(60, 170, 90), RED, 0.25),
new Array(320, 1.30, new Array(0.60, 0.40, 0.50), 40, RED, GOLD, 0.50),
new Array(10, 1.20, new Array(0.45, 0.35, 0.45), 10, new Array(60, 100, 230), RED, 0.75),
new Array(80, 1.25, new Array(0.50, 0.45, 0.50), -30, new Array(235, 120, 40), GOLD, 1.00)
);
function treeRadius(h) {{
const frac = (h * TIERS) % 1.0;
return TREE_R * (1 - h) * (0.62 + 0.38 * (1 - frac));
}}
function rotY(x, y, z, a) {{
const c = Math.cos(a), s = Math.sin(a);
return new Array(x * c + z * s, y, -x * s + z * c);
}}
function projectPt(x, y, z, angle) {{
const rot = rotY(x, y, z, angle);
const rx = rot[0], ry = rot[1], rz = rot[2];
const c = Math.cos(TILT), s = Math.sin(TILT);
const py = ry * c - rz * s;
const pz = ry * s + rz * c;
const k = FOCAL / (CAM_DIST - pz);
return new Array(W / 2 + rx * k, H / 2 - py * k, pz);
}}
const points = new Array();
function addPt(x, y, z, r, g, b, t0) {{
points.push({{ x: x, y: y, z: z, r: r, g: g, b: b, t0: t0, ch: CHARS[points.length % 10] }});
}}
for (let i = 0; i < 34000; i++) {{
const r = 1.8 * Math.sqrt(Math.random());
const a = Math.random() * Math.PI * 2;
const sh = 190 + Math.random() * 60;
addPt(r * Math.cos(a), BASE_Y - 0.02, r * Math.sin(a), sh * 0.85, sh * 0.93, sh, r * 0.35);
}}
for (let i = 0; i < 120; i++) {{
const a = Math.random() * Math.PI * 2;
addPt(0.13 * Math.cos(a), BASE_Y + Math.random() * 0.3, 0.13 * Math.sin(a), 110, 70, 40, 0.2);
}}
for (let i = 0; i < 22000; i++) {{
const h = Math.pow(Math.random(), 0.85);
const a = Math.random() * Math.PI * 2;
const r = treeRadius(h) * (1 - Math.pow(Math.random(), 3) * 0.85);
const k = Math.random();
addPt(r * Math.cos(a), BASE_Y + h * TREE_H, r * Math.sin(a), 15 + 35 * k, 105 + 125 * k, 25 + 40 * k, 0.4 + h * 2.8 + Math.random() * 0.25);
}}
for (let i = 0; i < 3500; i++) {{
const h = 0.07 + Math.random() * 0.83;
const ang = h * 5.5 * Math.PI * 2;
const r = treeRadius(h) * 1.04;
const f = 0.8 + Math.random() * 0.3;
addPt(r * Math.cos(ang), BASE_Y + h * TREE_H + (Math.random() - 0.5) * 0.04, r * Math.sin(ang), RED[0] * f, RED[1] * f, RED[2] * f, 3.4 + (h - 0.07) * 2.2);
}}
for (let i = 0; i < 20; i++) {{
const h = 0.08 + Math.random() * 0.77;
const a = Math.random() * Math.PI * 2;
const r = treeRadius(h) * 0.97;
const cx = r * Math.cos(a), cy = BASE_Y + h * TREE_H - 0.03, cz = r * Math.sin(a);
const col = BAUBLES[i % BAUBLES.length];
for (let j = 0; j < 260; j++) {{
const u = Math.random() * 2 - 1, th = Math.random() * Math.PI * 2;
const s = Math.sqrt(1 - u * u);
addPt(cx + s * Math.cos(th) * 0.1, cy + u * 0.1, cz + s * Math.sin(th) * 0.1, col[0], col[1], col[2], 4.6 + i * 0.12);
}}
}}
const starY = BASE_Y + TREE_H + 0.13;
let starCount = 0;
while (starCount < 800) {{
const x = Math.random() * 2 - 1, y = Math.random() * 2 - 1;
const ang = Math.atan2(y, x), rad = Math.hypot(x, y);
const d = Math.abs(((ang - Math.PI / 2 + Math.PI / 5) % (2 * Math.PI / 5) + 2 * Math.PI / 5) % (2 * Math.PI / 5) - Math.PI / 5);
if (rad <= 1.0 + (0.42 - 1.0) * d / (Math.PI / 5)) {{
addPt(x * 0.19, starY + y * 0.19, (Math.random() - 0.5) * 0.08, 255, 215, 80, 4.2);
starCount++;
}}
}}
for (let gIdx = 0; gIdx < GIFT_LAYOUT.length; gIdx++) {{
const gItem = GIFT_LAYOUT[gIdx];
const deg = gItem[0], dist = gItem[1], size = gItem[2], yaw = gItem[3], color = gItem[4], rib = gItem[5], delay = gItem[6];
const sx = size[0], sy = size[1], sz = size[2];
const a = deg * Math.PI / 180, yRad = yaw * Math.PI / 180;
const bx = dist * Math.cos(a), by = BASE_Y + sy / 2, bz = dist * Math.sin(a);
const w = 0.06 * (sx + sz);
const faceAreas = new Array(sy * sz, sy * sz, sx * sz, sx * sz, sx * sy, sx * sy);
const totalFaceArea = faceAreas.reduce((sum, area) => sum + area, 0);
for (let i = 0; i < 3200; i++) {{
let faceChoice = Math.random() * totalFaceArea, face = 0;
while (faceChoice >= faceAreas[face]) {{
faceChoice -= faceAreas[face];
face++;
}}
let px = (Math.random() - 0.5) * sx, py = (Math.random() - 0.5) * sy, pz = (Math.random() - 0.5) * sz;
const axis = Math.floor(face / 2), sign = face % 2 ? 1 : -1;
if (axis === 0) px = sign * sx / 2;
if (axis === 1) py = sign * sy / 2;
if (axis === 2) pz = sign * sz / 2;
const isRib = (Math.abs(px) < w && axis !== 0) || (Math.abs(pz) < w && axis !== 2);
const c = isRib ? rib : color;
const f = 0.85 + Math.random() * 0.25;
const rot = rotY(px, py, pz, yRad);
addPt(rot[0] + bx, rot[1] + by, rot[2] + bz, c[0] * f, c[1] * f, c[2] * f, 5.4 + delay + (py / sy + 0.5) * 0.4 + (isRib ? 0.35 : 0));
}}
for (let sign of [-1, 1]) {{
for (let i = 0; i < 40; i++) {{
const u = Math.random() * 2 - 1, th = Math.random() * Math.PI * 2;
const s = Math.sqrt(1 - u * u);
const bow = rotY(
sign * 0.07 + s * Math.cos(th) * 0.055,
sy / 2 + 0.03 + u * 0.055,
s * Math.sin(th) * 0.055,
yRad
);
addPt(bow[0] + bx, bow[1] + by, bow[2] + bz, rib[0], rib[1], rib[2], 6.6 + delay);
}}
}}
}}
const snow = new Array();
for (let i = 0; i < 380; i++) {{
snow.push({{
x: (Math.random() - 0.5) * 6,
y: BASE_Y + Math.random() * (2.4 - BASE_Y),
z: (Math.random() - 0.5) * 6,
fall: 0.25 + Math.random() * 0.45,
phase: Math.random() * 6.28
}});
}}
const canvas = document.getElementById("tree-canvas");
const ctx = canvas.getContext("2d");
const frameImage = ctx.createImageData(W, H);
const pixels = frameImage.data;
const FRAME_INTERVAL = 1000 / 30;
let t = 0, angle = 0, lastTime = performance.now(), lastFrame = 0;
let paused = false;
let giftHitboxes = new Array();
const gridZ = new Float32Array(COLS * ROWS);
const gridIdx = new Int32Array(COLS * ROWS);
document.addEventListener("keydown", (e) => {{
if (modal.style.display === "flex") {{
if (e.key === "Escape") modal.style.display = "none";
return;
}}
if (!started) return;
if (e.code === "Space") {{
e.preventDefault();
paused = !paused;
lastTime = performance.now();
}} else if (e.key.toLowerCase() === "r") {{
t = 0;
lastTime = performance.now();
}}
}});
function updateHitboxes() {{
giftHitboxes = new Array();
for (let idx = 0; idx < GIFT_LAYOUT.length; idx++) {{
const gItem = GIFT_LAYOUT[idx];
const deg = gItem[0], dist = gItem[1], size = gItem[2], yaw = gItem[3], delay = gItem[6];
if (t < 5.4 + delay) continue;
const sx = size[0], sy = size[1], sz = size[2];
const a = deg * Math.PI / 180, yRad = yaw * Math.PI / 180;
const bx = dist * Math.cos(a), by = BASE_Y + sy / 2, bz = dist * Math.sin(a);
let minX = Infinity, minY = Infinity, maxX = -Infinity, maxY = -Infinity;
const dxs = new Array(-sx / 2, sx / 2);
const dys = new Array(-sy / 2, sy / 2);
const dzs = new Array(-sz / 2, sz / 2);
for (let ix = 0; ix < 2; ix++) {{
for (let iy = 0; iy < 2; iy++) {{
for (let iz = 0; iz < 2; iz++) {{
const rot = rotY(dxs[ix], dys[iy], dzs[iz], yRad);
const pr = projectPt(rot[0] + bx, rot[1] + by, rot[2] + bz, angle);
if (pr[0] < minX) minX = pr[0];
if (pr[1] < minY) minY = pr[1];
if (pr[0] > maxX) maxX = pr[0];
if (pr[1] > maxY) maxY = pr[1];
}}
}}
}}
giftHitboxes.push({{ idx: idx, left: minX - 10, top: minY - 10, right: maxX + 10, bottom: maxY + 10 }});
}}
}}
function loop(now) {{
if (!started) return;
if (now - lastFrame < FRAME_INTERVAL) {{
requestAnimationFrame(loop);
return;
}}
lastFrame = now;
const dt = Math.min(0.05, (now - lastTime) / 1000);
lastTime = now;
t += paused ? 0 : dt;
angle += paused ? 0 : dt * 0.5;
pixels.fill(0);
gridZ.fill(-999);
gridIdx.fill(-1);
for (let i = 0; i < points.length; i++) {{
const p = points[i];
if (p.t0 > t) continue;
const pr = projectPt(p.x, p.y, p.z, angle);
const cx = Math.floor(pr[0] / CW), cy = Math.floor(pr[1] / CH);
if (cx >= 0 && cx < COLS && cy >= 0 && cy < ROWS) {{
const cell = cy * COLS + cx;
if (pr[2] > gridZ[cell]) {{
gridZ[cell] = pr[2];
gridIdx[cell] = i;
}}
}}
}}
for (let cy = 0; cy < ROWS; cy++) {{
for (let cx = 0; cx < COLS; cx++) {{
const idx = gridIdx[cy * COLS + cx];
if (idx === -1) continue;
const p = points[idx];
const sz = gridZ[cy * COLS + cx];
const shade = Math.max(0.45, Math.min(1.0, 0.45 + 0.55 * (sz + 2.2) / 4.4));
const r = Math.floor(p.r * shade), g = Math.floor(p.g * shade), b = Math.floor(p.b * shade);
const glyph = GLYPH_ROWS[p.ch];
for (let gy = 0; gy < CH; gy++) {{
for (let gx = 0; gx < CW; gx++) {{
const offset = ((cy * CH + gy) * W + cx * CW + gx) * 4;
const bright = glyph[gy][gx] === "#";
pixels[offset] = bright ? r : Math.floor(r * 97 / 256);
pixels[offset + 1] = bright ? g : Math.floor(g * 97 / 256);
pixels[offset + 2] = bright ? b : Math.floor(b * 97 / 256);
pixels[offset + 3] = 255;
}}
}}
}}
}}
for (let i = 0; i < snow.length; i++) {{
const s = snow[i];
if (!paused) {{
s.y -= s.fall * dt;
s.x += Math.sin(t * 1.3 + s.phase) * 0.15 * dt;
}}
if (s.y < BASE_Y) {{
s.y = 2.4;
s.x = (Math.random() - 0.5) * 6;
}}
const pr = projectPt(s.x, s.y, s.z, angle);
const v = Math.floor(255 * Math.max(0.5, Math.min(1.0, 0.5 + 0.5 * (pr[2] + 2.2) / 4.4)));
const snowX = Math.floor(pr[0]), snowY = Math.floor(pr[1]);
for (let dx = 0; dx < 2; dx++) {{
for (let dy = 0; dy < 2; dy++) {{
const x = snowX + dx, y = snowY + dy;
if (x < 0 || x >= W || y < 0 || y >= H) continue;
const offset = (y * W + x) * 4;
pixels[offset] = v;
pixels[offset + 1] = v;
pixels[offset + 2] = v;
pixels[offset + 3] = 255;
}}
}}
}}
ctx.putImageData(frameImage, 0, 0);
if (t > 4.2) {{
const stPr = projectPt(0, starY + 0.18, 0, angle);
ctx.save();
ctx.font = "bold 30px 'Courier New', monospace";
ctx.textAlign = "center";
ctx.lineWidth = 4;
ctx.strokeStyle = "#50370a";
ctx.strokeText("Feliz Navidad", stPr[0], Math.max(20, stPr[1] - 48));
ctx.fillStyle = "#fff1a8";
ctx.fillText("Feliz Navidad", stPr[0], Math.max(20, stPr[1] - 48));
ctx.restore();
}}
updateHitboxes();
requestAnimationFrame(loop);
}}
let clickTimer = null;
canvas.addEventListener("click", (e) => {{
const rect = canvas.getBoundingClientRect();
const scaleX = W / rect.width, scaleY = H / rect.height;
const mx = (e.clientX - rect.left) * scaleX;
const my = (e.clientY - rect.top) * scaleY;
let selected = null, bestDist = Infinity;
for (let i = 0; i < giftHitboxes.length; i++) {{
const box = giftHitboxes[i];
if (mx >= box.left && mx <= box.right && my >= box.top && my <= box.bottom) {{
const cx = (box.left + box.right) / 2, cy = (box.top + box.bottom) / 2;
const d = (mx - cx) ** 2 + (my - cy) ** 2;
if (d < bestDist) {{ bestDist = d; selected = box.idx; }}
}}
}}
if (selected !== null) {{
clearTimeout(clickTimer);
clickTimer = setTimeout(() => openGift(selected), 230);
}}
}});
canvas.addEventListener("dblclick", () => {{
clearTimeout(clickTimer);
if (!audio.src) return;
if (audio.paused) {{
audio.play().then(() => {{
musicHint.textContent = "Música en reproducción - doble clic para pausar.";
}}).catch((error) => {{
musicHint.textContent = "No se pudo reproducir la música.";
console.error("No se pudo reproducir Chrismas.mpeg:", error);
}});
}} else {{
audio.pause();
musicHint.textContent = "Música en pausa - doble clic para continuar.";
}}
}});
const modal = document.getElementById("gift-modal");
const modalTitle = document.getElementById("modal-title");
const modalBody = document.getElementById("modal-body");
const modalMsg = document.getElementById("modal-msg");
function openGift(idx) {{
const gift = GIFTS[idx];
modalTitle.textContent = gift.title;
modalBody.innerHTML = "";
modalMsg.textContent = gift.image ? gift.message : "";
if (!gift.image) {{
const letter = document.createElement("div");
letter.className = "letter-box";
letter.textContent = gift.message;
modalBody.appendChild(letter);
modal.style.display = "flex";
return;
}}
const img = new Image();
img.onload = () => {{
const cols = 56;
const rows = Math.max(12, Math.min(32, Math.round(cols * (img.height / img.width) * 0.55)));
const off = document.createElement("canvas");
off.width = cols;
off.height = rows;
const octx = off.getContext("2d");
octx.drawImage(img, 0, 0, cols, rows);
const data = octx.getImageData(0, 0, cols, rows).data;
const ramp = " .:-=+*#%@";
const pre = document.createElement("div");
pre.id = "ascii-art";
let html = "";
for (let y = 0; y < rows; y++) {{
for (let x = 0; x < cols; x++) {{
const p = (y * cols + x) * 4;
const r = data[p], g = data[p + 1], b = data[p + 2];
const lum = 0.2126 * r + 0.7152 * g + 0.0722 * b;
const ch = ramp[Math.floor((255 - lum) * (ramp.length - 1) / 255)];
if (ch === " ") {{
html += " ";
}} else {{
const q = (v) => Math.min(3, Math.floor(v / 64)) * 85;
html += '<span style="color:rgb(' + q(r) + ',' + q(g) + ',' + q(b) + ')">' + ch + '</span>';
}}
}}
html += "\\n";
}}
pre.innerHTML = html;
modalBody.appendChild(pre);
modal.style.display = "flex";
}};
img.src = gift.image;
}}
document.getElementById("modal-close").addEventListener("click", () => {{
modal.style.display = "none";
}});
</script>
</body>
</html>
"""
components.html(HTML_APP, height=850, scrolling=False)
