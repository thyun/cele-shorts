import json, math, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter
import layout
from layout import W, H, font, CAPTION_SIZE, CAPTION_STROKE, CAPTION_Y
import captions as caption_fx
from title_style import title_parts
from narration import narration_clips, narration_cues
from filename import output_name
from crop import frame_height, segment_crop, source_dimensions
from inserts import area, inserts as plan_inserts, prepare as prepare_insert
from sfx import check_effects, sound_effects
from sources import label_windows, locate, table_of
with open(os.environ["SHORTS_PLAN"], encoding="utf-8") as plan_file:
    plan = json.load(plan_file)
SHORTS, SRC = plan["shorts"], os.environ["SHORTS_SOURCE"]
SOURCES, SOURCE_SIZES = table_of(plan, SRC), {}

OUT = os.environ["SHORTS_OUTPUT"]
SPEED = float(os.environ.get("SHORTS_SPEED", "1.2"))
END_FADE = float(os.environ.get("SHORTS_END_FADE", "0.2"))
PNG_DIR = os.environ["SHORTS_PNG"]
if SPEED <= 0:
    raise ValueError("SHORTS_SPEED must be positive")
os.makedirs(OUT, exist_ok=True)
os.makedirs(PNG_DIR, exist_ok=True)
FPS = 30
# Styled captions are rendered as a transparent frame sequence for this band only.
CAPTION_BAND_HEIGHT = 420
CAPTION_BAND_TOP = round(CAPTION_Y - CAPTION_BAND_HEIGHT / 2)


def text_png(path, text, size, y, fill, stroke, box=None, max_width=None, center=False,
             face=font):
    """Centred text; ``y`` is the top, or the anchor="mm" centre when ``center``."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f = face(size)
    if max_width:
        while size > 20 and d.textlength(text, font=f) > max_width:
            size -= 2
            f = face(size)
    bb = d.textbbox((0, 0), text, font=f, stroke_width=stroke)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    x = (W - tw) // 2 - bb[0]
    if center:
        mid = d.textbbox((0, 0), text, font=f, stroke_width=stroke, anchor="mm")
        y = round(y + mid[1] - bb[1])
    if box:
        d.rounded_rectangle((x + bb[0] - 40, y + bb[1] - 24, x + bb[0] + tw + 40, y + bb[1] + th + 24), 28, fill=box)
    d.text((x, y), text, font=f, fill=fill, stroke_width=stroke, stroke_fill=stroke and (0, 0, 0, 255))
    im.save(path)


def narration_png(path, text):
    """Narration line: white bold gothic over a soft shadow, on the caption row."""
    size = layout.fit_size(text, layout.NARRATION_SIZE, layout.CAPTION_MAX_WIDTH,
                           face=layout.narration_font)
    f, at = layout.narration_font(size), (W / 2, CAPTION_Y + layout.UI_INK_OFFSET)
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).text((at[0], at[1] + 3), text, font=f, anchor="mm", fill=(0, 0, 0, 255),
                                stroke_width=3, stroke_fill=(0, 0, 0, 255))
    shadow = shadow.filter(ImageFilter.GaussianBlur(layout.NARRATION_BLUR))
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for _ in range(2):  # one pass is too faint on bright footage
        im.alpha_composite(shadow)
    ImageDraw.Draw(im).text(at, text, font=f, anchor="mm", fill="white",
                            stroke_width=1, stroke_fill=(0, 0, 0, 150))
    im.save(path)


def left_text_png(path, text, size, left, y, stroke):
    """White left-aligned text; ``left`` is the ink's left edge, ``y`` the "lm" centre."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.text((left + stroke, y), text, font=layout.ui_font(size), fill=(255, 255, 255, 255),
           stroke_width=stroke, stroke_fill=(0, 0, 0, 255), anchor="lm")
    im.save(path)


