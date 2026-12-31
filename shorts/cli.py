import argparse
import json
import os
import re
import subprocess
import sys
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

from title_style import highlight_color, title_parts
from narration import check_cue_lengths, narration_clips, narration_cues
from history import connect, import_json, lookup, record_generation, record_uses, video_id
from crop import source_dimensions, uneven_segments, validate_crops
from filename import check_upload_title, output_name
from silence import snap_plan
from inserts import LONG, credits, inserts
from sfx import sound_effects
from sources import KEY, locate, resolve, restore, volume_gaps, written
import captions as caption_fx
import layout

ROOT = Path(__file__).resolve().parent.parent


def valid_date(value):
    try:
        if date.fromisoformat(value).isoformat() != value:
            raise ValueError()
    except ValueError as exc:
        raise argparse.ArgumentTypeError("날짜는 YYYY-MM-DD 형식이어야 합니다") from exc
    return value


def valid_job(value):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}", value):
        raise argparse.ArgumentTypeError("작업명에는 영문, 숫자, 밑줄, 하이픈만 사용할 수 있습니다")
    return value


def youtube_url(value):
    parsed = urlparse(value)
    if parsed.scheme != "https" or parsed.hostname not in {
        "youtube.com", "www.youtube.com", "m.youtube.com", "youtu.be"
    } or parsed.username or parsed.password:
        raise argparse.ArgumentTypeError("https YouTube URL을 입력하세요")
    return value


def validate_visual_options(short):
    if short.get("editorial_position", "bottom") not in {"top", "bottom"}:
        raise ValueError(f"{short['id']}: editorial_position은 top 또는 bottom이어야 합니다")
    validate_crops(short)
    caption_fx.validate(short)
    layout.disclosure(short)
    for start, end, text in short.get("editorial_notes", []):
        if not isinstance(text, str) or not text.strip() or "\n" in text:
            raise ValueError(f"{short['id']}: 추가 화면 문구는 비어 있지 않은 한 줄이어야 합니다")
        if not any(a <= start < end <= b for a, b, _ in short["segments"]):
            raise ValueError(f"{short['id']}: 추가 화면 문구가 한 영상 구간에 속해야 합니다")
    for start, end, text, x, y in short.get("visual_labels", []):
        if (not isinstance(text, str) or not text.strip() or "\n" in text
                or not all(isinstance(v, (int, float)) and 0 <= v <= 1 for v in (x, y))
                or not any(a <= start < end <= b for a, b, _ in short["segments"])):
            raise ValueError(f"{short['id']}: 잘못된 화면 부위 라벨")


