import copy
import json
import os
import sys
import uuid
import pycapcut as cc
from pycapcut import trange, tim
from title_style import title_ranges
import captions as caption_fx
import layout
from narration import narration_clips, narration_cues, volume_pieces
from filename import output_name
from crop import segment_crop, source_dimensions
from inserts import area, inserts as plan_inserts, prepare as prepare_insert
from sfx import sound_effects
from sources import label_windows, locate, table_of
if sys.platform == "darwin":
    from capcut_mac import create_mac98_draft
with open(os.environ["SHORTS_PLAN"], encoding="utf-8") as plan_file:
    plan = json.load(plan_file)
SHORTS, SRC = plan["shorts"], os.environ["SHORTS_SOURCE"]

ROOT = os.path.abspath(os.environ["SHORTS_DRAFTS"])
os.makedirs(ROOT, exist_ok=True)
SOURCES = table_of(plan, os.path.abspath(SRC))
SOURCE_SIZES = {entry["path"]: source_dimensions(entry["path"]) for entry in SOURCES}
SPEED = float(os.environ.get("SHORTS_SPEED", "1.2"))
END_FADE = float(os.environ.get("SHORTS_END_FADE", "0.2"))
if SPEED <= 0:
    raise ValueError("SHORTS_SPEED must be positive")

folder = cc.DraftFolder(ROOT)
MIN_TEXT_US = 34_000  # about one frame at 30 fps


def color_ranges(script, length, ranges, base=None, hidden_from=None):
    """Colour character ranges of the text segment just added to ``script``.

    Characters from ``hidden_from`` on are made fully transparent (fill and
    outline), so a caption keeps its final layout while words are revealed."""
    material = script.materials.texts[-1]
    content = json.loads(material["content"])
    style0 = content["styles"][0]
    cuts = [p for a, b, _ in ranges for p in (a, b)] + ([hidden_from] if hidden_from else [])
    boundaries = sorted({0, length, *(p for p in cuts if 0 < p < length)})
    styles = []
    for start, end in zip(boundaries, boundaries[1:]):
        style = copy.deepcopy(style0)
        style["range"] = [start, end]
        color = next((c for a, b, c in ranges if start >= a and end <= b), base)
        if color is not None:
            style["fill"]["content"]["solid"]["color"] = list(color)
        if hidden_from is not None and start >= hidden_from:
            style["fill"]["alpha"] = 0.0
            style["fill"]["content"]["solid"]["alpha"] = 0.0
            for stroke in style.get("strokes", []):
                stroke["content"]["solid"]["alpha"] = 0.0
        styles.append(style)
    content["styles"] = styles
    material["content"] = json.dumps(content, ensure_ascii=False)


def caption_steps(s, index, oa, ob, to_out):
    """(revealed_chars, start_s, end_s) steps for one caption: one per revealed word when animated."""
    text = s["captions"][index][2]
    if not caption_fx.animated(s):
        return [(len(text), oa, ob)]
    spans = caption_fx.word_spans(text)
    starts = [max(oa, to_out(t, oa)) for t in caption_fx.word_times(s, index)]
    steps = []
    for k, start in enumerate(starts):
        end = starts[k + 1] if k + 1 < len(starts) else ob
        shown = spans[k][1]
        if steps and (start - steps[-1][1]) * 1_000_000 < MIN_TEXT_US:
            steps[-1] = (shown, steps[-1][1], end)   # too short to show: merge into previous step
        else:
            steps.append((shown, start, end))
    return steps

