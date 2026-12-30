import asyncio
import json
import os
import sqlite3
import textwrap
import edge_tts
from gtts import gTTS
import pandas as pd
from PIL import Image, ImageDraw, ImageFont
from moviepy.editor import AudioFileClip, ImageClip, concatenate_videoclips

WIDTH, HEIGHT = 1280, 720
BG_COLOR = (15, 23, 42)
CARD_COLOR = (30, 41, 59)
ACCENT_COLOR = (56, 189, 248)
TEXT_COLOR = (248, 250, 252)
MUTED_COLOR = (148, 163, 184)

def setup_database():
    conn = sqlite3.connect(":memory:")
    data = [
        ("Ananya", "Engineering", 120000),
        ("Priya", "Engineering", 95000),
        ("Rahul", "Engineering", 95000),
        ("Vikram", "Engineering", 80000),
        ("Meera", "Sales", 110000),
        ("Arjun", "Sales", 90000),
        ("Sneha", "Sales", 75000),
    ]
    df = pd.DataFrame(data, columns=["emp_name", "department", "salary"])
    df.to_sql("employees", conn, index=False, if_exists="replace")
    return conn

def get_font(size, bold=False):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "arialbd.ttf" if bold else "arial.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()

def render_slide(scene, conn, out_png, ep_num, topic):
    img = Image.new("RGB", (WIDTH, HEIGHT), BG_COLOR)
    draw = ImageDraw.Draw(img)

    font_tag = get_font(20, bold=True)
    font_title = get_font(36, bold=True)
    font_body = get_font(26, bold=False)
    font_code = get_font(20, bold=False)

    draw.rectangle([50, 40, 1230, 680], fill=CARD_COLOR, outline=ACCENT_COLOR, width=2)
    draw.text((85, 65), f"QUERYLORE EPISODE #{ep_num}  |  {topic.upper()}", fill=ACCENT_COLOR, font=font_tag)
    draw.text((85, 105), scene["title"], fill=TEXT_COLOR, font=font_title)
    draw.line([(85, 160), (1195, 160)], fill=MUTED_COLOR, width=2)

    y_cursor = 185
    if scene["visual_type"] == "text_card":
        for line in scene["body"].split("\n"):
            wrapped = textwrap.fill(line, width=68)
            draw.text((85, y_cursor), wrapped, fill=TEXT_COLOR, font=font_body)
            y_cursor += 65 * (wrapped.count("\n") + 1)

    elif scene["visual_type"] == "run_sql":
        query = scene["sql_query"]
        draw.text((85, y_cursor), "SQL QUERY EXECUTED:", fill=ACCENT_COLOR, font=font_tag)
        y_cursor += 30
        for q_line in query.split("\n"):
            draw.text((100, y_cursor), q_line, fill=(167, 243, 208), font=font_code)
            y_cursor += 28

        y_cursor += 20
        draw.text((85, y_cursor), "LIVE OUTPUT:", fill=ACCENT_COLOR, font=font_tag)
        y_cursor += 30
        result_df = pd.read_sql_query(query, conn)
        table_str = result_df.to_string(index=False)
        for t_line in table_str.split("\n"):
            draw.text((100, y_cursor), t_line, fill=TEXT_COLOR, font=font_code)
            y_cursor += 26

    img.save(out_png)

async def generate_audio(text, voice, out_mp3):
    try:
        communicate = edge_tts.Communicate(text, voice, rate="-4%")
        await asyncio.wait_for(communicate.save(out_mp3), timeout=15)
        print("Voice generated via Edge-TTS.", flush=True)
        return
    except Exception as e:
        print(f"Edge-TTS blocked/timed out ({e}), switching to gTTS fallback...", flush=True)

    tts = gTTS(text=text, lang="en", tld="co.in")
    tts.save(out_mp3)
    print("Voice generated via gTTS fallback.", flush=True)

async def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    build_dir = os.path.join(base_dir, "build")
    os.makedirs(build_dir, exist_ok=True)

    with open(os.path.join(base_dir, "episode_plan.json"), "r", encoding="utf-8") as f:
        plan = json.load(f)

    conn = setup_database()
    clips = []

    for scene in plan["scenes"]:
        sid = scene["id"]
        print(f"Building scene: {sid}...", flush=True)
        png_path = os.path.join(build_dir, f"{sid}.png")
        mp3_path = os.path.join(build_dir, f"{sid}.mp3")

        render_slide(scene, conn, png_path, plan["episode_number"], plan["topic"])
        await generate_audio(scene["narration"], plan["voice"], mp3_path)

        audio_clip = AudioFileClip(mp3_path)
        img_clip = ImageClip(png_path).set_duration(audio_clip.duration + 0.5).set_audio(audio_clip)
        clips.append(img_clip)

    print("Rendering final MP4...", flush=True)
    final_video = concatenate_videoclips(clips, method="compose")
    output_mp4 = os.path.join(build_dir, f"Episode_{plan['episode_number']}_Draft.mp4")
    final_video.write_videofile(
        output_mp4,
        fps=15,
        codec="libx264",
        audio_codec="aac",
        preset="ultrafast",
        threads=4
    )
    print(f"Video successfully generated at: {output_mp4}", flush=True)

if __name__ == "__main__":
    asyncio.run(main())
