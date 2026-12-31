"""Sound effects placed by name in the MP4 and the CapCut draft (2026-12-31 request).

    "sound_effects": [{"at": 5.2, "name": "띠딩2"}, {"at": "b:22.5", "name": "뾰로롱", "volume": 0.8}]

``at`` is the source time at which the effect should be HEARD: silence at the head of a
file is skipped. When to use which effect is described in docs/sound-effects.md.
"""
import sys
import unicodedata

from capcut_mac import _sfx_files, sfx_dir

# name: (file name, seconds of silence at the head, default volume, may be used without being asked)
CATALOG = {
    "띠링": ("015_띠링.mp3", 0.03, 1.0, True),
    "띠딩2": ("026_띠딩2.mp3", 0.0, 1.0, True),
    "와우": ("033_와우.wav", 0.02, 1.0, True),
    "뾰로롱": ("036_뾰로롱.mp3", 0.0, 1.0, True),
    "뜨헉": ("055_뜨헉.mp3", 0.03, 1.0, True),
    "물음표": ("056_띠동띠동(물음표).mp3", 1.10, 1.0, True),
    "하프": ("061_뾰로로롱 (하프).mp3", 0.08, 1.0, True),
    "휘익": ("070_휘익.mp3", 0.20, 0.45, True),
    "쉭": ("071_쉭.mp3", 0.20, 1.0, True),
    "헉": ("094_헉.wav", 0.14, 0.6, True),
    "허얽": ("100_허얽!.mp3", 0.16, 0.45, True),
    "삐": ("065_삐처리할때 (욕가리는).mp3", 0.0, 0.35, False),
    "슬픈음악": ("068_슬픈음악배경.mp3", 0.4, 0.8, False),
    "슬픈음악2": ("069_슬픈음악배경2.mp3", 0.5, 0.3, False),
    "축복": ("119_축복 배경음.mp3", 0.0, 0.3, False),
}
MANY = 4         # the user's own edits hold one to four effects
MIN_GAP = 1.0    # output seconds between two effects


def sound_effects(short):
    """Validated effects with file ``path``, ``skip`` (head silence) and ``volume``, by time."""
    sid, items = short["id"], short.get("sound_effects", [])
    if not isinstance(items, list):
        raise ValueError(f"{sid}: sound_effects는 목록이어야 합니다")
    if not items:
        return []
    files = {unicodedata.normalize("NFC", path.name): path for path in _sfx_files(sfx_dir())}
    result = []
    for k, item in enumerate(items, 1):
        where = f"{sid}: 효과음 {k}"
        if not isinstance(item, dict) or not {"at", "name"} <= set(item) or set(item) - {"at", "name", "volume"}:
            raise ValueError(f"{where}에는 at·name(선택 volume)만 씁니다")
        if item["name"] not in CATALOG:
            raise ValueError(f"{where}: 없는 이름입니다: {item['name']} (가능: {', '.join(CATALOG)})")
        name, skip, volume, _ = CATALOG[item["name"]]
        volume = item.get("volume", volume)
        if isinstance(volume, bool) or not isinstance(volume, (int, float)) or not 0 < volume <= 2:
            raise ValueError(f"{where}: volume은 0보다 크고 2 이하여야 합니다")
        if not isinstance(item["at"], (int, float)) or not any(a <= item["at"] < b for a, b, _ in short["segments"]):
            raise ValueError(f"{where}: at은 한 영상 구간 안의 시각이어야 합니다")
        if name not in files:
            raise ValueError(f"{where}: 효과음 파일이 없습니다: {sfx_dir() / name}")
        result.append({"at": float(item["at"]), "name": item["name"], "path": str(files[name]),
                       "skip": skip, "volume": float(volume)})
    return result


def check_effects(short, to_out):
    """Warn (stderr) about crowding; ``to_out`` maps source to output seconds."""
    effects = sound_effects(short)
    if len(effects) > MANY:
        print(f"{short['id']}: 효과음이 {len(effects)}개입니다. {MANY}개 이하를 권합니다", file=sys.stderr)
    times = sorted((to_out(e["at"]), e["name"]) for e in effects)
    for (a, first), (b, second) in zip(times, times[1:]):
        if b - a < MIN_GAP:
            print(f"{short['id']}: 효과음 {first}와 {second}의 간격이 {b - a:.1f}초입니다", file=sys.stderr)