for s in SHORTS:
    clips = narration_clips(s, os.environ["SHORTS_WORK"])
    script = folder.create_draft(s["id"], 1080, 1920, fps=30, allow_replace=False)
    script.content["id"] = str(uuid.uuid4()).upper()
    meta_path = os.path.join(ROOT, s["id"], "draft_meta_info.json")
    with open(meta_path, encoding="utf-8") as meta_file:
        meta = json.load(meta_file)
    meta["draft_id"] = str(uuid.uuid4()).upper()
    with open(meta_path, "w", encoding="utf-8") as meta_file:
        json.dump(meta, meta_file, ensure_ascii=False, indent=2)
        meta_file.write("\n")
    script.add_track(cc.TrackType.video, "main")
    script.add_track(cc.TrackType.text, "title")
    script.add_track(cc.TrackType.text, "caption")
    script.add_track(cc.TrackType.text, "source")
    if layout.disclosure(s):
        script.add_track(cc.TrackType.text, "disclosure")
    if s.get("editorial_notes"):
        script.add_track(cc.TrackType.text, "editorial")
    if s.get("visual_labels"):
        script.add_track(cc.TrackType.text, "visual_labels")
    cues = narration_cues(s)
    if cues:
        script.add_track(cc.TrackType.text, "narration")
    overlays = plan_inserts(s, os.environ["SHORTS_WORK"], SPEED)
    if overlays:
        script.add_track(cc.TrackType.video, "inserts", relative_index=1)

    segs = s["segments"]
    offs, acc = [], 0.0
    if "intro" in clips:
        intro = cc.VideoMaterial(clips["intro"]["path"])
        script.add_segment(cc.VideoSegment(intro, trange(0, intro.duration)), "main")
        acc = intro.duration / 1_000_000
    base_start = acc
    for a, b, _ in segs:
        offs.append(acc)
        acc += round((b - a) * 1_000_000 / SPEED) / 1_000_000
    total = acc

    for i, ((a, b, cx), o) in enumerate(zip(segs, offs)):
        entry, local = locate(SOURCES, a)
        base = a - local  # start of this source on the internal timeline
        crop_width, crop_height, crop_top = segment_crop(s, i, SOURCE_SIZES[entry["path"]])
        x0 = max(0.0, min(1 - crop_width, cx - crop_width / 2))
        crop = cc.CropSettings(
            upper_left_x=x0, upper_left_y=crop_top,
            upper_right_x=x0 + crop_width, upper_right_y=crop_top,
            lower_left_x=x0, lower_left_y=crop_top + crop_height,
            lower_right_x=x0 + crop_width, lower_right_y=crop_top + crop_height,
        )
        pieces = volume_pieces(a, b, cues)
        seg_start_us = tim(f"{o}s")
        seg_end_us = seg_start_us + tim(f"{(b-a)/SPEED}s")
        for j, (pa, pb, volume) in enumerate(pieces):
            # A narration cue splits the segment so only its stretch is ducked.
            speed = SPEED
            if len(pieces) == 1:
                target = trange(seg_start_us, seg_end_us - seg_start_us)
                source = trange(tim(f"{local:.6f}s"), tim(f"{b-a:.6f}s"))
            else:
                # Exact target edges; CapCut derives the speed (SPEED within rounding).
                speed = None
                ta = seg_start_us + round((pa - a) * 1_000_000 / SPEED)
                tb = (seg_end_us if j == len(pieces) - 1
                      else seg_start_us + round((pb - a) * 1_000_000 / SPEED))
                target = trange(ta, tb - ta)
                source = trange(round((pa - base) * 1_000_000), round((tb - ta) * SPEED))
            mat = cc.VideoMaterial(entry["path"], crop_settings=crop)
            seg = cc.VideoSegment(mat, target, source_timerange=source, speed=speed,
                                  volume=volume * entry["volume"])
            seg.add_background_filling("blur", 0.75)
            if END_FADE and i == len(segs) - 1 and j == len(pieces) - 1:
                seg.add_fade(0, round(END_FADE * 1_000_000))
            script.add_segment(seg, "main")

    base_total = total
    if "outro" in clips:
        outro = cc.VideoMaterial(clips["outro"]["path"])
        script.add_segment(cc.VideoSegment(outro, trange(round(total * 1_000_000), outro.duration)), "main")
        total += outro.duration / 1_000_000
    def to_out(t, after=-1.0):
        # Same rule as build.py: repeated source ranges map in output order.
        for (a, b, _), o in zip(segs, offs):
            if a - 1e-6 <= t <= b + 1e-6 and o + (t - a) / SPEED >= after - 1e-6:
                return o + (t - a) / SPEED
        raise ValueError(t)

    title_px = layout.fit_size(s["title"], layout.TITLE_SIZE, layout.TITLE_MAX_WIDTH, 35)
    title = cc.TextSegment(
        s["title"], trange(tim(f"{base_start}s"), tim(f"{base_total-base_start}s")),
        style=cc.TextStyle(
            size=layout.capcut_size(layout.TITLE_CC, title_px, layout.TITLE_SIZE),
            bold=True, italic=True, color=(1, 1, 1), align=1,
            # pycapcut exports 0.02 + 0.05 * n; 3 gives CapCut's 0.17.
            line_spacing=round((layout.TITLE_CC["line_spacing"] - 0.02) / 0.05)),
        clip_settings=cc.ClipSettings(transform_y=layout.TITLE_CC["y"]),
        border=cc.TextBorder(color=(0, 0, 0), width=layout.TITLE_CC["border"]),
    )
    script.add_segment(title, "title")
    layout.capcut_font(script.materials.texts[-1], italic=True)
    color_ranges(script, len(s["title"]),
                 title_ranges(s))

    placed = []
    for k, item in enumerate(overlays, 1):
        oa = to_out(item["start"])
        ob = to_out(item["end"], oa)
        entry, _ = locate(SOURCES, segs[item["segment"]][0])
        w, h, _ = area(s, item["segment"], SOURCE_SIZES[entry["path"]])
        # Same file as in the MP4; the footage is centred in the draft, so is this.
        path = prepare_insert(item, (w, h), f"{os.environ['SHORTS_PNG']}/{s['id']}_insert{k}")
        start_us, end_us = round(oa * 1_000_000), round(ob * 1_000_000)
        script.add_segment(cc.VideoSegment(
            cc.VideoMaterial(path), trange(start_us, end_us - start_us),
            source_timerange=trange(0, end_us - start_us), volume=0.0), "inserts")
        placed.append((oa, ob, item["credit"]))
    windows = [(o, o + (b - a) / SPEED) for (a, b, _), o in zip(segs, offs)]
    windows[-1] = (windows[-1][0], base_total)
    for text, oa, ob in label_windows(s, SOURCES, windows, placed):
        start_us, end_us = round(oa * 1_000_000), round(ob * 1_000_000)
        script.add_segment(cc.TextSegment(
            text, trange(start_us, end_us - start_us),
            style=cc.TextStyle(size=layout.SOURCE_CC["size"], color=(1, 1, 1), align=1),
            clip_settings=cc.ClipSettings(transform_y=layout.SOURCE_CC["y"]),
            border=cc.TextBorder(color=(0, 0, 0), width=layout.SOURCE_CC["border"]),
        ), "source")
    if layout.disclosure(s):
        script.add_segment(cc.TextSegment(
            layout.disclosure(s), trange(tim(f"{base_start}s"), tim(f"{base_total-base_start}s")),
            style=cc.TextStyle(size=layout.DISCLOSURE_CC["size"], color=(1, 1, 1), align=0),
            clip_settings=cc.ClipSettings(
                transform_x=layout.disclosure_transform_x(layout.disclosure(s)),
                transform_y=layout.SOURCE_CC["y"]),
            border=cc.TextBorder(color=(0, 0, 0), width=layout.SOURCE_CC["border"]),
        ), "disclosure")

    cursor = -1.0
    for k, (a, b, t) in enumerate(s["captions"]):
        base, spans = (caption_fx.caption_colors(s, k) if caption_fx.styled(s)
                       else (None, []))
        cap_start = to_out(a, cursor)
        cap_end = to_out(b, cap_start)
        cursor = cap_end
        # Long lines shrink exactly as in the MP4 instead of wrapping in CapCut.
        cap_size = layout.capcut_size(
            layout.CAPTION_CC,
            layout.fit_size(t, layout.CAPTION_SIZE, layout.CAPTION_MAX_WIDTH),
            layout.CAPTION_SIZE)
        for shown, oa, ob in caption_steps(s, k, cap_start, cap_end, to_out):
            start_us, end_us = round(oa * 1_000_000), round(ob * 1_000_000)
            # Always the full caption text so CapCut keeps one fixed layout;
            # words not yet spoken are transparent.
            cap = cc.TextSegment(
                t, trange(start_us, end_us - start_us),
                style=cc.TextStyle(size=cap_size, bold=True, color=(1, 1, 1), align=1),
                clip_settings=cc.ClipSettings(transform_y=layout.CAPTION_CC["y"]),
                border=cc.TextBorder(color=(0, 0, 0), width=layout.CAPTION_CC["border"]),
            )
            if caption_fx.typewriter(s):
                # CapCut animates the reveal itself; we only set how long it takes.
                seconds = caption_fx.typewriter_seconds(s, k, cap_start, cap_end, to_out)
                cap.add_animation(cc.TextIntro.打字机, round(seconds * 1_000_000))
            script.add_segment(cap, "caption")
            layout.capcut_font(script.materials.texts[-1])
            if caption_fx.styled(s):
                color_ranges(script, len(t), spans, base,
                             hidden_from=shown if shown < len(t) else None)

    for cue in cues:
        # Select this text in CapCut and use text-to-speech to voice it.
        oa = to_out(cue["start"])
        ob = to_out(cue["end"], oa)
        start_us, end_us = round(oa * 1_000_000), round(ob * 1_000_000)
        script.add_segment(cc.TextSegment(
            cue["text"], trange(start_us, end_us - start_us),
            style=cc.TextStyle(size=layout.capcut_size(
                layout.NARRATION_CC,
                layout.fit_size(cue["text"], layout.NARRATION_SIZE, layout.CAPTION_MAX_WIDTH,
                                face=layout.narration_font),
                layout.NARRATION_SIZE), bold=True, color=(1, 1, 1), align=1),
            clip_settings=cc.ClipSettings(transform_y=layout.NARRATION_CC["y"]),
            shadow=cc.TextShadow(**layout.NARRATION_CC["shadow"]),
        ), "narration")  # no font set: CapCut's system gothic, as for the source label

    lanes = []  # an effect still ringing pushes the next one to another track
    for effect in sorted(sound_effects(s), key=lambda item: to_out(item["at"])):
        material = cc.AudioMaterial(effect["path"])
        start_us, skip_us = round(to_out(effect["at"]) * 1_000_000), round(effect["skip"] * 1_000_000)
        length_us = min(material.duration - skip_us, round(total * 1_000_000) - start_us)
        lane = next((k for k, end in enumerate(lanes) if end <= start_us), len(lanes))
        if lane == len(lanes):
            lanes.append(0)
            script.add_track(cc.TrackType.audio, f"sfx{lane + 1}", relative_index=lane)
        lanes[lane] = start_us + length_us
        script.add_segment(cc.AudioSegment(
            material, trange(start_us, length_us), source_timerange=trange(skip_us, length_us),
            volume=effect["volume"]), f"sfx{lane + 1}")

    for a, b, text in s.get("editorial_notes", []):
        start_us, end_us = round(to_out(a) * 1_000_000), round(to_out(b) * 1_000_000)
        note = cc.TextSegment(
            text, trange(start_us, end_us - start_us),
            style=cc.TextStyle(size=5.0, bold=True, color=(0.67, 0.94, 1.0), align=1),
            clip_settings=cc.ClipSettings(
                transform_y=0.64 if s.get("editorial_position") == "top" else -0.77),
            background=cc.TextBackground(color="#0D1E2D", alpha=0.96, round_radius=0.2),
            border=cc.TextBorder(color=(0, 0, 0), width=15.0),
        )
        script.add_segment(note, "editorial")

    for a, b, text, x, y in s.get("visual_labels", []):
        start_us, end_us = round(to_out(a) * 1_000_000), round(to_out(b) * 1_000_000)
        label = cc.TextSegment(
            text, trange(start_us, end_us - start_us),
            style=cc.TextStyle(size=6.0, bold=True, color=(0.67, 0.94, 1.0), align=1),
            clip_settings=cc.ClipSettings(transform_x=2*x-1, transform_y=1-2*y),
            border=cc.TextBorder(color=(0, 0, 0), width=20.0),
        )
        script.add_segment(label, "visual_labels")

    script.save()
    if sys.platform == "darwin":
        create_mac98_draft(
            os.path.join(ROOT, s["id"]),
            os.path.join(os.environ["SHORTS_OUTPUT"], f"{output_name(s)}.mp4"),
            s["id"],
            ROOT,
            upload_title=s.get("upload_title"),
        )
    print("saved", s["id"], f"{total:.1f}s")
