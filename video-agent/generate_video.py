import json
import os
import subprocess
import sys
from playwright.sync_api import sync_playwright
from moviepy.editor import AudioFileClip

VOICE_NAME = "en_US-lessac-medium"

def ensure_piper_voice(build_dir):
    subprocess.run(
        [sys.executable, "-m", "piper.download_voices", "--data-dir", build_dir, VOICE_NAME],
        check=True,
    )
    return build_dir

def generate_neural_audio(voice_dir, text, out_wav):
    subprocess.run(
        [
            "piper",
            "--model", VOICE_NAME,
            "--data-dir", voice_dir,
            "--output_file", out_wav,
        ],
        input=text.encode("utf-8"),
        check=True,
    )

def build_scene_html(scene, ep_num, topic, width, height, duration_sec=6.0):
    is_short = height > width
    vtype = scene["visual_type"]
    kicker = scene.get("kicker", "")
    headline = scene.get("headline", "")
    words = scene["narration"].split()
    captions_json = json.dumps(words)
    total_ms = int(duration_sec * 1000)

    if vtype == "hook":
        stage_html = (
            '<div class="card fail-card pop-in">'
            '<div class="code-line">SELECT salary FROM employees ORDER BY salary DESC LIMIT 1 OFFSET 1;</div>'
            '<div class="stamp red-stamp">REJECTED ON TIES</div>'
            '</div>'
        )
    elif vtype == "metaphor":
        stage_html = (
            '<div class="podium-wrap">'
            '<div class="podium p1 pop-in"><span>1st Place (Tie)</span><strong>A: 100</strong></div>'
            '<div class="podium p1 pop-in" style="animation-delay:0.4s"><span>1st Place (Tie)</span><strong>B: 100</strong></div>'
            '<div class="podium p2 glow-gold" style="animation-delay:0.9s"><span>2nd Place = ?</span><strong>C: 90</strong></div>'
            '</div>'
        )
    elif vtype == "row_trace":
        stage_html = (
            '<div class="compare-grid">'
            '<div class="algo-box fail-border">'
            '<div class="algo-title">ROW_NUMBER()</div>'
            '<div class="row-item">A: 100 -&gt; <b>1</b></div>'
            '<div class="row-item highlight-red">B: 100 -&gt; <b>2 (WRONG!)</b></div>'
            '<div class="row-item">C: 90 -&gt; <b>3</b></div>'
            '<div class="badge-fail">FAIL</div>'
            '</div>'
            '<div class="algo-box fail-border">'
            '<div class="algo-title">RANK()</div>'
            '<div class="row-item">A: 100 -&gt; <b>1</b></div>'
            '<div class="row-item">B: 100 -&gt; <b>1</b></div>'
            '<div class="row-item highlight-red">C: 90 -&gt; <b>3 (SKIPPED 2!)</b></div>'
            '<div class="badge-fail">0 ROWS</div>'
            '</div>'
            '<div class="algo-box win-border">'
            '<div class="algo-title">DENSE_RANK()</div>'
            '<div class="row-item">A: 100 -&gt; <b>1</b></div>'
            '<div class="row-item">B: 100 -&gt; <b>1</b></div>'
            '<div class="row-item highlight-green">C: 90 -&gt; <b>2 (EXACT!)</b></div>'
            '<div class="badge-win">WINNER</div>'
            '</div>'
            '</div>'
        )
    elif vtype == "ai_audit":
        stage_html = (
            '<div class="era-grid">'
            '<div class="era-card"><h3>THEN (14 Yrs)</h3><p>Manual SQL &amp; Deep Logic</p></div>'
            '<div class="era-card accent-card"><h3>NOW (AI Audit)</h3><p>Catch AI Tie &amp; Partition Bugs</p></div>'
            '<div class="era-card"><h3>FUTURE (Agents)</h3><p>Govern Automated Pipelines</p></div>'
            '</div>'
        )
    elif vtype == "terminal":
        code_escaped = scene.get("code", "").replace("<", "&lt;").replace(">", "&gt;")
        stage_html = (
            '<div class="terminal-window">'
            '<div class="term-bar"><span class="dot r"></span><span class="dot y"></span><span class="dot g"></span>'
            '<span class="term-title">winning_query.sql</span></div>'
            f'<pre id="code-target" class="term-code">{code_escaped}</pre>'
            '<div class="badge-win">OUTPUT: 90 (ZERO GAPS)</div>'
            '</div>'
        )
    else:
        stage_html = (
            '<div class="cheat-box">'
            '<div class="cheat-row fail-border"><span>ROW_NUMBER</span><span>1, 2, 3, 4</span><span>Ignores Ties</span></div>'
            '<div class="cheat-row fail-border"><span>RANK</span><span>1, 1, 3, 4</span><span>Skips Ranks</span></div>'
            '<div class="cheat-row win-border"><span>DENSE_RANK</span><span>1, 1, 2, 3</span><span>Ties + Zero Gaps</span></div>'
            '</div>'
        )

    pad = "44px 34px" if is_short else "44px 72px"
    pill_sz = "22px" if is_short else "20px"
    head_sz = "48px" if is_short else "48px"
    code_sz = "26px" if is_short else "30px"
    grid_dir = "column" if is_short else "row"
    term_sz = "19px" if is_short else "25px"
    term_pad = "20px" if is_short else "32px"
    cheat_sz = "23px" if is_short else "28px"
    cap_sz = "28px" if is_short else "28px"

    html_lines = [
        "<!DOCTYPE html>",
        "<html><head><meta charset='utf-8'><style>",
        "* { box-sizing: border-box; margin: 0; padding: 0; font-family: 'Segoe UI', system-ui, sans-serif; }",
        f"body {{ width: {width}px; height: {height}px; background: radial-gradient(circle at top, #0f172a, #020617); color: #f8fafc; display: flex; flex-direction: column; justify-content: space-between; padding: {pad}; overflow: hidden; }}",
        ".top-bar { display: flex; justify-content: space-between; align-items: center; }",
        f".pill {{ background: rgba(56,189,248,0.15); border: 1px solid #38bdf8; color: #38bdf8; padding: 8px 18px; border-radius: 999px; font-weight: 800; font-size: {pill_sz}; letter-spacing: 1px; }}",
        ".brand { color: #94a3b8; font-weight: 700; font-size: 20px; }",
        f".headline {{ font-size: {head_sz}; font-weight: 900; margin-top: 12px; background: linear-gradient(90deg, #ffffff, #38bdf8); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }}",
        ".stage { flex: 1; display: flex; align-items: center; justify-content: center; width: 100%; }",
        f".card, .terminal-window, .cheat-box {{ background: #1e293b; border: 2px solid #334155; border-radius: 20px; padding: {term_pad}; width: 100%; box-shadow: 0 25px 50px rgba(0,0,0,0.6); position: relative; }}",
        f".code-line {{ font-family: monospace; font-size: {code_sz}; color: #fca5a5; }}",
        ".stamp { display: inline-block; margin-top: 24px; padding: 10px 24px; font-weight: 900; font-size: 28px; border-radius: 10px; transform: rotate(-3deg); }",
        ".red-stamp { border: 4px solid #ef4444; color: #ef4444; background: rgba(239,68,68,0.15); }",
        ".podium-wrap { display: flex; gap: 24px; align-items: flex-end; justify-content: center; width: 100%; }",
        ".podium { background: #1e293b; border: 2px solid #38bdf8; border-radius: 18px; padding: 28px; text-align: center; flex: 1; }",
        ".p1 { height: 260px; } .p2 { height: 210px; border-color: #facc15; }",
        ".podium span { display: block; font-size: 22px; color: #94a3b8; margin-bottom: 12px; }",
        ".podium strong { font-size: 38px; color: #fff; }",
        ".glow-gold { box-shadow: 0 0 35px rgba(250,204,21,0.45); }",
        f".compare-grid, .era-grid {{ display: flex; flex-direction: {grid_dir}; gap: 18px; width: 100%; }}",
        ".algo-box, .era-card { flex: 1; background: #1e293b; border-radius: 18px; padding: 20px; border: 2px solid #334155; }",
        ".fail-border { border-color: #ef4444; } .win-border { border-color: #22c55e; box-shadow: 0 0 30px rgba(34,197,94,0.25); }",
        ".accent-card { border-color: #38bdf8; background: #0f2942; }",
        ".algo-title { font-weight: 900; font-size: 24px; color: #38bdf8; margin-bottom: 10px; }",
        ".row-item { font-family: monospace; font-size: 21px; padding: 7px 12px; margin: 5px 0; background: #0f172a; border-radius: 8px; }",
        ".highlight-red { background: rgba(239,68,68,0.25); color: #fca5a5; }",
        ".highlight-green { background: rgba(34,197,94,0.25); color: #86efac; }",
        ".badge-fail { margin-top: 10px; color: #ef4444; font-weight: 900; font-size: 21px; }",
        ".badge-win { margin-top: 10px; color: #22c55e; font-weight: 900; font-size: 22px; }",
        ".term-bar { display: flex; align-items: center; gap: 10px; margin-bottom: 14px; }",
        ".dot { width: 14px; height: 14px; border-radius: 50%; display: inline-block; }",
        ".r { background: #ef4444; } .y { background: #facc15; } .g { background: #22c55e; }",
        ".term-title { color: #94a3b8; font-family: monospace; font-size: 18px; margin-left: 8px; }",
        f".term-code {{ font-family: monospace; font-size: {term_sz}; color: #a7f3d0; line-height: 1.4; }}",
        ".cheat-box { display: flex; flex-direction: column; gap: 18px; }",
        f".cheat-row {{ display: flex; justify-content: space-between; align-items: center; padding: 20px 26px; border-radius: 14px; background: #0f172a; border: 2px solid #334155; font-size: {cheat_sz}; font-weight: 800; }}",
        f".caption-bar {{ background: rgba(15,23,42,0.92); border: 1px solid #334155; border-radius: 16px; padding: 16px 26px; text-align: center; font-size: {cap_sz}; font-weight: 800; color: #facc15; min-height: 82px; display: flex; align-items: center; justify-content: center; }}",
        "@keyframes popIn { 0% { transform: scale(0.85); opacity: 0; } 100% { transform: scale(1); opacity: 1; } }",
        ".pop-in { animation: popIn 0.5s ease-out forwards; }",
        "</style></head><body>",
        f"<div><div class='top-bar'><span class='pill'>{kicker}</span><span class='brand'>@Querylore2615 - EP #{ep_num}</span></div><div class='headline'>{headline}</div></div>",
        f"<div class='stage'>{stage_html}</div>",
        "<div class='caption-bar' id='caption'></div>",
        "<script>",
        f"const TOTAL_MS = {total_ms};",
        f"const words = {captions_json};",
        "const capEl = document.getElementById('caption');",
        "const chunks = []; for (let i = 0; i < words.length; i += 7) chunks.push(words.slice(i, i + 7).join(' '));",
        "let idx = 0; capEl.textContent = chunks[0] || '';",
        "const stepMs = Math.max(1500, Math.floor((TOTAL_MS - 400) / Math.max(1, chunks.length)));",
        "setInterval(() => { if (idx + 1 < chunks.length) { idx++; capEl.textContent = chunks[idx]; } }, stepMs);",
        "<" + "/script></body></html>",
    ]
    return "\n".join(html_lines)

