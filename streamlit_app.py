"""Public Streamlit entry point. It never executes christmas_tree.py as a desktop app."""
import importlib.util
import random
import time
from pathlib import Path

import numpy as np
import streamlit as st
from PIL import Image, ImageDraw, ImageFont


PROJECT_DIR = Path(__file__).resolve().parent
ORIGINAL_FILE = PROJECT_DIR / "christmas_tree.py"


@st.cache_resource
def load_original_tree():
    spec = importlib.util.spec_from_file_location("christmas_tree_original", ORIGINAL_FILE)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"No se pudo cargar {ORIGINAL_FILE.name}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    st.set_page_config(page_title="Una sorpresa de Navidad", page_icon="🎄", layout="wide")
    st.markdown(
        """
        <style>
        .stApp {
            background: radial-gradient(circle at 50% 18%, #10182b 0%, #05070c 58%, #020308 100%);
            color: #f5f5f5;
        }
        [data-testid="stHeader"] { background: transparent; }
        .snowfall { position: fixed; inset: 0; pointer-events: none; z-index: 9998; overflow: hidden; }
        .snowflake {
            position: absolute; top: -20px; width: 4px; height: 4px; border-radius: 50%;
            background: white; box-shadow: 0 0 6px white; animation: christmas-snow linear infinite;
        }
        @keyframes christmas-snow {
            0% { transform: translate3d(0, -5vh, 0) rotate(0deg); }
            100% { transform: translate3d(35px, 105vh, 0) rotate(360deg); }
        }
        .welcome {
            max-width: 520px; margin: 12vh auto 0; padding: 46px 34px 38px;
            text-align: center; border: 2px solid #e9e4c8; border-radius: 18px;
            background: rgba(5, 5, 5, .94); box-shadow: 0 18px 55px rgba(0, 0, 0, .55);
        }
        .welcome h1 { font-family: "Courier New", monospace; color: #fff; font-size: 34px; }
        .welcome p { color: #c8c8c8; font-size: 18px; }
        .welcome .heart { color: #ff6b81; font-size: 24px; }
        div[data-testid="stButton"] > button {
            border-radius: 10px; border: 1px solid #d7cc92;
            background: #f4f4f4; color: #101010; font-weight: 700;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    snow_html = "".join(
        (
            f'<span class="snowflake" style="left:{random.uniform(0, 100):.2f}%;'
            f'width:{random.uniform(3, 7):.1f}px;height:{random.uniform(3, 7):.1f}px;'
            f'animation-duration:{random.uniform(5, 12):.1f}s;'
            f'animation-delay:{random.uniform(-12, 0):.1f}s;"></span>'
        )
        for _ in range(100)
    )
    st.markdown(f'<div class="snowfall">{snow_html}</div>', unsafe_allow_html=True)

    if "started" not in st.session_state:
        st.session_state.started = False
    if "no_count" not in st.session_state:
        st.session_state.no_count = 0

    tree = load_original_tree()

    if not st.session_state.started:
        st.markdown(
            f"""
            <div class="welcome">
                <h1>{tree.INTRO_WINDOW_LABEL}</h1>
                <p>{tree.INTRO_QUESTION}</p>
                <p>{tree.INTRO_DESCRIPTION} <span class="heart">{tree.INTRO_HEART}</span></p>
                <p>{tree.MUSIC_INSTRUCTION}<br>{tree.GIFT_INSTRUCTION}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        _, center, _ = st.columns([1, 1.2, 1])
        with center:
            if st.button("Celi", type="primary", use_container_width=True):
                st.session_state.started = True
                st.rerun()
            if st.button(tree.NO_LABEL, use_container_width=True):
                reply = tree.NO_REPLIES[st.session_state.no_count % len(tree.NO_REPLIES)]
                st.session_state.no_count += 1
                st.warning(reply)
        st.caption(tree.NO_HINT)
        return

    scene = tree.build_scene()
    snow = np.stack(
        [
            tree.rng.uniform(-3, 3, tree.NSNOW),
            tree.rng.uniform(tree.BASE_Y, 2.4, tree.NSNOW),
            tree.rng.uniform(-3, 3, tree.NSNOW),
        ],
        1,
    )
    fall = tree.rng.uniform(.25, .7, tree.NSNOW)
    phase = tree.rng.uniform(0, 6.28, tree.NSNOW)
    elapsed = time.time() % 12
    snow[:, 1] -= fall * elapsed
    snow[:, 0] += np.sin(elapsed * 1.3 + phase) * .15 * elapsed
    gone = snow[:, 1] < tree.BASE_Y
    snow[gone, 1] = 2.4
    snow[gone, 0] = tree.rng.uniform(-3, 3, gone.sum())

    img = tree.render(scene, snow, 7.2, elapsed * 0.5)
    greeting_img = Image.fromarray(img, mode="RGB")
    draw = ImageDraw.Draw(greeting_img)

    star_point = np.array([[0.0, tree.BASE_Y + tree.TREE_H + 0.13, 0.0]])
    star_x, star_y, _ = tree.project(star_point, elapsed * 0.5)
    greeting = "Feliz Navidad"
    font = ImageFont.load_default()
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 38)
    except OSError:
        try:
            font = ImageFont.truetype(r"C:\Windows\Fonts\segoeui.ttf", 38)
        except OSError:
            pass

    box = draw.textbbox((0, 0), greeting, font=font)
    text_width = box[2] - box[0]
    text_x = int(star_x[0] - text_width / 2)
    text_y = max(12, int(star_y[0] - 58))
    draw.text(
        (text_x, text_y),
        greeting,
        font=font,
        fill=(255, 241, 168),
        stroke_width=3,
        stroke_fill=(80, 55, 10),
    )

    tree_column, video_column = st.columns([1.25, 0.75], gap="large")
    with tree_column:
        st.image(np.asarray(greeting_img), use_container_width=True)
    with video_column:
        st.markdown("## 🎬 Una sorpresa para Celi")
        video_path = PROJECT_DIR / tree.MUSIC_FILENAME
        if video_path.is_file():
            st.video(str(video_path))
        else:
            st.error(f"No se encontró {tree.MUSIC_FILENAME} en la carpeta del proyecto.")

    st.markdown("## 🎁 Los regalos")
    gift_columns = st.columns(5)
    for index, (column, content) in enumerate(zip(gift_columns, tree.GIFT_CONTENTS)):
        with column:
            if st.button(content["title"], key=f"gift_{index}", use_container_width=True):
                st.session_state.selected_gift = index

    if "selected_gift" in st.session_state:
        content = tree.GIFT_CONTENTS[st.session_state.selected_gift]
        with st.container(border=True):
            st.subheader(content["title"])
            if content["image"]:
                image_path = PROJECT_DIR / content["image"]
                if image_path.is_file():
                    st.image(str(image_path), use_container_width=True)
                else:
                    st.error(f"No se encontró {content['image']}.")
            st.write(content["message"])


if __name__ == "__main__":
    main()
