#!/usr/bin/env python3
"""Append the house end card to a finished short: a black card, a small "Follow" over the account handle (as in the Amazon Ergo edit).

  end_card.py <video.mp4> <@handle> <out.mp4> --style Styles/<id>/style-config.json

The style's intro_outro.end_card sets it: {"on": true, "seconds": 2.0, "follow_text": "Follow", "follow_font": "Menlo", "follow_color": "#D9A441",
"handle_font": "Georgia", "handle_size": 64, "handle_color": "#FFFFFF", "y_pct": 47}. The handle is per account, so the same render gets a
different card for each account (distribution calls this). The card is silent; the video's music already faded out.
"""
import argparse, json, subprocess, sys, tempfile
from pathlib import Path


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: raise RuntimeError(r.stderr[-800:])
    return r


def probe(p):
    j = json.loads(run(["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format", p]).stdout)
    v = next(s for s in j["streams"] if s["codec_type"] == "video"); a = next((s for s in j["streams"] if s["codec_type"] == "audio"), None)
    n, d = (v["r_frame_rate"].split("/") + ["1"])[:2]
    return {"w": int(v["width"]), "h": int(v["height"]), "fps": round(float(n) / float(d or 1)), "dur": float(j["format"]["duration"]),
            "sr": int(a["sample_rate"]) if a else 48000, "ch": int(a.get("channels", 2)) if a else 2}


def ass_color(h):
    h = h.lstrip("#"); return f"&H00{h[4:6]}{h[2:4]}{h[0:2]}".upper()


def append(video: str, handle: str, out: str, style: dict) -> None:
    ec = (style.get("intro_outro", {}) or {}).get("end_card") or {}
    secs = float(ec.get("seconds", 2.0)); info = probe(video); W, H, fps = info["w"], info["h"], info["fps"]
    k = W / 1080; y = int(H * float(ec.get("y_pct", 47)) / 100)
    handle = handle if handle.startswith("@") else "@" + handle
    ass = "\n".join([
        "[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "",
        "[V4+ Styles]",
        "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding",
        f"Style: F,{ec.get('follow_font', 'Menlo')},{int(30 * k)},{ass_color(ec.get('follow_color', '#D9A441'))},&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,1,0,1,0,0,5,0,0,0,1",
        f"Style: Hd,{ec.get('handle_font', 'Georgia')},{int(ec.get('handle_size', 64) * k)},{ass_color(ec.get('handle_color', '#FFFFFF'))},&H00FFFFFF,&H00404040,&H00000000,-1,0,0,0,100,100,0,0,1,{1.5 * k:.1f},0,5,0,0,0,1",
        "", "[Events]", "Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text",
        f"Dialogue: 0,0:00:00.00,0:00:{secs:05.2f},F,,0,0,0,,{{\\pos({W // 2},{y - int(46 * k)})\\fad(150,0)}}{ec.get('follow_text', 'Follow')}",
        f"Dialogue: 0,0:00:00.00,0:00:{secs:05.2f},Hd,,0,0,0,,{{\\pos({W // 2},{y + int(20 * k)})\\fad(150,0)}}{handle}", ""])
    with tempfile.TemporaryDirectory() as td:
        td = Path(td); (td / "e.ass").write_text(ass)
        card = td / "card.mp4"
        run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"color=c=black:s={W}x{H}:r={fps}:d={secs}",
             "-f", "lavfi", "-i", f"anullsrc=r={info['sr']}:cl={'stereo' if info['ch'] == 2 else 'mono'}",
             "-vf", f"ass={td / 'e.ass'},format=yuv420p", "-t", str(secs), "-c:v", "libx264", "-crf", "18", "-r", str(fps),
             "-c:a", "aac", "-b:a", "192k", "-ar", str(info["sr"]), str(card)])
        # re-encode the join: stream-copy joins of separately encoded H.264 can stutter on some players
        run(["ffmpeg", "-y", "-v", "error", "-i", video, "-i", str(card), "-filter_complex",
             f"[0:v]setsar=1,fps={fps},format=yuv420p[v0];[1:v]setsar=1,fps={fps},format=yuv420p[v1];"
             f"[0:a]aformat=sample_rates={info['sr']}:channel_layouts=stereo[a0];[1:a]aformat=sample_rates={info['sr']}:channel_layouts=stereo[a1];"
             "[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]", "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "17", "-preset", "medium",
             "-maxrate", "16M", "-bufsize", "32M", "-r", str(fps), "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out])
    got = probe(out)["dur"]
    if abs(got - (info["dur"] + secs)) > 0.3: raise RuntimeError(f"end card join is {got:.2f}s, expected {info['dur'] + secs:.2f}s")


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("video"); ap.add_argument("handle"); ap.add_argument("out"); ap.add_argument("--style", required=True)
    a = ap.parse_args()
    style = json.load(open(a.style))
    if not ((style.get("intro_outro", {}) or {}).get("end_card") or {}).get("on"): sys.exit("this style has no end card (intro_outro.end_card.on)")
    append(a.video, a.handle, a.out, style); print(a.out)


if __name__ == "__main__":
    main()