def title_png(path, short):
    lines = title_parts(short)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    size = title_size(short)
    f = font(size)
    pitch = layout.TITLE_LINE_PITCH * size / layout.TITLE_SIZE
    stroke = max(1, round(layout.TITLE_STROKE * size / layout.TITLE_SIZE))
    band = round(size * 3)
    for row, (line, spans) in enumerate(lines):
        strip = Image.new("RGBA", (W, band), (0, 0, 0, 0))
        sd = ImageDraw.Draw(strip)
        x = (W - sd.textlength(line, font=f)) / 2
        sd.text((x, band / 2), line, font=f, fill="white", stroke_width=stroke,
                stroke_fill="black", anchor="lm")
        for start, end, color in spans:
            pos = x + sd.textlength(line[:start], font=f)
            sd.text((pos, band / 2), line[start:end], font=f,
                    fill=tuple(round(c * 255) for c in color),
                    stroke_width=stroke, stroke_fill="black", anchor="lm")
        # CapCut's italic: lean right about the line's centre.
        t = layout.TITLE_ITALIC
        strip = strip.transform(strip.size, Image.AFFINE, (1, t, -t * band / 2, 0, 1, 0),
                                resample=Image.BICUBIC)
        # Lines are stacked around the CapCut title centre.
        y = layout.TITLE_Y + (row - (len(lines) - 1) / 2) * pitch
        im.alpha_composite(strip, (0, round(y - band / 2)))
    im.save(path)


def rgba(color):
    return tuple(round(c * 255) for c in color) + (255,)


def title_size(short):
    return layout.fit_size(short["title"], layout.TITLE_SIZE, layout.TITLE_MAX_WIDTH, 35)


def caption_font(text):
    return layout.fit_size(text, CAPTION_SIZE, layout.CAPTION_MAX_WIDTH)


def draw_word(draw, xy, text, start, end, f, base, spans):
    """Draw text[start:end] at xy: black outline first, then colour runs."""
    word = text[start:end]
    draw.text(xy, word, font=f, fill=(0, 0, 0, 255), anchor="lm",
              stroke_width=CAPTION_STROKE, stroke_fill=(0, 0, 0, 255))
    cuts = sorted({start, end, *(p for s, e, _ in spans for p in (s, e) if start < p < end)})
    for a, b in zip(cuts, cuts[1:]):
        color = next((c for s, e, c in spans if s <= a and b <= e), base)
        x = xy[0] + draw.textlength(text[start:a], font=f)
        draw.text((x, xy[1]), text[a:b], font=f, fill=rgba(color), anchor="lm")


def caption_band(short, index, visible, scale):
    """Caption band image showing the first ``visible`` words, the last one at ``scale``."""
    text = short["captions"][index][2]
    base, spans = caption_fx.caption_colors(short, index)
    size = caption_font(text)
    f = font(size)
    band = Image.new("RGBA", (W, CAPTION_BAND_HEIGHT), (0, 0, 0, 0))
    d = ImageDraw.Draw(band)
    spans_shown = caption_fx.word_spans(text)[:visible]
    # Lay out the whole caption centred first; words then fill in from the left
    # at their final positions, so the line never shifts while it is revealed.
    x0 = (W - d.textlength(text, font=f)) / 2
    y = CAPTION_Y - CAPTION_BAND_TOP
    for k, (start, end) in enumerate(spans_shown):
        x = x0 + d.textlength(text[:start], font=f)
        if k < visible - 1 or abs(scale - 1) < 1e-3:
            draw_word(d, (x, y), text, start, end, f, base, spans)
            continue
        box = d.textbbox((x, y), text[start:end], font=f, stroke_width=CAPTION_STROKE, anchor="lm")
        big = font(round(size * scale))
        word = Image.new("RGBA", (W, CAPTION_BAND_HEIGHT), (0, 0, 0, 0))
        draw_word(ImageDraw.Draw(word), (CAPTION_STROKE, CAPTION_BAND_HEIGHT / 2),
                  text, start, end, big, base, spans)
        word = word.crop(word.getbbox())
        cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
        band.alpha_composite(word, (round(cx - word.width / 2), round(cy - word.height / 2)))
    return band


def caption_windows(short, to_out):
    """Output (start, end) of each caption, mapped in order so repeated source ranges resolve."""
    windows, cursor = [], -1.0
    for a, b, _ in short["captions"]:
        oa = to_out(a, cursor)
        ob = to_out(b, oa)
        windows.append((oa, ob))
        cursor = ob
    return windows