def render_format(plan, pipeline, build_dir, width, height, suffix, filter_short=False):
    scene_mp4s = []
    scenes = [s for s in plan["scenes"] if not filter_short or s.get("short_include", True)]

    with sync_playwright() as p:
        browser = p.chromium.launch()
        context = browser.new_context(
            viewport={"width": width, "height": height},
            record_video_dir=build_dir,
            record_video_size={"width": width, "height": height},
        )

        for scene in scenes:
            sid = f"{scene['id']}_{suffix}"
            wav_path = os.path.join(build_dir, f"{sid}.wav")
            padded_wav = os.path.join(build_dir, f"{sid}_pad.wav")
            html_path = os.path.join(build_dir, f"{sid}.html")
            scene_mp4 = os.path.join(build_dir, f"{sid}_final.mp4")

            generate_neural_audio(pipeline, scene["narration"], wav_path)
            subprocess.run(
                ["ffmpeg", "-y", "-i", wav_path, "-af", "apad=pad_dur=0.45", padded_wav],
                check=True,
            )

            audio_clip = AudioFileClip(padded_wav)
            duration = audio_clip.duration
            audio_clip.close()

            html_content = build_scene_html(scene, plan["episode_number"], plan["topic"], width, height, duration)
            with open(html_path, "w", encoding="utf-8") as f:
                f.write(html_content)

            page = context.new_page()
            page.goto(f"file://{html_path}")
            page.wait_for_timeout(int((duration + 0.3) * 1000))
            raw_vid_path = page.video.path()
            page.close()

            subprocess.run(
                [
                    "ffmpeg", "-y",
                    "-i", raw_vid_path,
                    "-i", padded_wav,
                    "-t", f"{duration:.3f}",
                    "-c:v", "libx264", "-r", "24", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-ar", "24000", "-ac", "1",
                    "-shortest", scene_mp4,
                ],
                check=True,
            )
            scene_mp4s.append(scene_mp4)

        context.close()
        browser.close()

    list_txt = os.path.join(build_dir, f"concat_{suffix}.txt")
    with open(list_txt, "w", encoding="utf-8") as f:
        for mp4 in scene_mp4s:
            f.write(f"file '{mp4}'\n")

    out_mp4 = os.path.join(build_dir, f"Episode_{plan['episode_number']}_{suffix}.mp4")
    subprocess.run(
        ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", list_txt, "-c", "copy", out_mp4],
        check=True,
    )
    print(f"Rendered clean non-overlapping video: {out_mp4}", flush=True)

def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    build_dir = os.path.join(base_dir, "build")
    os.makedirs(build_dir, exist_ok=True)

    with open(os.path.join(base_dir, "episode_plan.json"), "r", encoding="utf-8") as f:
        plan = json.load(f)

    print("Loading Piper Neural English Voice...", flush=True)
    pipeline = ensure_piper_voice(build_dir)

    render_format(plan, pipeline, build_dir, 1280, 720, "Full_16x9", filter_short=False)
    render_format(plan, pipeline, build_dir, 720, 1280, "Short_9x16", filter_short=True)

if __name__ == "__main__":
    main()

