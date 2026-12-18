from __future__ import annotations

import sys

sys.dont_write_bytecode = True

import json
import os
import shutil
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import export_public as exporter  # noqa: E402


class TestExportPublic(unittest.TestCase):
    def _setup_fixture(self, tmp_path: Path) -> tuple[Path, Path]:
        repo_copy = tmp_path / "repo"
        shutil.copytree(REPO_ROOT, repo_copy, ignore=shutil.ignore_patterns(".git", "__pycache__"))
        bot_home = tmp_path / "local-bot"
        (bot_home / "memory" / "journal").mkdir(parents=True, exist_ok=True)
        (bot_home / "skills" / "matt-skills-pack").mkdir(parents=True, exist_ok=True)
        (bot_home / "skills" / "ask-matt").mkdir(parents=True, exist_ok=True)
        (bot_home / "skills" / "pstack" / "__pycache__").mkdir(parents=True, exist_ok=True)

        bp = repo_copy / "bots" / "mattpocockuk"
        shutil.copyfile(bp / "SOUL.md", bot_home / "SOUL.md")
        for name in ("public-facts.md", "casebook.md", "voice.md", "genealogy-timeline.md"):
            shutil.copyfile(bp / "memory" / name, bot_home / "memory" / name)
        shutil.copyfile(
            bp / "skills" / "matt-skills-pack" / "SKILL.md",
            bot_home / "skills" / "matt-skills-pack" / "SKILL.md",
        )

        # Populate private / denied files that must NEVER be exported
        (bot_home / "bot.json").write_text('{"secret": true}\n', encoding="utf-8")
        (bot_home / "AGENTS.md").write_text("# Private local agents\n", encoding="utf-8")
        (bot_home / "CLAUDE.md").write_text("# Private local claude\n", encoding="utf-8")
        (bot_home / "MEMORY.md").write_text("# Private owner memory\n", encoding="utf-8")
        (bot_home / "avatar.png").write_bytes(b"\x89PNG\r\n\x1a\n")
        (bot_home / "memory" / "corrections.md").write_text("# Private corrections\n", encoding="utf-8")
        (bot_home / "memory" / "persona-sources.json").write_text("{}\n", encoding="utf-8")
        (bot_home / "memory" / "persona-upstream.json").write_text("{}\n", encoding="utf-8")
        (bot_home / "memory" / "matt-skills-sync-log.md").write_text("- log\n", encoding="utf-8")
        (bot_home / "memory" / "imported-notes.md").write_text("# Private import\n", encoding="utf-8")
        (bot_home / "memory" / "journal" / "2026-12.md").write_text("# Journal\n", encoding="utf-8")
        (bot_home / "skills" / "ask-matt" / "SKILL.md").write_text("# Upstream skill\n", encoding="utf-8")
        (bot_home / "skills" / "pstack" / "__pycache__" / "x.pyc").write_bytes(b"\x00\x01")
        return repo_copy, bot_home

    def test_explicit_whitelist_ignores_untracked_memory_notes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo_copy, bot_home = self._setup_fixture(Path(tmp))
            bp = repo_copy / "bots" / "mattpocockuk"

            # Even if an untracked memory/notes.md exists on disk in repo & bot_home,
            # explicit whitelist must NOT auto-discover or sync it.
            (bp / "memory" / "notes.md").write_text("# Stale untracked note\n", encoding="utf-8")
            (bot_home / "memory" / "notes.md").write_text("# Private updated note\n", encoding="utf-8")

            res = exporter.export_public("mattpocockuk", bot_home, repo_copy)
            self.assertEqual(res["changed"], [])
            self.assertEqual((bp / "memory" / "notes.md").read_text(encoding="utf-8"), "# Stale untracked note\n")

    def test_whitelist_export_and_idempotency(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo_copy, bot_home = self._setup_fixture(Path(tmp))
            bp = repo_copy / "bots" / "mattpocockuk"

            soul_mtime_before = os.stat(bp / "SOUL.md").st_mtime_ns
            res0 = exporter.export_public("mattpocockuk", bot_home, repo_copy)
            self.assertEqual(res0["changed"], [])
            self.assertEqual(os.stat(bp / "SOUL.md").st_mtime_ns, soul_mtime_before)

            new_facts = (bot_home / "memory" / "public-facts.md").read_text(encoding="utf-8") + (
                "- 2026-12-19 New verified public release.\n"
            )
            (bot_home / "memory" / "public-facts.md").write_text(new_facts, encoding="utf-8")
            new_sha = "a" * 40
            (bot_home / "skills" / "matt-skills-pack" / "upstream.json").write_text(
                json.dumps(
                    {
                        "repo": "mattpocock/skills",
                        "branch": "main",
                        "commit": new_sha,
                        "version": "1.3.3",
                        "syncedAt": "2026-12-19T10:00:00+00:00",
                    }
                ),
                encoding="utf-8",
            )

            res1 = exporter.export_public("mattpocockuk", bot_home, repo_copy)
            self.assertIn("updated: memory/public-facts.md", res1["changed"])
            self.assertIn("updated: upstream.json", res1["changed"])

            exported_up = json.loads((bp / "upstream.json").read_text(encoding="utf-8"))
            self.assertEqual(exported_up[0]["sha"], new_sha)
            self.assertEqual(exported_up[0]["version"], "1.3.3")
            self.assertNotIn("syncedAt", exported_up[0])

            for forbidden in (
                bp / "bot.json",
                bp / "AGENTS.md",
                bp / "CLAUDE.md",
                bp / "MEMORY.md",
                bp / "avatar.png",
                bp / "memory" / "corrections.md",
                bp / "memory" / "persona-sources.json",
                bp / "memory" / "persona-upstream.json",
                bp / "memory" / "matt-skills-sync-log.md",
                bp / "memory" / "imported-notes.md",
                bp / "memory" / "journal",
                bp / "skills" / "ask-matt",
                bp / "skills" / "pstack",
            ):
                self.assertFalse(forbidden.exists(), f"Forbidden artifact leaked: {forbidden}")

            res2 = exporter.export_public("mattpocockuk", bot_home, repo_copy)
            self.assertEqual(res2["changed"], [])

    def test_case_folded_denylist_blocks_custom_whitelist_bypass(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            repo_copy, bot_home = self._setup_fixture(tmp_path)
            for bad_entry in ("MEMORY.md", "memory.md", "Bot.JSON", "agents.md", "memory/Corrections.MD"):
                with self.subTest(bad_entry=bad_entry):
                    bad_wl = tmp_path / "bad-whitelist.json"
                    bad_wl.write_text(json.dumps({"files": [bad_entry]}), encoding="utf-8")
                    with self.assertRaises(ValueError):
                        exporter.export_public("mattpocockuk", bot_home, repo_copy, whitelist_file=bad_wl)

    def test_rejects_invalid_slug_and_symlink_traversal(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            repo_copy, bot_home = self._setup_fixture(tmp_path)

            for bad_slug in ("../escape", "BadSlug", "a/b", "", "poteto\n", "mattpocockuk\n"):
                with self.subTest(bad_slug=bad_slug):
                    with self.assertRaises(ValueError):
                        exporter.export_public(bad_slug, bot_home, repo_copy)

            # 1. Source file symlink pointing outside bot_home
            outside_secret = tmp_path / "private-secret.md"
            outside_secret.write_text("Top secret text\n", encoding="utf-8")
            facts_path = bot_home / "memory" / "public-facts.md"
            facts_path.unlink()
            facts_path.symlink_to(outside_secret)
            with self.assertRaises(ValueError):
                exporter.export_public("mattpocockuk", bot_home, repo_copy)

            # Restore regular source file, test destination symlink
            facts_path.unlink()
            shutil.copyfile(repo_copy / "bots" / "mattpocockuk" / "memory" / "public-facts.md", facts_path)
            dst_soul = repo_copy / "bots" / "mattpocockuk" / "SOUL.md"
            dst_soul.unlink()
            dst_soul.symlink_to(outside_secret)
            with self.assertRaises(ValueError):
                exporter.export_public("mattpocockuk", bot_home, repo_copy)

    def test_hygiene_gate_blocks_dirty_content_secrets_emails_and_extra_deny(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            repo_copy, bot_home = self._setup_fixture(tmp_path)
            bp = repo_copy / "bots" / "mattpocockuk"
            original_soul = (bp / "SOUL.md").read_bytes()

            bad_samples = [
                "Leaked host path: /Users/" + "alice/private",  # hygiene-test-fixture
                "Local ops (sync): private job",  # hygiene-test-fixture
                "Auth header: Bearer " + "tok_test_value_123",  # hygiene-test-fixture
                "Project key: " + "sk-" + "proj-" + ("a" * 24),  # hygiene-test-fixture
                "Anthropic key: " + "sk-" + "ant-" + ("b" * 24),  # hygiene-test-fixture
                "GitHub token: " + "ghp" + "_" + ("c" * 36),  # hygiene-test-fixture
                "Corporate contact: " + "alice@" + "acme-corp.io",  # hygiene-test-fixture
                "Creds URL: https://" + "user:pass@api.example.com/v1",  # hygiene-test-fixture
                "Query secret: https://api.example.com/v1?" + "token=abc123",  # hygiene-test-fixture
                "Forbidden em dash \u2014 for mattpocockuk",  # hygiene-test-fixture
            ]
            for sample in bad_samples:
                with self.subTest(sample=sample[:28]):
                    (bot_home / "SOUL.md").write_text(
                        original_soul.decode("utf-8") + "\n" + sample + "\n",
                        encoding="utf-8",
                    )
                    with self.assertRaises(RuntimeError):
                        exporter.export_public("mattpocockuk", bot_home, repo_copy)
                    self.assertEqual((bp / "SOUL.md").read_bytes(), original_soul)

            # Verify --extra-deny-file blocks custom maintainer patterns
            extra_deny = tmp_path / "extra-deny.txt"
            extra_deny.write_text("# maintainer custom deny\ncustom-private-marker\n", encoding="utf-8")
            (bot_home / "SOUL.md").write_text(
                original_soul.decode("utf-8") + "\nContains custom-private-marker here.\n",
                encoding="utf-8",
            )
            with self.assertRaises(RuntimeError):
                exporter.export_public("mattpocockuk", bot_home, repo_copy, extra_deny_file=extra_deny)
            self.assertEqual((bp / "SOUL.md").read_bytes(), original_soul)


if __name__ == "__main__":
    unittest.main()