def caption_frames(short, to_out, total, folder):
    """Write one PNG per output frame for the styled caption band; return the input pattern."""
    os.makedirs(folder, exist_ok=False)
    timeline = []
    animated = caption_fx.animated(short)
    for k, (oa, ob) in enumerate(caption_windows(short, to_out)):
        times = [to_out(t, oa) for t in caption_fx.word_times(short, k)]
        if not animated:
            times = [oa] * len(times)
        timeline.append((oa, ob, times))
    cache = {}
    for frame in range(math.ceil(total * FPS - 1e-6)):
        t = frame / FPS
        key = None
        for k, (oa, ob, times) in enumerate(timeline):
            if oa <= t < ob:
                visible = max(1, sum(1 for wt in times if wt <= t + 1e-6))
                age = t - max(oa, times[visible - 1])
                # Only "pop" enlarges new words; "none" and "typewriter" stay static in the MP4.
                scale = round(caption_fx.pop_scale(age), 3) if animated else 1.0
                key = (k, visible, scale)
                break
        if key not in cache:
            path = os.path.join(folder, f"cache_{len(cache):04d}.png")
            if key is None:
                Image.new("RGBA", (W, CAPTION_BAND_HEIGHT), (0, 0, 0, 0)).save(path)
            else:
                caption_band(short, *key).save(path)
            cache[key] = path
        os.link(cache[key], os.path.join(folder, f"{frame:05d}.png"))
    return os.path.join(folder, "%05d.png")


def srt_time(t):
    ms = int(round(t * 1000))
    return f"{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}"


def source_size(path):
    if path not in SOURCE_SIZES:
        SOURCE_SIZES[path] = source_dimensions(path)
    return SOURCE_SIZES[path]


