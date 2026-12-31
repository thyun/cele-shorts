"""Render a narrated, content-style short from story.json.

python shorts/story.py --date YYYY-MM-DD --job NAME
Reads work/DATE/JOB/story.json, writes output/DATE/JOB/{upload_title}.mp4 and
.srt (the ID when story.json has no "upload_title").
Each beat has its own narration file, so its length sets the picture's length.
With "voice": false the beats carry "seconds" instead of "audio" and the sound
is silent, ready for a voice to be added in CapCut.
"""
import argparse
import json
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw

import layout
from cli import valid_date, valid_job
from filename import check_upload_title, output_name
from title_style import title_parts

ROOT = Path(__file__).resolve().parent.parent
W, H, FPS = layout.W, layout.H, 30
MEDIA_Y, MEDIA_H = 640, 1000
IMAGES = {".jpg", ".jpeg", ".png", ".webp"}
GAP = 0.08  # breath after each narration line
MAX_SECONDS = 60


def duration(path):
    return float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=nw=1:nk=1", str(path)], text=True))


def inside(work, name):
    path = (work / name).resolve()
    if not path.is_relative_to(work.resolve()) or not path.is_file():
        raise ValueError(f"작업 폴더 안에 파일이 없습니다: {name}")
    return path


def beat_length(story, beat, work):
    if story.get("voice", True):
        return duration(work / beat["audio"]) + GAP
    return float(beat["seconds"])


def validate(story, work):
    valid_job(story["id"])
    check_upload_title(story)
    story.setdefault("source", "자료")
    story.setdefault("highlight_color", [0.88, 0.22, 0.12])  # readable on the light card
    title_parts(story)
    if len(story.get("beats", [])) < 3:
        raise ValueError("beats는 3개 이상이어야 합니다")
    if not story.get("facts"):
        raise ValueError("facts에 확인한 사실과 출처가 필요합니다")
    for fact in story["facts"]:
        if not all(fact.get(k) for k in ("claim", "url", "checked_on")):
            raise ValueError("facts 항목마다 claim, url, checked_on이 필요합니다")
    for i, beat in enumerate(story["beats"], 1):
        voice = story.get("voice", True)
        for key in ("text", "media", "credit", "rights") + (("audio",) if voice else ()):
            if not isinstance(beat.get(key), str) or not beat[key].strip():
                raise ValueError(f"beat {i}: {key}가 필요합니다")
        if voice:
            inside(work, beat["audio"])
        elif not isinstance(beat.get("seconds"), (int, float)) or not 0.5 <= beat["seconds"] <= 15:
            raise ValueError(f"beat {i}: 음성이 없으면 seconds(0.5~15)가 필요합니다")
        media = inside(work, beat["media"])
        needed = beat_length(story, beat, work)
        if media.suffix.lower() not in IMAGES and duration(media) - beat.get("start", 0) < needed:
            raise ValueError(f"beat {i}: 영상이 내레이션({needed:.1f}초)보다 짧습니다")


def wrap(draw, text, face, width):
    lines, line = [], ""
    for word in text.split():
        trial = f"{line} {word}".strip()
        if line and draw.textlength(trial, font=face) > width:
            lines.append(line)
            line = word
        else:
            line = trial
    return lines + [line]


def card(story, beat, path):
    """Title, spoken line and credit on a card with a hole for the footage."""
    image = Image.new("RGBA", (W, H), (250, 248, 243, 255))
    image.paste((0, 0, 0, 0), (0, MEDIA_Y, W, MEDIA_Y + MEDIA_H))
    draw = ImageDraw.Draw(image)
    lines = title_parts(story)
    size = 92
    while max(draw.textlength(t, font=layout.font(size)) for t, _ in lines) > W - 100:
        size -= 2
    face = layout.font(size)
    for row, (line, spans) in enumerate(lines):
        for i, letter in enumerate(line):
            color = next((c for a, b, c in spans if a <= i < b), None)
            fill = tuple(round(v * 255) for v in color) + (255,) if color else (25, 25, 28, 255)
            draw.text((50 + draw.textlength(line[:i], font=face), 215 + row * 118), letter,
                      font=face, anchor="lm", fill=fill)
    face = layout.ui_font(54)
    spoken = wrap(draw, beat["text"], face, W - 100)
    if len(spoken) > 2:
        raise ValueError(f"자막이 두 줄을 넘습니다: {beat['text']}")
    for row, line in enumerate(spoken):
        draw.text((50, 480 + row * 72), line, font=face, anchor="lm", fill=(45, 45, 50, 255))
    draw.text((50, MEDIA_Y + MEDIA_H + 45), f"자료: {beat['credit']}", font=layout.ui_font(34),
              anchor="lm", fill=(120, 118, 112, 255))
    image.save(path)


