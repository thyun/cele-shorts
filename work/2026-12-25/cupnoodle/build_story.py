"""음성을 문장별로 자르고 장면을 만든 뒤 story.json 두 개(음성 시안, 자막만)를 쓴다."""
import json, shutil, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
TEMPO = 1.12
CUTS = [0, 3.0, 8.5, 12.75, 17.4, 20.8, 25.85, 29.85, 32.16]  # voice_draft.mp3.words.json의 문장 사이
draft = HERE.parent / "cupnoodle-voice"; draft.mkdir(exist_ok=True)
item = next(x for x in json.loads((HERE.parent / "concepts/concepts.json").read_text())if x["id"] == "1_cupnoodle")
seconds = []
for i, (a, b) in enumerate(zip(CUTS, CUTS[1:])):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(HERE / "voice_draft.mp3"), "-af",
                    f"atrim={a}:{b},asetpts=PTS-STARTPTS,atempo={TEMPO}" + (",apad=pad_dur=1.1" if i == 7 else ""), "-ar", "48000", str(draft / f"{i}.wav")], check=True)
    seconds.append(round(float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(draft / f"{i}.wav")])) + .08, 3))
subprocess.run([sys.executable, str(HERE / "make_scenes.py"), *map(str, seconds)], check=True)
for voice, folder in ((True, draft), (False, HERE)):
    beats = []
    for i, text in enumerate(item["script"]):
        if voice:
            shutil.copy(HERE / f"{i}.mp4", folder / f"{i}.mp4")
        beats.append({"text": text, "media": f"{i}.mp4", "credit": "닛신식품 공식 연대기 / 그림 직접 제작", "rights": "직접 그린 도형",
                      **({"audio": f"{i}.wav"} if voice else {"seconds": seconds[i]})})
    plan = {"id": "s1_cupnoodle", "voice": voice, "title": item["title"], "title_highlights": item["title_highlights"], "facts": item["facts"], "beats": beats}
    if voice:
        plan["note"] = "ElevenLabs 무료 음성(Suhee). 시안 확인용이며 업로드 금지"
    (folder / "story.json").write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n")
print(seconds, sum(seconds))
