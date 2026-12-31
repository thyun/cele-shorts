"""Pre-upload checks and the log of what was uploaded. Never uploads by itself.

python shorts/publish.py check output/DATE/JOB/publish.json
python shorts/publish.py record output/DATE/JOB/publish.json --video-id ID
"""
import argparse
import json
import re
import subprocess
from datetime import datetime, timedelta
from pathlib import Path

from filename import safe_title

ROOT = Path(__file__).resolve().parent.parent
LOG = ROOT / "references" / "publish-log.json"
CHANNEL = "UCA-pu2gKCfA5551Y7zWk0Kg"  # Celeb Dj
DAILY_LIMIT = 2
MAX_BYTES = 9_500_000  # the browser upload tool takes 10 MB at most
AFFILIATE = "수수료를 받을 수 있습니다"


def load_log(path=None):
    path = path or LOG
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else []


def problems(meta, log, now):
    found = []
    if meta.get("channel_id") != CHANNEL:
        found.append("channel_id가 Celeb Dj 채널이 아닙니다")
    if meta.get("format") not in {"celebrity", "story"}:
        found.append("format은 celebrity 또는 story여야 합니다")
    if not 0 < len(meta.get("title") or "") <= 100 or "\n" in meta["title"]:
        found.append("title은 한 줄 1~100자여야 합니다")
    if not meta.get("description"):
        found.append("description이 필요합니다")
    if meta.get("affiliate") not in (True, False):
        found.append("affiliate를 true 또는 false로 정해야 합니다")
    elif meta["affiliate"] and AFFILIATE not in (meta.get("description") or ""):
        found.append("제휴 고지 문구가 설명에 없습니다")
    if meta.get("ai_disclosure") not in (True, False) or not meta.get("ai_disclosure_reason"):
        found.append("ai_disclosure와 판단 이유가 필요합니다")
    sources = meta.get("sources") or []
    if not sources or not all(s.get("url") and s.get("rights") for s in sources):
        found.append("sources마다 url과 rights가 필요합니다")
    if not meta.get("experiment"):
        found.append("experiment(시험하는 가설)가 필요합니다")
    try:
        when = datetime.fromisoformat(meta["publish_at"])
        if when.tzinfo is None:
            found.append("publish_at에 시간대가 필요합니다")
        else:
            if when < now + timedelta(minutes=30):
                found.append("publish_at은 30분 이상 뒤여야 합니다")
            same_day = [x for x in log if datetime.fromisoformat(x["publish_at"]).date() == when.date()]
            if len(same_day) >= DAILY_LIMIT:
                found.append(f"그날 예약이 이미 {DAILY_LIMIT}편입니다")
    except (KeyError, TypeError, ValueError):
        found.append("publish_at은 ISO 8601 시각이어야 합니다")
    if any(x["file"] == meta.get("file") or x["title"] == meta.get("title") for x in log):
        found.append("이미 올린 파일이거나 같은 제목입니다")
    return found


def probe(path):
    data = json.loads(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height:format=duration",
         "-of", "json", str(path)], text=True))
    video = next((s for s in data["streams"] if s["codec_type"] == "video"), {})
    return {"size": (video.get("width"), video.get("height")), "seconds": float(data["format"]["duration"]),
            "audio": any(s["codec_type"] == "audio" for s in data["streams"])}


def upload_copy(video, seconds, title):
    """Write upload/{title}.mp4 beside the video: even loudness, and under the browser upload limit."""
    copy = video.parent / "upload" / f"{safe_title(title) or video.stem}.mp4"
    copy.parent.mkdir(exist_ok=True)
    rate = int(MAX_BYTES * 0.93 * 8 / seconds) - 160_000
    picture = (["-c:v", "copy"] if video.stat().st_size <= MAX_BYTES * 0.97 else
               ["-c:v", "libx264", "-preset", "medium", "-b:v", str(rate), "-maxrate", str(rate),
                "-bufsize", str(rate * 2)])
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(video), *picture,
                    "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "aac", "-b:a", "160k",
                    "-movflags", "+faststart", str(copy)], check=True)
    if copy.stat().st_size > MAX_BYTES:
        raise ValueError("업로드용 파일을 제한 크기 아래로 줄이지 못했습니다")
    return copy


def main():
    parser = argparse.ArgumentParser(description="업로드 전 점검과 업로드 기록")
    parser.add_argument("action", choices=["check", "record"])
    parser.add_argument("meta", type=Path)
    parser.add_argument("--video-id")
    args = parser.parse_args()
    meta = json.loads(args.meta.read_text(encoding="utf-8"))
    log, now = load_log(), datetime.now().astimezone()
    found = problems(meta, log, now)
    if args.action == "record":
        if not re.fullmatch(r"[A-Za-z0-9_-]{11}", args.video_id or ""):
            parser.error("--video-id에 YouTube 영상 ID가 필요합니다")
        if any(x["video_id"] == args.video_id for x in log):
            parser.error("이미 기록한 영상입니다")
        log.append({"video_id": args.video_id, "recorded_at": now.isoformat(timespec="seconds"), "results": {},
                    **{k: meta[k] for k in ("title", "file", "format", "experiment", "publish_at", "ai_disclosure")}})
        LOG.write_text(json.dumps(log, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"기록: https://www.youtube.com/shorts/{args.video_id}")
        return
    video = ROOT / (meta.get("file") or "")
    if not video.is_file():
        found.append("file이 없습니다(프로젝트 기준 상대 경로)")
    else:
        info = probe(video)
        if info["size"] != (1080, 1920):
            found.append("1080x1920 영상이 아닙니다")
        if not info["audio"]:
            found.append("소리가 없습니다")
        if not 8 <= info["seconds"] <= 60:
            found.append("길이는 8~60초여야 합니다")
    if found:
        raise SystemExit("업로드 중지:\n- " + "\n- ".join(found))
    print(f"통과. 업로드 파일: {upload_copy(video, info['seconds'], meta['title'])}")


if __name__ == "__main__":
    main()