def stamp(seconds):
    ms = round(seconds * 1000)
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


def render(story, work, out):
    validate(story, work)
    voice = story.get("voice", True)
    lengths = [beat_length(story, b, work) for b in story["beats"]]
    # Whole frames keep picture and voice from drifting apart over many beats.
    lengths = [round(n * FPS) / FPS for n in lengths]
    if sum(lengths) > MAX_SECONDS:
        raise ValueError(f"전체 길이가 {MAX_SECONDS}초를 넘습니다")
    out.mkdir(parents=True, exist_ok=False)
    cards = work / "cards"
    cards.mkdir(exist_ok=True)
    inputs, filters, srt, clock = [], [], [], 0.0
    for i, (beat, n) in enumerate(zip(story["beats"], lengths)):
        card(story, beat, cards / f"{i}.png")
        media = inside(work, beat["media"])
        if media.suffix.lower() in IMAGES:
            inputs += ["-loop", "1", "-framerate", str(FPS), "-t", f"{n:.4f}", "-i", str(media)]
        else:
            inputs += ["-ss", str(beat.get("start", 0)), "-t", f"{n:.4f}", "-i", str(media)]
        inputs += ["-i", str(cards / f"{i}.png")]
        inputs += (["-i", str(inside(work, beat["audio"]))] if voice else
                   ["-f", "lavfi", "-t", f"{n:.4f}", "-i", "anullsrc=r=48000:cl=stereo"])
        v, c, a = i * 3, i * 3 + 1, i * 3 + 2
        filters.append(
            f"[{v}:v]setpts=PTS-STARTPTS,fps={FPS},scale={W}:{MEDIA_H}:force_original_aspect_ratio=increase,"
            f"crop={W}:{MEDIA_H},setsar=1,pad={W}:{H}:0:{MEDIA_Y},tpad=stop_mode=clone:stop_duration=1[m{i}];"
            f"[m{i}][{c}:v]overlay=0:0,trim=duration={n:.4f},setpts=PTS-STARTPTS,format=yuv420p[v{i}];"
            f"[{a}:a]aresample=48000,aformat=channel_layouts=stereo,apad,atrim=duration={n:.4f},"
            f"asetpts=PTS-STARTPTS[a{i}]")
        srt.append(f"{i + 1}\n{stamp(clock)} --> {stamp(clock + n - GAP)}\n{beat['text']}\n")
        clock += n
    count = len(lengths)
    filters.append("".join(f"[v{i}][a{i}]" for i in range(count)) + f"concat=n={count}:v=1:a=1[v][ca];"
                   + ("[ca]loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]" if voice else "[ca]anull[a]"))
    target = out / f"{output_name(story)}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-n", *inputs, "-filter_complex", ";".join(filters),
                    "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
                    "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(target)], check=True)
    (out / f"{output_name(story)}.srt").write_text("\n".join(srt), encoding="utf-8")
    (out / "story.json").write_text(json.dumps(story, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return target


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="정보형 내레이션 쇼츠 렌더링")
    parser.add_argument("--date", type=valid_date, required=True)
    parser.add_argument("--job", type=valid_job, required=True)
    args = parser.parse_args()
    folder = ROOT / "work" / args.date / args.job
    print(render(json.loads((folder / "story.json").read_text(encoding="utf-8")), folder,
                 ROOT / "output" / args.date / args.job))