def main():
    parser = argparse.ArgumentParser(description="날짜별 쇼츠 작업 준비 및 편집안 렌더링")
    sub = parser.add_subparsers(dest="command", required=True)
    prepare = sub.add_parser("prepare", help="롱폼 및 제공되는 한국어 자막 다운로드")
    prepare.add_argument("url", type=youtube_url)
    history = sub.add_parser("history", help="영상 ID 기준 참고·제작 이력 조회")
    history.add_argument("--url", type=youtube_url)
    history.add_argument("--import-json", type=Path, help="기존 history.json을 DB로 가져오기")
    for cmd in (prepare, sub.add_parser("render", help="검토된 plan.json으로 MP4, SRT 및 캡컷 초안 생성")):
        cmd.add_argument("--date", type=valid_date, default=date.today().isoformat())
        cmd.add_argument("--job", type=valid_job, required=True)
    prepare.add_argument("--source", metavar="키",
                         help="이미 준비한 작업 폴더에 추가 원본으로 내려받기(예: b → b.mp4)")
    sub.choices["render"].add_argument("--no-capcut", action="store_true",
                                       help="캡컷 초안 없이 MP4와 SRT만 생성(캡컷이 열려 있어도 됨)")
    args = parser.parse_args()
    if args.command == "history":
        conn = connect(ROOT)
        if args.import_json:
            import_json(conn, args.import_json)
        print(json.dumps(lookup(conn, video_id(args.url) if args.url else None), ensure_ascii=False, indent=2))
        return
    work = ROOT / "work" / args.date / args.job
    output = ROOT / "output" / args.date / args.job
    if args.command == "prepare":
        name = args.source or "long"
        if args.source:
            if not re.fullmatch(KEY, args.source) or args.source == "long":
                raise ValueError("--source는 long이 아닌 영문 소문자 이름이어야 합니다")
            if not (work / "long.mp4").is_file():
                raise FileNotFoundError("먼저 --source 없이 기본 원본을 준비하세요")
            if (work / f"{name}.mp4").exists():
                raise FileExistsError(work / f"{name}.mp4")
        else:
            work.mkdir(parents=True, exist_ok=False)
        print(f"작업 폴더: {work}", flush=True)
        conn = connect(ROOT)
        known = lookup(conn, video_id(args.url))
        if known["uses"] or known["generations"]:
            print(f"기존 이력: 참고 {len(known['uses'])}건, 제작 {len(known['generations'])}건", flush=True)
        subprocess.run([
            "yt-dlp", "--no-playlist", "--no-overwrites",
            "-f", "bv*[height<=1080][ext=mp4]+ba[ext=m4a]/b[height<=1080]",
            "--merge-output-format", "mp4", "--write-info-json", "--write-subs", "--write-auto-subs",
            "--sub-langs", "ko-orig,ko", "--convert-subs", "srt",
            "-o", str(work / f"{name}.%(ext)s"), "--", args.url,
        ], check=True)
        if not (work / f"{name}.mp4").is_file():
            raise FileNotFoundError(f"다운로드된 MP4가 없습니다: {work / f'{name}.mp4'}")
        if not list(work.glob(f"{name}.*.srt")):
            print("한국어 자막이 없습니다. 전사 또는 수동 대본이 필요합니다.", file=sys.stderr)
        metadata = json.loads((work / f"{name}.info.json").read_text(encoding="utf-8"))
        record_uses(conn, [{
            "url": args.url, "title": metadata["title"], "channel": metadata.get("uploader"),
            "role": "prepared", "date": args.date, "job": args.job,
        }])
        print("소재 검토 후 plan.json을 작성하고 render 명령을 실행하세요.")
        return

    plan_path = work / "plan.json"
    source = work / "long.mp4"
    with plan_path.open(encoding="utf-8") as file:
        plan = json.load(file)
    if not source.is_file():
        raise FileNotFoundError(f"롱폼 영상이 없습니다: {source}")
    if not isinstance(plan.get("shorts"), list) or not plan["shorts"]:
        raise ValueError("plan.json에는 비어 있지 않은 shorts 목록이 필요합니다")
    for item in plan.get("sources", {}).values() if isinstance(plan.get("sources", {}), dict) else ():
        if isinstance(item, dict):
            video_id(item.get("source_url") or "")
    speed = float(os.environ.get("SHORTS_SPEED", "1.2"))
    plan = resolve(plan, work)
    table = plan["_sources"]
    sizes = {entry["path"]: source_dimensions(entry["path"]) for entry in table}
    show = lambda t: written(table, t) if t >= 100_000 else f"{t:.2f}"
    seen, files = set(), set()
    for short in plan["shorts"]:
        name = valid_job(short["id"])
        if name in seen:
            raise ValueError(f"중복 쇼츠 ID: {name}")
        seen.add(name)
        title_parts(short)
        check_upload_title(short)
        if not short.get("upload_title"):
            print(f"{name}: upload_title이 없어 파일명에 쇼츠 ID를 씁니다", file=sys.stderr)
        file_name = output_name(short).casefold()
        if file_name in files:
            raise ValueError(f"{name}: 다른 쇼츠와 파일명(업로드 제목)이 같습니다")
        files.add(file_name)
        highlight_color(short)
        if not short["segments"]:
            raise ValueError(f"{name}: 영상 구간이 없습니다")
        for start, end, center in short["segments"]:
            if not (0 <= start < end and 0 <= center <= 1):
                raise ValueError(f"{name}: 잘못된 영상 구간")
        for start, end, text in short["captions"]:
            if not text or not any(a <= start < end <= b for a, b, _ in short["segments"]):
                raise ValueError(f"{name}: 자막이 한 구간에 속해야 합니다")
        validate_visual_options(short)
        reason = short.get("mixed_crop")
        if reason is not None and (not isinstance(reason, str) or not reason.strip()):
            raise ValueError(f"{name}: mixed_crop에는 1:1을 벗어나는 이유를 적습니다")
        uneven = uneven_segments(short, [sizes[locate(table, a)[0]["path"]] for a, _, _ in short["segments"]])
        if uneven and not reason:
            listed = ", ".join(f"{index}번 {pixels}px" for index, pixels in uneven)
            raise ValueError(f"{name}: 중앙 영상이 1:1(1080px)이 아닌 구간이 있습니다: {listed}. "
                             "segment_crops에 height만 적으면 1:1로 잘립니다. 꼭 필요하면 mixed_crop에 이유를 적으세요")
        narration_clips(short, work)
        narration_cues(short)
        check_cue_lengths(short, speed)
        sound_effects(short)
        for k, item in enumerate(inserts(short, work, speed), 1):
            if item["seconds"] > LONG:
                print(f"{name}: 삽입 자료 {k}가 {item['seconds']:.1f}초입니다. 2초 안팎을 권합니다", file=sys.stderr)
        if len(table) > 1:
            for key, volume in volume_gaps(short, table):
                print(f"{name}: 원본 {key}의 소리 크기가 많이 다릅니다. "
                      f"sources.{key}.volume을 {volume}쯤으로 맞춰 보세요", file=sys.stderr)
        if short.get("boundary_snap", True) not in (True, False):
            raise ValueError(f"{name}: boundary_snap은 true 또는 false여야 합니다")

    # Cut edges come from auto-caption times; move them onto the real pauses.
    plan, snap_reports = snap_plan(plan, source)
    for name, report in snap_reports.items():
        for item in report:
            edge = "시작" if item["edge"] == "start" else "끝"
            if item["status"] == "moved":
                print(f"[무음 보정] {name} 구간 {item['segment']} {edge}: {show(item['from'])} → {show(item['to'])}")
            else:
                print(f"[무음 경고] {name} 구간 {item['segment']} {edge} {show(item['from'])}: {item['reason']}",
                      file=sys.stderr)

    output.mkdir(parents=True, exist_ok=False)
    png = work / "renders" / args.job
    png.mkdir(parents=True, exist_ok=False)
    snapped_plan = png / "plan.snapped.json"
    snapped_plan.write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for item in (item for report in snap_reports.values() for item in report):
        item["from"], item["to"] = written(table, item["from"]), written(table, item["to"])
    (output / "boundary_snap.json").write_text(
        json.dumps(snap_reports, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    env = os.environ | {
        "SHORTS_PLAN": str(snapped_plan), "SHORTS_SOURCE": str(source),
        "SHORTS_WORK": str(work), "SHORTS_OUTPUT": str(output),
        "SHORTS_PNG": str(png), "SHORTS_DRAFTS": str(output / "capcut_drafts"),
    }
    for script in ("build.py",) if args.no_capcut else ("build.py", "capcut.py"):
        subprocess.run([sys.executable, str(ROOT / "shorts" / script)], env=env, check=True)
    lines = {line: None for short in plan["shorts"] for line in credits(inserts(short, work, speed))}
    if lines:
        (output / "credits.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
        print(f"업로드 설명에 넣을 자료 표기: {output / 'credits.txt'}")
    plan = restore(plan)
    (output / "plan.json").write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if plan.get("source_url"):
        record_generation(ROOT, plan, output, drafts=not args.no_capcut)
    else:
        print("source_url이 없어 중앙 제작 이력을 기록하지 못했습니다.", file=sys.stderr)
    print(f"결과: {output}")


if __name__ == "__main__":
    main()
