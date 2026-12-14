import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shorts"))
from capcut_mac import app_project_name, create_mac98_draft


class MacCapCutTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.projects = self.base / "capcut-projects"
        self.template = self.projects / "blank"
        self.template.mkdir(parents=True)
        self.output_root = self.base / "output" / "2026-11-19" / "job" / "capcut_drafts"
        self.draft = self.output_root / "s1"
        self.draft.mkdir(parents=True)
        self.source = self.base / "source.mp4"
        self.source.touch()
        self.preview = self.base / "preview.mp4"
        self.preview.touch()
        self.sfx = self.base / "sfx"
        env = patch.dict(os.environ, {"SHORTS_SFX_DIR": str(self.sfx)})
        env.start()
        self.addCleanup(env.stop)

        native_info = {
            "id": "TEMPLATE-ID",
            "version": 360000,
            "new_version": "193.0.0",
            "name": "",
            "duration": 0,
            "tracks": [],
            "platform": {"os": "mac", "app_version": "9.8.0"},
            "last_modified_platform": {"os": "mac", "app_version": "9.8.0"},
            "materials": {"videos": []},
        }
        meta = {"draft_id": "TEMPLATE-DRAFT-ID", "draft_name": "blank"}
        (self.template / "draft_info.json").write_text(json.dumps(native_info))
        (self.template / "draft_meta_info.json").write_text(json.dumps(meta))
        (self.template / "template.tmp").write_text(json.dumps(native_info))
        (self.template / "template-2.tmp").write_text(json.dumps(native_info))
        (self.template / "timeline_layout.json").write_text(json.dumps({
            "dockItems": [{"timelineIds": ["TEMPLATE-ID"], "timelineNames": ["Timeline 01"]}],
        }))
        (self.template / "attachment_editing.json").write_text("{}")
        (self.template / "attachment_pc_common.json").write_text("{}")
        timeline_root = self.template / "Timelines"
        timeline_root.mkdir()
        (timeline_root / "project.json").write_text(json.dumps({
            "id": "TEMPLATE-ID",
            "main_timeline_id": "TEMPLATE-ID",
            "timelines": [{"id": "TEMPLATE-ID", "name": "Timeline 01"}],
        }))
        (timeline_root / "TEMPLATE-ID").mkdir()
        (timeline_root / "TEMPLATE-ID" / "draft_info.json").write_text(json.dumps(native_info))
        (self.projects / "root_meta_info.json").write_text(json.dumps({
            "draft_ids": 3,
            "all_draft_store": [{
                "draft_fold_path": str(self.template),
                "draft_name": "blank",
                "draft_id": "TEMPLATE-DRAFT-ID",
            }],
        }))
        generated = {
            "id": "PYCAPCUT-ID",
            "version": 140000,
            "new_version": "140.0.0",
            "name": "s1",
            "duration": 12_000_000,
            "tracks": [{"id": "video-track"}],
            "platform": {"os": "windows"},
            "last_modified_platform": {"os": "windows"},
            "materials": {"videos": [{"path": str(self.source)}]},
        }
        (self.draft / "draft_content.json").write_text(json.dumps(generated))

    def fake_subprocess(self, command, **kwargs):
        if command[0] == "pgrep":
            return SimpleNamespace(returncode=1)
        Path(command[-1]).write_bytes(b"cover")
        return SimpleNamespace(returncode=0)

    def test_creates_native_output_and_registers_app_copy(self):
        with patch("capcut_mac.subprocess.run", side_effect=self.fake_subprocess):
            create_mac98_draft(
                self.draft, self.preview, "s1", self.output_root,
                projects_dir=self.projects,
            )

        output_info = json.loads((self.draft / "draft_info.json").read_text())
        self.assertEqual(output_info["platform"]["os"], "mac")
        self.assertEqual(output_info["new_version"], "193.0.0")
        self.assertNotEqual(output_info["id"], "PYCAPCUT-ID")
        self.assertTrue((self.draft / "Timelines" / output_info["id"] / "draft_info.json").is_file())
        self.assertEqual(
            json.loads((self.draft / "Timelines/project.json").read_text())["main_timeline_id"],
            output_info["id"],
        )

        registry = json.loads((self.projects / "root_meta_info.json").read_text())
        self.assertEqual(registry["draft_ids"], 3)
        self.assertEqual(len(registry["all_draft_store"]), 2)
        app_folder = Path(registry["all_draft_store"][-1]["draft_fold_path"])
        app_info = json.loads((app_folder / "draft_info.json").read_text())
        app_meta = json.loads((app_folder / "draft_meta_info.json").read_text())
        self.assertEqual(app_info["id"], output_info["id"])
        self.assertEqual(app_info["name"], "2026-11-19-job-s1-mac98")
        self.assertEqual(app_meta["draft_fold_path"], str(app_folder))
        self.assertTrue((app_folder / "draft_cover.jpg").is_file())

    def test_app_project_is_named_after_upload_title(self):
        title = "설거지해도 안 떨어졌다는 고소영 크리스마스 네일, 사실 스티커였음"
        with patch("capcut_mac.subprocess.run", side_effect=self.fake_subprocess):
            create_mac98_draft(self.draft, self.preview, "s1", self.output_root,
                               projects_dir=self.projects, upload_title=title)
            create_mac98_draft(self.draft, self.preview, "s1", self.output_root,
                               projects_dir=self.projects, upload_title=title)

        registry = json.loads((self.projects / "root_meta_info.json").read_text())
        names = [entry["draft_name"] for entry in registry["all_draft_store"][-2:]]
        self.assertEqual(names, [f"2026-11-19-{title}", f"2026-11-19-{title} (2)"])
        app_info = json.loads((self.projects / names[0] / "draft_info.json").read_text())
        self.assertEqual(app_info["name"], names[0])

    def test_project_name_cleans_unsafe_characters(self):
        self.assertEqual(app_project_name("2026-12-14", "job", "s1", " 1/2 가격:\n대박 "),
                         "2026-12-14-1／2 가격： 대박")
        self.assertEqual(app_project_name("2026-12-14", "job", "s1", None),
                         "2026-12-14-job-s1-mac98")

    def test_accepts_capcut_99_template_layout(self):
        # 9.9.0 keeps template.tmp and attachment_editing.json only in the timeline folder.
        for path in (self.template / "draft_info.json",
                     self.template / "Timelines" / "TEMPLATE-ID" / "draft_info.json"):
            info = json.loads(path.read_text())
            info.update({
                "new_version": "195.0.0",
                "platform": {"os": "mac", "app_version": "9.9.0"},
                "last_modified_platform": {"os": "mac", "app_version": "9.9.0"},
            })
            path.write_text(json.dumps(info))
        timeline = self.template / "Timelines" / "TEMPLATE-ID"
        (self.template / "template.tmp").rename(timeline / "template.tmp")
        (self.template / "attachment_editing.json").rename(timeline / "attachment_editing.json")

        with patch("capcut_mac.subprocess.run", side_effect=self.fake_subprocess):
            create_mac98_draft(
                self.draft, self.preview, "s1", self.output_root,
                projects_dir=self.projects,
            )

        output_info = json.loads((self.draft / "draft_info.json").read_text())
        self.assertEqual(output_info["new_version"], "195.0.0")
        self.assertEqual(output_info["platform"]["app_version"], "9.9.0")
        out_timeline = self.draft / "Timelines" / output_info["id"]
        self.assertTrue((out_timeline / "template.tmp").is_file())
        self.assertTrue((out_timeline / "attachment_editing.json").is_file())

    def test_media_library_keeps_files_only(self):
        # Template media library: root file + an imported folder with a file inside.
        meta = json.loads((self.template / "draft_meta_info.json").read_text())
        meta["draft_materials"] = [{"type": 0, "value": [
            {"id": "root-file", "file_Path": "/x/root.mp3"},
            {"id": "nested-file", "file_Path": "/x/sub/nested.mp3"},
        ]}]
        (self.template / "draft_meta_info.json").write_text(json.dumps(meta))
        (self.template / "draft_virtual_store.json").write_text(json.dumps({
            "draft_materials": [],
            "draft_virtual_store": [
                {"type": 0, "value": [{"id": ""}, {"id": "folder-1", "display_name": "sub"}]},
                {"type": 1, "value": [
                    {"child_id": "root-file", "parent_id": ""},
                    {"child_id": "folder-1", "parent_id": ""},
                    {"child_id": "nested-file", "parent_id": "folder-1"},
                ]},
            ],
        }))
        (self.sfx / "pack").mkdir(parents=True)
        (self.sfx / "ding.mp3").write_bytes(b"a")
        (self.sfx / "notes.txt").write_text("link")
        (self.sfx / "pack" / "inner.wav").write_bytes(b"a")

        with patch("capcut_mac.subprocess.run", side_effect=self.fake_subprocess), \
                patch("capcut_mac._audio_duration_us", return_value=500_000):
            create_mac98_draft(
                self.draft, self.preview, "s1", self.output_root,
                projects_dir=self.projects,
            )

        app_folder = Path(json.loads(
            (self.projects / "root_meta_info.json").read_text()
        )["all_draft_store"][-1]["draft_fold_path"])
        for folder in (self.draft, app_folder):
            library = json.loads((folder / "draft_meta_info.json").read_text())["draft_materials"][0]["value"]
            paths = [item["file_Path"] for item in library]
            self.assertEqual(paths, ["/x/root.mp3", str(self.sfx / "ding.mp3")])
            self.assertEqual(library[-1]["duration"], 500_000)
            store = json.loads((folder / "draft_virtual_store.json").read_text())["draft_virtual_store"]
            self.assertEqual(store[0]["value"], [{"id": ""}])
            self.assertEqual({link["parent_id"] for link in store[1]["value"]}, {""})
            self.assertEqual(
                {link["child_id"] for link in store[1]["value"]},
                {"root-file", library[-1]["id"]},
            )

    def test_unsupported_version_is_rejected(self):
        info = json.loads((self.template / "draft_info.json").read_text())
        info["platform"]["app_version"] = "9.7.0"
        (self.template / "draft_info.json").write_text(json.dumps(info))
        with patch("capcut_mac.subprocess.run", side_effect=self.fake_subprocess):
            with self.assertRaises(FileNotFoundError):
                create_mac98_draft(
                    self.draft, self.preview, "s1", self.output_root,
                    projects_dir=self.projects,
                )

    def test_missing_source_media_is_rejected(self):
        content = json.loads((self.draft / "draft_content.json").read_text())
        content["materials"]["videos"][0]["path"] = str(self.base / "missing.mp4")
        (self.draft / "draft_content.json").write_text(json.dumps(content))
        with patch("capcut_mac.subprocess.run", side_effect=self.fake_subprocess):
            with self.assertRaises(FileNotFoundError):
                create_mac98_draft(
                    self.draft, self.preview, "s1", self.output_root,
                    projects_dir=self.projects,
                )
        self.assertEqual(len(json.loads(
            (self.projects / "root_meta_info.json").read_text()
        )["all_draft_store"]), 1)


if __name__ == "__main__":
    unittest.main()
