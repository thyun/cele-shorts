"""Word-level times for a voiceover or video, with whisperX.

~/.venvs/whisperx/bin/python shorts/transcribe.py AUDIO_OR_VIDEO [--script TEXT_OR_FILE] [--language ko]

Writes FILE.words.json beside the input and prints it as a table. With --script the
given words are timed as written, so names are not misheard. whisperX has its own
environment because its packages are large; nothing here is imported by the renderer.
"""
import argparse
import json
import logging
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")
import whisperx  # noqa: E402

logging.disable(logging.INFO)
MODEL = "large-v3-turbo"


def transcribe(path, language="ko", script=None, model=MODEL):
    audio = whisperx.load_audio(str(path))
    if script:
        segments = [{"start": 0.0, "end": len(audio) / 16000, "text": " ".join(script.split())}]
    else:
        recognizer = whisperx.load_model(model, "cpu", compute_type="int8", language=language)
        segments = recognizer.transcribe(audio, batch_size=8)["segments"]
    aligner, metadata = whisperx.load_align_model(language_code=language, device="cpu")
    words = whisperx.align(segments, aligner, metadata, audio, "cpu")["word_segments"]
    # Characters the aligner does not know (digits, Latin letters) come back without times.
    return [{"word": w["word"], "start": round(w["start"], 3) if "start" in w else None,
             "end": round(w["end"], 3) if "end" in w else None,
             "score": round(float(w["score"]), 3) if "score" in w else None} for w in words]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="음성의 단어별 시각을 구합니다")
    parser.add_argument("media", type=Path)
    parser.add_argument("--script", help="실제 대본(문장 또는 텍스트 파일 경로)")
    parser.add_argument("--language", default="ko")
    parser.add_argument("--model", default=MODEL)
    args = parser.parse_args()
    script = args.script
    if script and len(script) < 255 and Path(script).is_file():
        script = Path(script).read_text(encoding="utf-8")
    words = transcribe(args.media, args.language, script, args.model)
    out = args.media.with_name(args.media.name + ".words.json")
    out.write_text(json.dumps(words, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for w in words:
        times = f"{w['start']:8.3f} {w['end']:8.3f}" if w["start"] is not None else "   시각 없음     "
        print(times, w["word"])
    print(out)
