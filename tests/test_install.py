from __future__ import annotations

import sys

sys.dont_write_bytecode = True

import io
import json
import os
import shutil
import tarfile
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import install as installer  # noqa: E402


def _make_tar_gz(
    tar_path: Path,
    files: dict[str, str],
    root_prefix: str = "upstream-sha",
    modes: dict[str, int] | None = None,
) -> None:
    modes = modes or {}
    with tarfile.open(tar_path, "w:gz") as tf:
        for rel, content in files.items():
            data = content.encode("utf-8")
            info = tarfile.TarInfo(name=f"{root_prefix}/{rel}" if root_prefix else rel)
            info.size = len(data)
            info.mode = modes.get(rel, 0o644)
            tf.addfile(info, io.BytesIO(data))


class TestInstaller(unittest.TestCase):
    def test_list_bots_outputs_flagships(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = installer.main(["--list", "--repo-root", str(REPO_ROOT)])
        self.assertEqual(rc, 0)
        out = buf.getvalue()
        self.assertIn("mattpocockuk", out)
        self.assertIn("poteto", out)

    def test_dry_run_does_not_create_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bot_home = Path(tmp) / "target"
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = installer.main(
                    [
                        "mattpocockuk",
                        "--bot-home",
                        str(bot_home),
                        "--dry-run",
                        "--repo-root",
                        str(REPO_ROOT),
                    ]
                )
            self.assertEqual(rc, 0)
            self.assertFalse(bot_home.exists())
            self.assertIn("DRY-RUN", buf.getvalue())
            self.assertIn("Toolbox Guidance", buf.getvalue())

    def test_fresh_install_and_safe_upgrades(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            repo_copy = tmp_path / "repo"
            shutil.copytree(REPO_ROOT, repo_copy, ignore=shutil.ignore_patterns(".git", "__pycache__"))
            bot_home = tmp_path / "bot-home"

            res1 = installer.install_bot(
                "mattpocockuk", bot_home, repo_root=repo_copy, skip_upstream=True
            )
            self.assertEqual(res1["soulStatus"], "created")
            self.assertEqual(res1["memoryStatus"], "seeded")
            self.assertTrue((bot_home / "SOUL.md").is_file())
            self.assertTrue((bot_home / "MEMORY.md").is_file())
            self.assertTrue((bot_home / "memory" / "public-facts.md").is_file())
            self.assertTrue((bot_home / "skills" / "matt-skills-pack" / "SKILL.md").is_file())

            user_memory = (bot_home / "MEMORY.md").read_text(encoding="utf-8") + "\n- Private user note\n"
            (bot_home / "MEMORY.md").write_text(user_memory, encoding="utf-8")
            (bot_home / "bot.json").write_text('{"id":"local"}\n', encoding="utf-8")
            (bot_home / "AGENTS.md").write_text("# Local agents\n", encoding="utf-8")
            (bot_home / "CLAUDE.md").write_text("# Local claude\n", encoding="utf-8")

            bp_soul = repo_copy / "bots" / "mattpocockuk" / "SOUL.md"
            v2_soul = bp_soul.read_text(encoding="utf-8") + "\n<!-- blueprint v2 -->\n"
            bp_soul.write_text(v2_soul, encoding="utf-8")

            res2 = installer.install_bot(
                "mattpocockuk", bot_home, repo_root=repo_copy, skip_upstream=True
            )
            self.assertEqual(res2["soulStatus"], "updated")
            self.assertFalse(res2["soulUpstreamWritten"])
            self.assertEqual((bot_home / "SOUL.md").read_text(encoding="utf-8"), v2_soul)
            self.assertFalse((bot_home / "SOUL.upstream.md").exists())
            self.assertEqual((bot_home / "MEMORY.md").read_text(encoding="utf-8"), user_memory)
            self.assertEqual((bot_home / "bot.json").read_text(encoding="utf-8"), '{"id":"local"}\n')
            self.assertEqual((bot_home / "AGENTS.md").read_text(encoding="utf-8"), "# Local agents\n")
            self.assertEqual((bot_home / "CLAUDE.md").read_text(encoding="utf-8"), "# Local claude\n")

            local_custom_soul = v2_soul + "\n<!-- user local tweak -->\n"
            (bot_home / "SOUL.md").write_text(local_custom_soul, encoding="utf-8")
            v3_soul = bp_soul.read_text(encoding="utf-8") + "\n<!-- blueprint v3 -->\n"
            bp_soul.write_text(v3_soul, encoding="utf-8")

            res3 = installer.install_bot(
                "mattpocockuk", bot_home, repo_root=repo_copy, skip_upstream=True
            )
            self.assertEqual(res3["soulStatus"], "preserved-conflict")
            self.assertTrue(res3["soulUpstreamWritten"])
            self.assertEqual((bot_home / "SOUL.md").read_text(encoding="utf-8"), local_custom_soul)
            self.assertEqual((bot_home / "SOUL.upstream.md").read_text(encoding="utf-8"), v3_soul)
            self.assertEqual((bot_home / "MEMORY.md").read_text(encoding="utf-8"), user_memory)

    def test_cross_slug_reuse_guard_and_force_switch(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bot_home = Path(tmp) / "shared-home"
            installer.install_bot("mattpocockuk", bot_home, repo_root=REPO_ROOT, skip_upstream=True)
            orig_soul = (bot_home / "SOUL.md").read_bytes()
            custom_mem = (bot_home / "MEMORY.md").read_bytes() + b"\n- Matt local memory\n"
            (bot_home / "MEMORY.md").write_bytes(custom_mem)

            # Default cross-slug install must fail without mutating existing state
            with self.assertRaises(RuntimeError):
                installer.install_bot("poteto", bot_home, repo_root=REPO_ROOT, skip_upstream=True)
            state_after_block = json.loads((bot_home / ".orca-bots-install.json").read_text(encoding="utf-8"))
            self.assertEqual(state_after_block["slug"], "mattpocockuk")
            self.assertEqual((bot_home / "SOUL.md").read_bytes(), orig_soul)

            # Explicit --force-switch-slug succeeds while preserving MEMORY.md and writing SOUL.upstream.md
            res = installer.install_bot(
                "poteto",
                bot_home,
                repo_root=REPO_ROOT,
                skip_upstream=True,
                force_switch_slug=True,
            )
            self.assertEqual(res["slug"], "poteto")
            self.assertEqual(res["soulStatus"], "preserved-conflict")
            self.assertTrue(res["soulUpstreamWritten"])
            self.assertEqual((bot_home / "MEMORY.md").read_bytes(), custom_mem)
            self.assertEqual((bot_home / "SOUL.md").read_bytes(), orig_soul)
            self.assertTrue((bot_home / "SOUL.upstream.md").is_file())
            state_after_switch = json.loads((bot_home / ".orca-bots-install.json").read_text(encoding="utf-8"))
            self.assertEqual(state_after_switch["slug"], "poteto")

    def test_manual_soul_without_state_file_requires_force_switch(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)

            # 1. Differing manual SOUL.md without .orca-bots-install.json must be rejected
            bot_home = tmp_path / "manual-bot"
            bot_home.mkdir()
            manual_soul = b"# My hand-crafted custom persona\n"
            manual_mem = b"# My manual memory\n"
            (bot_home / "SOUL.md").write_bytes(manual_soul)
            (bot_home / "MEMORY.md").write_bytes(manual_mem)

            with self.assertRaises(RuntimeError):
                installer.install_bot("mattpocockuk", bot_home, repo_root=REPO_ROOT, skip_upstream=True)
            self.assertFalse((bot_home / "memory" / "public-facts.md").exists())
            self.assertEqual((bot_home / "SOUL.md").read_bytes(), manual_soul)
            self.assertEqual((bot_home / "MEMORY.md").read_bytes(), manual_mem)

            # 2. Explicit --force-switch-slug allows install while preserving manual SOUL.md via SOUL.upstream.md
            res = installer.install_bot(
                "mattpocockuk",
                bot_home,
                repo_root=REPO_ROOT,
                skip_upstream=True,
                force_switch_slug=True,
            )
            self.assertEqual(res["soulStatus"], "preserved-conflict")
            self.assertTrue(res["soulUpstreamWritten"])
            self.assertEqual((bot_home / "SOUL.md").read_bytes(), manual_soul)
            self.assertEqual((bot_home / "MEMORY.md").read_bytes(), manual_mem)
            self.assertTrue((bot_home / "memory" / "public-facts.md").is_file())

            # 3. Identical manual SOUL.md without state file adopts cleanly without force flag
            adopt_home = tmp_path / "adopt-bot"
            adopt_home.mkdir()
            shutil.copyfile(REPO_ROOT / "bots" / "mattpocockuk" / "SOUL.md", adopt_home / "SOUL.md")
            res_adopt = installer.install_bot(
                "mattpocockuk", adopt_home, repo_root=REPO_ROOT, skip_upstream=True
            )
            self.assertEqual(res_adopt["soulStatus"], "unchanged")
            self.assertTrue((adopt_home / ".orca-bots-install.json").is_file())

    def test_rejects_trailing_newline_slug_and_intermediate_destination_symlinks(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            outside = tmp_path / "outside"
            outside.mkdir()

            # 1. Trailing newline slug must be rejected by \Z + fullmatch
            with self.assertRaises(ValueError):
                installer.install_bot("poteto\n", tmp_path / "nl-home", repo_root=REPO_ROOT, skip_upstream=True)

            # 2. Pre-existing symlink skills/pstack -> outside dir
            bot1 = tmp_path / "bot-sym-adapter"
            (bot1 / "skills").mkdir(parents=True)
            (bot1 / "skills" / "pstack").symlink_to(outside)
            with self.assertRaises(RuntimeError):
                installer.install_bot("poteto", bot1, repo_root=REPO_ROOT, skip_upstream=True)
            self.assertEqual(list(outside.iterdir()), [])

            # 3. Pre-existing nested symlink skills/pack/sub -> outside dir in copy_tree_clean
            bot2 = tmp_path / "bot-sym-nested"
            (bot2 / "skills" / "pack").mkdir(parents=True)
            (bot2 / "skills" / "pack" / "sub").symlink_to(outside)
            src_tree = tmp_path / "src-pack"
            (src_tree / "sub").mkdir(parents=True)
            (src_tree / "sub" / "SKILL.md").write_text("# Nested\n", encoding="utf-8")
            with self.assertRaises(RuntimeError):
                installer.copy_tree_clean(
                    src_tree,
                    bot2.resolve() / "skills" / "pack",
                    dry_run=False,
                    root_real=bot2.resolve(),
                )
            self.assertEqual(list(outside.iterdir()), [])

            # 4. Pre-existing symlink memory -> outside dir
            bot3 = tmp_path / "bot-sym-memory"
            bot3.mkdir()
            (bot3 / "memory").symlink_to(outside)
            with self.assertRaises(RuntimeError):
                installer.install_bot("mattpocockuk", bot3, repo_root=REPO_ROOT, skip_upstream=True)
            self.assertEqual(list(outside.iterdir()), [])

            # 5. Pre-existing symlink SOUL.md -> outside file
            bot4 = tmp_path / "bot-sym-soul"
            bot4.mkdir()
            outside_file = outside / "target.md"
            outside_file.write_text("# untouched\n", encoding="utf-8")
            (bot4 / "SOUL.md").symlink_to(outside_file)
            with self.assertRaises(RuntimeError):
                installer.install_bot("mattpocockuk", bot4, repo_root=REPO_ROOT, skip_upstream=True)
            self.assertEqual(outside_file.read_text(encoding="utf-8"), "# untouched\n")

    def test_copy_file_syncs_safe_executable_mode_on_unchanged_content(self) -> None:
        if os.name == "nt":
            self.skipTest("POSIX executable bits not applicable on Windows")
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            src = tmp_path / "run.sh"
            dst = tmp_path / "out" / "run.sh"
            src.write_text("#!/bin/sh\necho hi\n", encoding="utf-8")
            os.chmod(src, 0o644)

            self.assertEqual(installer.copy_file_if_changed(src, dst, dry_run=False), "created")
            self.assertEqual(dst.stat().st_mode & 0o777, 0o644)
            self.assertEqual(installer.copy_file_if_changed(src, dst, dry_run=False), "unchanged")

            # Same content, flipped to executable (0o755) -> must update mode and report "updated"
            os.chmod(src, 0o755)
            self.assertEqual(installer.copy_file_if_changed(src, dst, dry_run=False), "updated")
            self.assertEqual(dst.stat().st_mode & 0o777, 0o755)
            self.assertEqual(installer.copy_file_if_changed(src, dst, dry_run=False), "unchanged")

            # Same content, flipped back to non-executable (0o644) -> must clear exec bit and report "updated"
            os.chmod(src, 0o644)
            self.assertEqual(installer.copy_file_if_changed(src, dst, dry_run=False), "updated")
            self.assertEqual(dst.stat().st_mode & 0o777, 0o644)

    def test_tarball_extract_and_claude_plugin_mapping(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            tar_path = tmp_path / "matt.tar.gz"
            _make_tar_gz(
                tar_path,
                {
                    ".claude-plugin/plugin.json": json.dumps(
                        {
                            "version": "1.3.2",
                            "skills": ["./skills/engineering/ask-matt", "./skills/productivity/grilling"],
                        }
                    ),
                    "skills/engineering/ask-matt/SKILL.md": "---\nname: ask-matt\n---\n# Ask Matt\n",
                    "skills/engineering/ask-matt/run.sh": "#!/bin/sh\necho ok\n",
                    "skills/productivity/grilling/SKILL.md": "---\nname: grilling\n---\n# Grilling\n",
                    "skills/in-progress/README.md": "# Beta\n",
                    "skills/in-progress/software-factory/SKILL.md": "---\nname: software-factory\n---\n# SF\n",
                    "LICENSE": "MIT License\n",
                    "README.md": "# Upstream README\n",
                    "GLOSSARY.md": "# Glossary\n",
                    "SCOPE.md": "# Scope\n",
                    ".out-of-scope/caps.md": "# Caps\n",
                },
                modes={"skills/engineering/ask-matt/run.sh": 0o4755},
            )
            extracted = installer.safe_extract_tarball(tar_path, tmp_path / "out")
            if os.name != "nt":
                # Setuid bit must be stripped while retaining 0o755
                run_mode = (extracted / "skills" / "engineering" / "ask-matt" / "run.sh").stat().st_mode & 0o7777
                self.assertEqual(run_mode, 0o755)

            bot_home = tmp_path / "matt-bot"
            res = installer.install_bot(
                "mattpocockuk",
                bot_home,
                repo_root=REPO_ROOT,
                skip_upstream=False,
                upstream_fetcher=lambda _entry, _work: extracted,
            )
            self.assertEqual(res["upstream"][0]["status"], "installed")
            self.assertTrue((bot_home / "skills" / "ask-matt" / "SKILL.md").is_file())
            self.assertTrue((bot_home / "skills" / "grilling" / "SKILL.md").is_file())
            self.assertTrue(
                (bot_home / "skills" / "matt-skills-pack" / "beta-skills" / "software-factory" / "SKILL.md").is_file()
            )
            self.assertTrue((bot_home / "skills" / "matt-skills-pack" / "LICENSE").is_file())
            self.assertTrue((bot_home / "skills" / "matt-skills-pack" / "governance" / "SCOPE.md").is_file())
            pack_md = (bot_home / "skills" / "matt-skills-pack" / "SKILL.md").read_text(encoding="utf-8")
            self.assertIn("## Orca Runtime Adaptation Rules", pack_md)

    def test_tarball_rejects_traversal_symlinks_hardlinks_and_fifos(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)

            # 1. Path traversal (..)
            evil_trav = tmp_path / "trav.tar.gz"
            _make_tar_gz(evil_trav, {"../escape.txt": "boom"}, root_prefix="")
            with self.assertRaises(RuntimeError):
                installer.safe_extract_tarball(evil_trav, tmp_path / "out1")

            # 2. Absolute path
            evil_abs = tmp_path / "abs.tar.gz"
            _make_tar_gz(evil_abs, {"/etc/evil.txt": "boom"}, root_prefix="")
            with self.assertRaises(RuntimeError):
                installer.safe_extract_tarball(evil_abs, tmp_path / "out2")

            # 3. Symlink member
            evil_sym = tmp_path / "sym.tar.gz"
            with tarfile.open(evil_sym, "w:gz") as tf:
                info = tarfile.TarInfo(name="pkg/link")
                info.type = tarfile.SYMTYPE
                info.linkname = "target.txt"
                tf.addfile(info)
            with self.assertRaises(RuntimeError):
                installer.safe_extract_tarball(evil_sym, tmp_path / "out3")

            # 4. Hardlink member
            evil_lnk = tmp_path / "lnk.tar.gz"
            with tarfile.open(evil_lnk, "w:gz") as tf:
                info = tarfile.TarInfo(name="pkg/hardlink")
                info.type = tarfile.LNKTYPE
                info.linkname = "pkg/other"
                tf.addfile(info)
            with self.assertRaises(RuntimeError):
                installer.safe_extract_tarball(evil_lnk, tmp_path / "out4")

            # 5. FIFO member
            evil_fifo = tmp_path / "fifo.tar.gz"
            with tarfile.open(evil_fifo, "w:gz") as tf:
                info = tarfile.TarInfo(name="pkg/pipe")
                info.type = tarfile.FIFOTYPE
                tf.addfile(info)
            with self.assertRaises(RuntimeError):
                installer.safe_extract_tarball(evil_fifo, tmp_path / "out5")

    def test_install_mapping_and_patches_cannot_escape_skills_or_touch_uninstalled_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            src_root = tmp_path / "upstream"
            (src_root / "skills" / "demo").mkdir(parents=True)
            (src_root / "skills" / "demo" / "SKILL.md").write_text("# Demo\n", encoding="utf-8")
            (src_root / "evil.txt").write_text("pwned\n", encoding="utf-8")

            bot_home = tmp_path / "bot-home"
            (bot_home / "skills" / "preexisting").mkdir(parents=True)
            (bot_home / "MEMORY.md").write_text("# Keep me\n", encoding="utf-8")
            (bot_home / "SOUL.md").write_text("# Keep soul\n", encoding="utf-8")
            preexisting = bot_home / "skills" / "preexisting" / "SKILL.md"
            preexisting.write_text("# Preexisting\n", encoding="utf-8")

            # 1. Mapping destination outside skills/ (MEMORY.md)
            bad_entry_mem = {
                "repo": "owner/repo",
                "installMapping": {
                    "mode": "generic",
                    "copyFiles": [{"src": "evil.txt", "dst": "MEMORY.md"}],
                },
            }
            with self.assertRaises(ValueError):
                installer.apply_install_mapping(bad_entry_mem, src_root, bot_home, dry_run=False)
            self.assertEqual((bot_home / "MEMORY.md").read_text(encoding="utf-8"), "# Keep me\n")

            # 2. Mapping destination escaping via ..
            bad_entry_trav = {
                "repo": "owner/repo",
                "installMapping": {
                    "mode": "generic",
                    "copyFiles": [{"src": "evil.txt", "dst": "skills/../SOUL.md"}],
                },
            }
            with self.assertRaises(ValueError):
                installer.apply_install_mapping(bad_entry_trav, src_root, bot_home, dry_run=False)
            self.assertEqual((bot_home / "SOUL.md").read_text(encoding="utf-8"), "# Keep soul\n")

            # 3. Patch targeting SOUL.md outside skills/
            bad_patch_soul = {
                "repo": "owner/repo",
                "installMapping": {
                    "mode": "generic",
                    "skillsDir": "skills",
                    "patches": [
                        {
                            "type": "injectAfterHeading",
                            "target": "SOUL.md",
                            "heading": "# Keep soul",
                            "content": "injected",
                        }
                    ],
                },
            }
            with self.assertRaises(ValueError):
                installer.apply_install_mapping(bad_patch_soul, src_root, bot_home, dry_run=False)

            # 4. Patch targeting a pre-existing file inside skills/ NOT installed by this upstream run
            bad_patch_uninstalled = {
                "repo": "owner/repo",
                "installMapping": {
                    "mode": "generic",
                    "skillsDir": "skills",
                    "patches": [
                        {
                            "type": "injectAfterHeading",
                            "target": "skills/preexisting/SKILL.md",
                            "heading": "# Preexisting",
                            "content": "injected",
                        }
                    ],
                },
            }
            with self.assertRaises(RuntimeError):
                installer.apply_install_mapping(bad_patch_uninstalled, src_root, bot_home, dry_run=False)
            self.assertEqual(preexisting.read_text(encoding="utf-8"), "# Preexisting\n")

    def test_pstack_layout_patches_and_sparse_fallback(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            tar_path = tmp_path / "plugins.tar.gz"
            _make_tar_gz(
                tar_path,
                {
                    "pstack/LICENSE": "MIT License\nCopyright (c) 2026 Lauren Tan\n",
                    "pstack/agents/comment-sicko.md": "# Comment Sicko\n",
                    "pstack/skills/poteto-mode/SKILL.md": "---\nname: poteto-mode\n---\n# Poteto mode\n\nBody.\n",
                    "pstack/skills/interrogate/SKILL.md": "---\nname: interrogate\n---\n# Interrogate\n\nBody.\n",
                    "pstack/skills/no-comments/SKILL.md": "---\nname: no-comments\n---\n# No comments\n\nBody.\n",
                    "pstack/skills/unslop/SKILL.md": (
                        "---\nname: unslop\ndescription: original desc\n---\n# Unslop\n"
                    ),
                    "pstack/skills/principle-prove-it-works/SKILL.md": "# Principle\n",
                    "pstack/skills/arena/SKILL.md": "# Arena\n",
                },
            )

            def fake_tarball_fetcher(_repo: str, _sha: str, dest: Path) -> Path:
                return installer.safe_extract_tarball(tar_path, dest / "extracted")

            upstream_entry = json.loads((REPO_ROOT / "bots" / "poteto" / "upstream.json").read_text(encoding="utf-8"))[0]
            with mock.patch("shutil.which", return_value=None):
                fetched = installer.fetch_upstream_source(
                    upstream_entry,
                    tmp_path / "work",
                    tarball_fetcher=fake_tarball_fetcher,
                )
            self.assertTrue((fetched / "LICENSE").is_file())

            bot_home = tmp_path / "poteto-bot"
            res = installer.install_bot(
                "poteto",
                bot_home,
                repo_root=REPO_ROOT,
                skip_upstream=False,
                upstream_fetcher=lambda _entry, _work: fetched,
            )
            self.assertEqual(res["upstream"][0]["status"], "installed")
            self.assertEqual(res["upstream"][0]["patches"], 4)

            self.assertIn(
                "## Orca Runtime Adapter",
                (bot_home / "skills" / "poteto-mode" / "SKILL.md").read_text(encoding="utf-8"),
            )
            self.assertIn(
                "> **Orca note**",
                (bot_home / "skills" / "interrogate" / "SKILL.md").read_text(encoding="utf-8"),
            )
            self.assertIn(
                "> **Orca note**",
                (bot_home / "skills" / "no-comments" / "SKILL.md").read_text(encoding="utf-8"),
            )
            unslop_text = (bot_home / "skills" / "pstack-unslop" / "SKILL.md").read_text(encoding="utf-8")
            self.assertIn("name: pstack-unslop", unslop_text)
            self.assertTrue(
                (bot_home / "skills" / "poteto-mode" / "principles" / "principle-prove-it-works" / "SKILL.md").is_file()
            )
            self.assertTrue((bot_home / "skills" / "poteto-mode" / "bundle" / "arena" / "SKILL.md").is_file())
            self.assertTrue((bot_home / "skills" / "no-comments" / "comment-sicko.md").is_file())
            self.assertTrue((bot_home / "skills" / "poteto-mode" / "LICENSE").is_file())
            self.assertTrue((bot_home / "skills" / "pstack" / "SKILL.md").is_file())

    def test_orca_starter_templates_replaced_cleanly_on_first_install(self) -> None:
        starter_soul = (
            "# mattpocockuk\n\n"
            "Describe mattpocockuk here: what it is for, how it talks, and what it must never do.\n"
        )
        starter_memory = (
            "# Memory\n\n"
            "One line per fact, newest first. Longer notes go in memory/<topic>.md.\n"
        )
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            repo_copy = tmp_path / "repo"
            shutil.copytree(REPO_ROOT, repo_copy, ignore=shutil.ignore_patterns(".git", "__pycache__"))

            # 1. Fresh Orca bot with untouched starter SOUL.md and MEMORY.md installs cleanly without force flag
            bot_home = tmp_path / "orca-fresh"
            bot_home.mkdir()
            (bot_home / "SOUL.md").write_text(starter_soul, encoding="utf-8")
            (bot_home / "MEMORY.md").write_text(starter_memory, encoding="utf-8")
            (bot_home / "bot.json").write_text('{"id":"orca-id"}\n', encoding="utf-8")
            (bot_home / "AGENTS.md").write_text("# mattpocockuk\n", encoding="utf-8")
            (bot_home / "CLAUDE.md").write_text("@AGENTS.md\n", encoding="utf-8")

            dry = installer.install_bot(
                "mattpocockuk", bot_home, repo_root=repo_copy, dry_run=True, skip_upstream=True
            )
            self.assertEqual(dry["soulStatus"], "replaced-starter")
            self.assertEqual(dry["memoryStatus"], "seeded-over-starter")
            self.assertEqual((bot_home / "SOUL.md").read_text(encoding="utf-8"), starter_soul)
            self.assertEqual((bot_home / "MEMORY.md").read_text(encoding="utf-8"), starter_memory)

            res = installer.install_bot(
                "mattpocockuk", bot_home, repo_root=repo_copy, skip_upstream=True
            )
            self.assertEqual(res["soulStatus"], "replaced-starter")
            self.assertEqual(res["memoryStatus"], "seeded-over-starter")
            self.assertFalse(res["soulUpstreamWritten"])
            self.assertEqual(
                (bot_home / "SOUL.md").read_bytes(),
                (repo_copy / "bots" / "mattpocockuk" / "SOUL.md").read_bytes(),
            )
            self.assertEqual(
                (bot_home / "MEMORY.md").read_bytes(),
                (repo_copy / "bots" / "mattpocockuk" / "MEMORY.seed.md").read_bytes(),
            )
            self.assertEqual((bot_home / "bot.json").read_text(encoding="utf-8"), '{"id":"orca-id"}\n')
            self.assertEqual((bot_home / "AGENTS.md").read_text(encoding="utf-8"), "# mattpocockuk\n")
            self.assertEqual((bot_home / "CLAUDE.md").read_text(encoding="utf-8"), "@AGENTS.md\n")

            # Subsequent upstream SOUL.md update upgrades cleanly because soulSha256 was recorded
            bp_soul = repo_copy / "bots" / "mattpocockuk" / "SOUL.md"
            v2_soul = bp_soul.read_text(encoding="utf-8") + "\n<!-- v2 -->\n"
            bp_soul.write_text(v2_soul, encoding="utf-8")
            (bot_home / "MEMORY.md").write_text(starter_memory, encoding="utf-8")
            res_upgrade = installer.install_bot(
                "mattpocockuk", bot_home, repo_root=repo_copy, skip_upstream=True
            )
            self.assertEqual(res_upgrade["soulStatus"], "updated")
            self.assertEqual(res_upgrade["memoryStatus"], "preserved")
            self.assertEqual((bot_home / "MEMORY.md").read_text(encoding="utf-8"), starter_memory)

            # 2. Even one extra line in starter SOUL.md must still be protected as manual edits
            edited_soul_home = tmp_path / "edited-soul"
            edited_soul_home.mkdir()
            (edited_soul_home / "SOUL.md").write_text(starter_soul + "\nCustom note.\n", encoding="utf-8")
            with self.assertRaises(RuntimeError):
                installer.install_bot("mattpocockuk", edited_soul_home, repo_root=repo_copy, skip_upstream=True)

            # 3. Custom line in MEMORY.md with starter SOUL.md replaces SOUL.md but preserves MEMORY.md
            edited_mem_home = tmp_path / "edited-mem"
            edited_mem_home.mkdir()
            custom_mem = starter_memory + "\n- 2026-12-18: User fact\n"
            (edited_mem_home / "SOUL.md").write_text(starter_soul, encoding="utf-8")
            (edited_mem_home / "MEMORY.md").write_text(custom_mem, encoding="utf-8")
            res_mem = installer.install_bot(
                "mattpocockuk", edited_mem_home, repo_root=repo_copy, skip_upstream=True
            )
            self.assertEqual(res_mem["soulStatus"], "replaced-starter")
            self.assertEqual(res_mem["memoryStatus"], "preserved")
            self.assertEqual((edited_mem_home / "MEMORY.md").read_text(encoding="utf-8"), custom_mem)


if __name__ == "__main__":
    unittest.main()