def build(s):
    clips = narration_clips(s, os.environ["SHORTS_WORK"])
    segs = s["segments"]
    offs, acc = [], 0.0
    for a, b, _ in segs:
        offs.append(acc)
        acc += (b - a) / SPEED
    total = acc

    def to_out(t, after=-1.0):
        # Source ranges may repeat (e.g. a hook line reused at the end): take the
        # first segment containing t whose output time is not before ``after``.
        for (a, b, _), o in zip(segs, offs):
            if a - 1e-6 <= t <= b + 1e-6 and o + (t - a) / SPEED >= after - 1e-6:
                return o + (t - a) / SPEED
        raise ValueError(t)

    inputs, fc = [], []
    fill = frame_height(s)
    # layout "center": width-fitted footage 40px above centre. "full": frame_height tall, centred.
    fg_scale = "1080:-2" if fill is None else f"1080:{fill}"
    fg_y = "(H-h)/2-40" if fill is None else "(H-h)/2"
    # A cue that names its volume (0 for a hand-over between sources) is lowered here too, so
    # the preview has room for the voice; other cues keep the original sound in the MP4.
    quiet = [cue for cue, written in zip(narration_cues(s), s.get("narration_cues", [])) if "volume" in written]
    for i, (a, b, cx) in enumerate(segs):
        entry, local = locate(SOURCES, a)
        crop_width, crop_height, crop_top = segment_crop(s, i, source_size(entry["path"]))
        inputs += ["-ss", f"{local:.6f}", "-t", f"{b-a:.6f}", "-i", entry["path"]]
        # Sources can differ in sample rate and channels; concat needs one format.
        level = "" if len(SOURCES) == 1 else f"aresample=48000,aformat=channel_layouts=stereo,volume={entry['volume']},"
        level += "".join(
            f"volume={cue['volume']}:enable='between(t,{cue['start'] - a:.3f},{cue['end'] - a:.3f})',"
            for cue in quiet if a <= cue["start"] and cue["end"] <= b)
        x = max(0.0, min(1 - crop_width, cx - crop_width / 2))
        # The fps filter can add a frame per segment; exact counts keep captions in step.
        frames = round((offs[i] + (b - a) / SPEED) * FPS) - round(offs[i] * FPS)
        fc.append(
            f"[{i}:v]trim=duration={b-a:.6f},split[bg{i}][fg{i}];"
            f"[bg{i}]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,gblur=sigma=40,eq=brightness=-0.15[b{i}];"
            f"[fg{i}]crop=iw*{crop_width}:ih*{crop_height}:iw*{x:.6f}:ih*{crop_top},scale={fg_scale}[f{i}];"
            f"[b{i}][f{i}]overlay=0:{fg_y},setsar=1,setpts=(PTS-STARTPTS)/{SPEED},fps={FPS},tpad=stop_mode=clone:stop_duration=0.2,trim=end_frame={frames},setpts=PTS-STARTPTS,format=yuv420p[v{i}];"
            f"[{i}:a]atrim=duration={b-a:.6f},asetpts=PTS-STARTPTS,{level}afade=t=in:d=0.04,afade=t=out:st={b-a-0.04:.3f}:d=0.04,atempo={SPEED},apad,atrim=duration={frames / FPS:.6f}[a{i}]"
        )
    n = len(segs)
    fc.append("".join(f"[v{i}][a{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=1[cv][ca]")
    if END_FADE:
        fc.append(f"[ca]afade=t=out:st={max(0, total-END_FADE):.6f}:d={END_FADE}[audio]")

    # 오버레이 PNG: 상단 후킹 문구 + 하단 자막
    pngs, clips_over = [], []
    placed = []
    for k, item in enumerate(plan_inserts(s, os.environ["SHORTS_WORK"], SPEED), 1):
        oa = to_out(item["start"])
        ob = to_out(item["end"], oa)
        entry, _ = locate(SOURCES, segs[item["segment"]][0])
        w, h, dy = area(s, item["segment"], source_size(entry["path"]))
        path = prepare_insert(item, (w, h), f"{PNG_DIR}/{s['id']}_insert{k}")
        clips_over.append((path, oa, ob, (H - h) // 2 + dy, item["video"]))
        placed.append((oa, ob, item["credit"]))
    tp = f"{PNG_DIR}/{s['id']}_title.png"
    title_png(tp, s)
    pngs.append((tp, 0.0, total))
    windows = [(o, o + (b - a) / SPEED) for (a, b, _), o in zip(segs, offs)]
    for k, (text, oa, ob) in enumerate(label_windows(s, SOURCES, windows, placed), 1):
        source_png = f"{PNG_DIR}/{s['id']}_source{k}.png"
        text_png(source_png, text, layout.SOURCE_SIZE, layout.SOURCE_Y, (255, 255, 255, 255),
                 layout.SOURCE_STROKE, max_width=layout.CAPTION_MAX_WIDTH, center=True, face=layout.ui_font)
        # "between" includes both ends: stop just short so two labels never share a frame.
        pngs.append((source_png, oa, ob if ob >= total - 1e-6 else ob - 0.005))
    if layout.disclosure(s):
        disclosure_png = f"{PNG_DIR}/{s['id']}_disclosure.png"
        left_text_png(disclosure_png, layout.disclosure(s), layout.DISCLOSURE_SIZE,
                      layout.DISCLOSURE_LEFT, layout.SOURCE_Y, layout.SOURCE_STROKE)
        pngs.append((disclosure_png, 0.0, total))
    srt = []
    intro_duration = clips.get("intro", {}).get("duration", 0)
    if "intro" in clips:
        srt.append((0, intro_duration, clips["intro"]["text"]))
    for k, (oa, ob) in enumerate(caption_windows(s, to_out), 1):
        t = s["captions"][k - 1][2]
        if not caption_fx.styled(s):
            p = f"{PNG_DIR}/{s['id']}_c{k}.png"
            text_png(p, t, caption_font(t), CAPTION_Y, (255, 255, 255, 255), CAPTION_STROKE,
                     center=True)
            pngs.append((p, oa, ob))
        srt.append((oa + intro_duration, ob + intro_duration, t))

    # Mid-video narration: a line on the caption row; the voice itself is
    # added in CapCut (text-to-speech), so the MP4 keeps the original audio.
    for k, cue in enumerate(narration_cues(s), 1):
        oa = to_out(cue["start"])
        ob = to_out(cue["end"], oa)
        p = f"{PNG_DIR}/{s['id']}_narration{k}.png"
        narration_png(p, cue["text"])
        pngs.append((p, oa, ob))
        srt.append((oa + intro_duration, ob + intro_duration, cue["text"]))
    srt.sort(key=lambda item: item[0])

    for k, (a, b, text) in enumerate(s.get("editorial_notes", []), 1):
        p = f"{PNG_DIR}/{s['id']}_note{k}.png"
        note_y = 320 if s.get("editorial_position") == "top" else 1680
        text_png(p, text, 44, note_y, (170, 239, 255, 255),
                 2, box=(13, 30, 45, 245), max_width=930)
        pngs.append((p, to_out(a), to_out(b)))

    for k, (a, b, text, x, y) in enumerate(s.get("visual_labels", []), 1):
        p = f"{PNG_DIR}/{s['id']}_label{k}.png"
        image = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        draw = ImageDraw.Draw(image)
        draw.text((W * x, H * y), text, font=font(48), anchor="mm",
                  fill=(170, 239, 255, 255), stroke_width=4, stroke_fill="black")
        image.save(p)
        pngs.append((p, to_out(a), to_out(b)))

    last = "cv"
    for j, (p, oa, ob, y, moving) in enumerate(clips_over):
        inputs += ["-i", p]
        shift = f"[{n}:v]setpts=PTS-STARTPTS+{oa:.6f}/TB[m{j}];" if moving else ""
        picture = f"[m{j}]" if moving else f"[{n}:v]"
        fc.append(f"{shift}[{last}]{picture}overlay=0:{y}:enable='between(t,{oa:.3f},{ob - 0.005:.3f})'[p{j}]")
        last, n = f"p{j}", n + 1
    for j, (p, oa, ob) in enumerate(pngs):
        inputs += ["-i", p]
        idx = n + j
        fc.append(f"[{last}][{idx}:v]overlay=0:0:enable='between(t,{oa:.3f},{ob:.3f})'[o{j}]")
        last = f"o{j}"
    if caption_fx.styled(s):
        pattern = caption_frames(s, to_out, total, os.path.join(PNG_DIR, f"{s['id']}_captions"))
        inputs += ["-framerate", str(FPS), "-i", pattern]
        fc.append(f"[{last}][{n + len(pngs)}:v]overlay=0:{CAPTION_BAND_TOP}:eof_action=pass[cap]")
        last = "cap"
    sound = "audio" if END_FADE else "ca"
    effects = sound_effects(s)
    check_effects(s, to_out)
    first = inputs.count("-i")
    for k, effect in enumerate(effects):
        inputs += ["-i", effect["path"]]
        fc.append(f"[{first + k}:a]atrim=start={effect['skip']},asetpts=PTS-STARTPTS,aresample=48000,"
                  f"aformat=channel_layouts=stereo,volume={effect['volume']},"
                  f"adelay={round(to_out(effect['at']) * 1000)}:all=1[x{k}]")
    if effects:
        fc.append(f"[{sound}]aresample=48000,aformat=channel_layouts=stereo[dry]")
        fc.append("[dry]" + "".join(f"[x{k}]" for k in range(len(effects)))
                  + f"amix=inputs={len(effects) + 1}:duration=first:normalize=0,alimiter=limit=0.97:level=0[mix]")
        sound = "mix"
    out = f"{OUT}/{output_name(s)}.mp4"
    base = os.path.join(PNG_DIR, f"{s['id']}_base.mp4") if clips else out
    cmd = ["ffmpeg", "-v", "error", "-n"] + inputs + [
        "-filter_complex", ";".join(fc), "-map", f"[{last}]", "-map", f"[{sound}]",
        "-t", f"{total:.6f}",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", base,
    ]
    subprocess.run(cmd, check=True)
    if clips:
        base_duration = float(subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "default=nw=1:nk=1", base], text=True))
        paths = ([clips["intro"]["path"]] if "intro" in clips else []) + [base] + ([clips["outro"]["path"]] if "outro" in clips else [])
        inputs = [arg for path in paths for arg in ("-i", path)]
        filters = []
        for i in range(len(paths)):
            filters.append(f"[{i}:v]setpts=PTS-STARTPTS,fps=30,setsar=1,format=yuv420p[v{i}]")
            filters.append(f"[{i}:a]asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo[a{i}]")
        filters.append("".join(f"[v{i}][a{i}]" for i in range(len(paths))) + f"concat=n={len(paths)}:v=1:a=1[v][a]")
        subprocess.run([
            "ffmpeg", "-v", "error", "-n", *inputs,
            "-filter_complex", ";".join(filters),
            "-map", "[v]", "-map", "[a]", "-c:v", "libx264",
            "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out,
        ], check=True)
        if "outro" in clips:
            start = intro_duration + base_duration
            srt.append((start, start + clips["outro"]["duration"], clips["outro"]["text"]))
    with open(f"{OUT}/{output_name(s)}.srt", "x", encoding="utf8") as subtitle:
        subtitle.write("\n\n".join(
            f"{i}\n{srt_time(a)} --> {srt_time(b)}\n{text}"
            for i, (a, b, text) in enumerate(srt, 1)
        ) + "\n")
    print(out, f"{total + sum(clip['duration'] for clip in clips.values()):.1f}s")


if __name__ == "__main__":
    ids = sys.argv[1:]
    for s in SHORTS:
        if not ids or s["id"] in ids:
            build(s)
