import copy
import json
import os
import shutil
import subprocess
import tempfile
import time
import unicodedata
import uuid
from pathlib import Path


# CapCut app version -> draft "new_version" written by that app on macOS.
SUPPORTED_VERSIONS = {"9.8.0": "193.0.0", "9.9.0": "195.0.0"}


def app_project_name(date, job, short_id, upload_title=None):
    """CapCut project name: "<date>-<upload title>" (2026-12-14 request).

    Without an upload title the old "<date>-<job>-<id>-mac98" name is kept.
    Characters a folder name cannot hold are replaced, whitespace collapsed."""
    if not upload_title or not upload_title.strip():
        return f"{date}-{job}-{short_id}-mac98"
    title = unicodedata.normalize("NFC", upload_title)
    title = "".join(" " if unicodedata.category(c).startswith("C") else c for c in title)
    title = title.replace("/", "／").replace(":", "：")
    title = " ".join(title.split()).strip(" .")
    return f"{date}-{title}"


def _unique_folder(root, name):
    """root/name, or root/"name (2)"… when an earlier render used the same name."""
    folder, number = root / name, 2
    while folder.exists():
        folder, number = root / f"{name} ({number})", number + 1
    return folder


def projects_root():
    return Path(os.environ.get(
        "SHORTS_CAPCUT_PROJECTS_DIR",
        Path.home() / "Movies/CapCut/User Data/Projects/com.lveditor.draft",
    )).expanduser()


AUDIO_SUFFIXES = {".mp3", ".wav", ".m4a", ".aac", ".flac", ".ogg"}


def sfx_dir():
    """Folder whose top-level audio files go into every draft's media library."""
    return Path(os.environ.get(
        "SHORTS_SFX_DIR",
        Path.home() / "Desktop/쇼핑쇼츠/01 연예인 쇼핑쇼츠-승리샘/효과음",
    )).expanduser()


def _sfx_files(folder):
    """Audio files directly in folder; subfolders are not imported (2026-12-06 request)."""
    folder = Path(folder)
    if not folder.is_dir():
        return []
    return sorted(
        path for path in folder.iterdir()
        if path.is_file() and path.suffix.lower() in AUDIO_SUFFIXES
    )


def _audio_duration_us(path):
    output = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=nw=1:nk=1", str(path),
    ], text=True)
    return int(round(float(output.strip()) * 1_000_000))


def _nfc(text):
    # macOS returns NFD Korean filenames; CapCut stores NFC paths.
    return unicodedata.normalize("NFC", text)


def _media_library(meta, store, sound_files, now_us):
    """Keep only root-level media: drop media-library folders and their contents
    (inherited from the template), then add missing sound-effect files at the root."""
    groups = store.setdefault("draft_virtual_store", [])
    folders_group = next((g for g in groups if g.get("type") == 0), None)
    links_group = next((g for g in groups if g.get("type") == 1), None)
    folder_ids = {
        item["id"] for item in (folders_group or {}).get("value", []) if item.get("id")
    }
    links = (links_group or {}).get("value", [])
    inside = {link["child_id"] for link in links if link.get("parent_id") in folder_ids}
    removed = folder_ids | inside
    if folders_group is not None:
        folders_group["value"] = [
            item for item in folders_group["value"] if not item.get("id")
        ]
    if links_group is not None:
        links_group["value"] = [
            link for link in links
            if link.get("child_id") not in removed and link.get("parent_id") not in removed
        ]

    materials = meta.setdefault("draft_materials", [])
    library = next((g for g in materials if g.get("type") == 0), None)
    if library is None:
        library = {"type": 0, "value": []}
        materials.insert(0, library)
    library["value"] = [
        item for item in library["value"] if item.get("id") not in removed
    ]

    present = {_nfc(item.get("file_Path") or "") for item in library["value"]}
    seconds = now_us // 1_000_000
    for path in sound_files:
        file_path = _nfc(str(path))
        if file_path in present:
            continue
        duration = _audio_duration_us(path)
        material_id = str(uuid.uuid4())
        library["value"].append({
            "ai_group_type": "",
            "create_time": int(path.stat().st_mtime),
            "duration": duration,
            "enter_from": 0,
            "extra_info": _nfc(path.name),
            "file_Path": file_path,
            "height": 0,
            "id": material_id,
            "import_time": seconds,
            "import_time_ms": now_us,
            "item_source": 1,
            "material_color_tag": "",
            "md5": "",
            "metetype": "music",
            "roughcut_time_range": {"duration": duration, "start": 0},
            "sub_time_range": {"duration": -1, "start": -1},
            "type": 0,
            "width": 0,
        })
        if links_group is None:
            links_group = {"type": 1, "value": []}
            groups.append(links_group)
        links_group["value"].append({"child_id": material_id, "parent_id": ""})
    return meta, store


def find_native_template(root):
    root = Path(root)
    index_path = root / "root_meta_info.json"
    if not index_path.is_file():
        raise FileNotFoundError(f"CapCut project index not found: {index_path}")
    registered = {
        entry.get("draft_fold_path")
        for entry in _read_json(index_path).get("all_draft_store", [])
    }

    candidates = []
    for info_path in root.glob("*/draft_info.json"):
        folder = info_path.parent
        try:
            info = json.loads(info_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        platform = info.get("platform", {})
        timeline_id = info.get("id")
        timeline = folder / "Timelines" / str(timeline_id)
        if (
            platform.get("os") == "mac"
            and SUPPORTED_VERSIONS.get(platform.get("app_version")) == info.get("new_version")
            and str(folder) in registered
            and (folder / "draft_meta_info.json").is_file()
            and _template_file(folder, "template.tmp").is_file()
            and (folder / "template-2.tmp").is_file()
            and (folder / "Timelines" / "project.json").is_file()
            and (timeline / "draft_info.json").is_file()
        ):
            blank = info.get("duration") == 0 and not info.get("tracks")
            candidates.append((folder, blank))
    if not candidates:
        raise FileNotFoundError(
            "A registered native CapCut project "
            f"({', '.join(SUPPORTED_VERSIONS)}) is required; "
            "create and save a project in CapCut before rendering"
        )
    return max(
        candidates,
        key=lambda item: (item[1], item[0].stat().st_mtime_ns),
    )[0]


def _template_file(template, filename):
    """CapCut 9.8.0 keeps some files at the project root; 9.9.0 keeps them
    only inside the main timeline folder."""
    template = Path(template)
    if (template / filename).is_file():
        return template / filename
    timeline_id = _read_json(template / "draft_info.json").get("id")
    return template / "Timelines" / str(timeline_id) / filename


def _read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _write_json(path, value, compact=False):
    options = {"ensure_ascii": False}
    if compact:
        options["separators"] = (",", ":")
    else:
        options["indent"] = 2
    Path(path).write_text(
        json.dumps(value, **options) + ("" if compact else "\n"),
        encoding="utf-8",
    )


def _copy_native_support(template, folder):
    shutil.copytree(
        template,
        folder,
        dirs_exist_ok=True,
        ignore=shutil.ignore_patterns(
            "draft_info.json", "draft_info.json.bak", "draft_meta_info.json",
            "template-2.tmp", "template.tmp", "draft_cover.jpg", "Timelines",
        ),
    )


def _write_project(folder, template, project, meta, meta_id, created_us):
    folder = Path(folder)
    project_json = json.dumps(project, ensure_ascii=False, separators=(",", ":"))
    for filename in ("draft_info.json", "template-2.tmp", "draft_content.json",
                     "draft_info.json.bak"):
        (folder / filename).write_text(project_json, encoding="utf-8")

    legacy = _read_json(_template_file(template, "template.tmp"))
    legacy.update(project)
    _write_json(folder / "template.tmp", legacy, compact=True)

    timeline_id = project["id"]
    timeline_folder = folder / "Timelines" / timeline_id
    timeline_folder.mkdir(parents=True, exist_ok=True)
    for filename in ("draft_info.json", "template-2.tmp", "draft_info.json.bak"):
        (timeline_folder / filename).write_text(project_json, encoding="utf-8")
    _write_json(timeline_folder / "template.tmp", legacy, compact=True)
    for filename in ("attachment_editing.json", "attachment_pc_common.json"):
        shutil.copy2(_template_file(template, filename), timeline_folder / filename)

    index = _read_json(Path(template) / "Timelines" / "project.json")
    index["id"] = timeline_id
    index["main_timeline_id"] = timeline_id
    index["create_time"] = created_us
    index["update_time"] = created_us
    if not index.get("timelines"):
        raise ValueError(f"Native CapCut template has no timeline: {template}")
    for timeline in index["timelines"]:
        timeline.update({
            "id": timeline_id,
            "name": "Timeline 01",
            "create_time": created_us,
            "update_time": created_us,
        })
    _write_json(folder / "Timelines" / "project.json", index, compact=True)

    layout = _read_json(Path(template) / "timeline_layout.json")
    for dock in layout.get("dockItems", []):
        dock["timelineIds"] = [timeline_id]
        dock["timelineNames"] = ["Timeline 01"]
    _write_json(folder / "timeline_layout.json", layout, compact=True)

    seconds = created_us // 1_000_000
    (folder / "draft_settings").write_text(
        "[General]\n"
        "cloud_last_modify_platform=mac\n"
        f"draft_create_time={seconds}\n"
        f"draft_last_edit_time={seconds}\n"
        "real_edit_keys=1\n"
        "real_edit_seconds=1\n",
        encoding="utf-8",
    )
    meta["draft_id"] = meta_id
    meta["draft_name"] = project["name"]
    meta["draft_root_path"] = str(folder.parent)
    meta["draft_fold_path"] = str(folder)
    meta["draft_cover"] = "draft_cover.jpg"
    meta["draft_timeline_materials_size_"] = len(project_json.encode("utf-8"))
    meta["tm_draft_create"] = created_us
    meta["tm_draft_modified"] = created_us
    meta["tm_duration"] = project["duration"]
    _write_json(folder / "draft_meta_info.json", meta)


def _ensure_capcut_closed():
    result = subprocess.run(
        ["pgrep", "-x", "CapCut"], capture_output=True, check=False,
    )
    if result.returncode == 0:
        raise RuntimeError("Close CapCut before generating a native draft")
    if result.returncode != 1:
        raise RuntimeError("Could not verify whether CapCut is closed")


def _write_registry(root, registry):
    fd, temporary = tempfile.mkstemp(
        dir=root, prefix=".root_meta_info-", suffix=".tmp",
    )
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as file:
            json.dump(registry, file, ensure_ascii=False, indent=2)
            file.write("\n")
            file.flush()
            os.fsync(file.fileno())
        os.replace(temporary, Path(root) / "root_meta_info.json")
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def create_mac98_draft(draft_folder, rendered_video, short_id, output_root,
                       projects_dir=None, upload_title=None):
    output_folder = Path(draft_folder)
    rendered_video = Path(rendered_video)
    root = Path(projects_dir) if projects_dir else projects_root()
    if not rendered_video.is_file():
        raise FileNotFoundError(rendered_video)
    if not (output_folder / "draft_content.json").is_file():
        raise FileNotFoundError(output_folder / "draft_content.json")
    _ensure_capcut_closed()
    template = find_native_template(root)
    index_path = root / "root_meta_info.json"
    registry = _read_json(index_path)
    template_entry = next(
        (entry for entry in registry["all_draft_store"]
         if entry.get("draft_fold_path") == str(template)),
        None,
    )
    if template_entry is None:
        raise ValueError(f"Native CapCut template is not registered: {template}")

    generated = _read_json(output_folder / "draft_content.json")
    media_paths = {
        material["path"]
        for material in generated.get("materials", {}).get("videos", [])
        if material.get("path")
    }
    missing = sorted(path for path in media_paths if not Path(path).is_file())
    if missing:
        raise FileNotFoundError(f"CapCut source media is missing: {missing}")

    now_us = time.time_ns() // 1000
    native_info = _read_json(template / "draft_info.json")
    project = copy.deepcopy(native_info)
    project.update(generated)
    project.update({
        "id": str(uuid.uuid4()).upper(),
        "name": short_id,
        "version": native_info["version"],
        "new_version": native_info["new_version"],
        "platform": copy.deepcopy(native_info["platform"]),
        "last_modified_platform": copy.deepcopy(native_info["last_modified_platform"]),
    })
    meta_id = str(uuid.uuid4()).upper()
    meta = copy.deepcopy(_read_json(template / "draft_meta_info.json"))
    _copy_native_support(template, output_folder)
    store_path = output_folder / "draft_virtual_store.json"
    store = _read_json(store_path) if store_path.is_file() else {
        "draft_materials": [], "draft_virtual_store": [],
    }
    meta, store = _media_library(meta, store, _sfx_files(sfx_dir()), now_us)
    _write_json(store_path, store, compact=True)
    _write_project(output_folder, template, project, meta, meta_id, now_us)
    subprocess.run([
        "ffmpeg", "-v", "error", "-ss", "0.5", "-i", str(rendered_video),
        "-frames:v", "1", "-pix_fmt", "yuvj420p", "-y",
        str(output_folder / "draft_cover.jpg"),
    ], check=True)

    output_root = Path(output_root)
    date, job = output_root.parent.parent.name, output_root.parent.name
    app_folder = _unique_folder(root, app_project_name(date, job, short_id, upload_title))
    app_name = app_folder.name
    shutil.copytree(output_folder, app_folder)

    installed = _read_json(app_folder / "draft_info.json")
    installed["name"] = app_name
    installed_json = json.dumps(installed, ensure_ascii=False, separators=(",", ":"))
    for filename in ("draft_info.json", "template-2.tmp", "draft_content.json",
                     "draft_info.json.bak"):
        (app_folder / filename).write_text(installed_json, encoding="utf-8")
    installed_legacy = _read_json(app_folder / "template.tmp")
    installed_legacy.update(installed)
    _write_json(app_folder / "template.tmp", installed_legacy, compact=True)
    timeline_folder = app_folder / "Timelines" / installed["id"]
    for filename in ("draft_info.json", "template-2.tmp", "draft_info.json.bak"):
        (timeline_folder / filename).write_text(installed_json, encoding="utf-8")
    _write_json(timeline_folder / "template.tmp", installed_legacy, compact=True)

    installed_meta = _read_json(app_folder / "draft_meta_info.json")
    installed_meta.update({
        "draft_name": app_name,
        "draft_root_path": str(root),
        "draft_fold_path": str(app_folder),
        "draft_timeline_materials_size_": len(installed_json.encode("utf-8")),
    })
    _write_json(app_folder / "draft_meta_info.json", installed_meta)
    size = len(installed_json.encode("utf-8"))

    entry = copy.deepcopy(template_entry)
    entry.update({
        "draft_cover": str(app_folder / "draft_cover.jpg"),
        "draft_fold_path": str(app_folder),
        "draft_id": meta_id,
        "draft_json_file": str(app_folder / "draft_info.json"),
        "draft_name": app_name,
        "draft_root_path": str(root),
        "draft_timeline_materials_size": size,
        "tm_draft_create": now_us,
        "tm_draft_modified": now_us,
        "tm_draft_removed": 0,
        "tm_duration": installed["duration"],
    })
    registry["all_draft_store"].append(entry)
    _write_registry(root, registry)
    print(f"CapCut {native_info['platform']['app_version']} draft registered:", app_folder)
