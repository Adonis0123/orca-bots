from __future__ import annotations

import sys

sys.dont_write_bytecode = True

import json
import os
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import check_hygiene as hygiene  # noqa: E402


class TestHygieneGate(unittest.TestCase):
    def _clone_repo(self, tmp_path: Path) -> Path:
        copy = tmp_path / "repo"
        shutil.copytree(REPO_ROOT, copy, ignore=shutil.ignore_patterns(".git", "__pycache__"))
        return copy

    def test_clean_repo_passes_all_checks(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo_copy = self._clone_repo(Path(tmp))
            ok, results = hygiene.run_all_checks(repo_copy, skip_e2e=False)
            self.assertTrue(ok, f"Clean repo unexpectedly failed: {results}")

    def test_catches_host_paths_local_ports_and_coding_workspace(self) -> None:
        samples = [
            "/Users/" + "alice/secret",  # hygiene-test-fixture
            "/home/" + "bob/secret",  # hygiene-test-fixture
            "~/coding/" + "private-repo",  # hygiene-test-fixture
            "http://panel.localhost:" + "9999/",  # hygiene-test-fixture
            "com.someone.job." + "daily-sync",  # hygiene-test-fixture
        ]
        for sample in samples:
            with self.subTest(sample=sample[:20]):
                with tempfile.TemporaryDirectory() as tmp:
                    repo_copy = self._clone_repo(Path(tmp))
                    target = repo_copy / "bots" / "poteto" / "memory" / "public-facts.md"
                    target.write_text(target.read_text(encoding="utf-8") + f"\n- {sample}\n", encoding="utf-8")
                    ok, _ = hygiene.run_all_checks(repo_copy, skip_e2e=True)
                    self.assertFalse(ok)

    def test_catches_em_dash_in_mattpocockuk(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo_copy = self._clone_repo(Path(tmp))
            target = repo_copy / "bots" / "mattpocockuk" / "SOUL.md"
            target.write_text(
                target.read_text(encoding="utf-8") + "\nBad em-dash \u2014 here.\n",
                encoding="utf-8",
            )
            ok, _ = hygiene.run_all_checks(repo_copy, skip_e2e=True)
            self.assertFalse(ok)

    def test_catches_expanded_secrets_emails_and_url_credentials(self) -> None:
        secret_samples = [
            "Authorization: Bearer " + "tok_live_12345",  # hygiene-test-fixture
            "OpenAI key: " + "sk-" + "proj-" + ("a" * 24),  # hygiene-test-fixture
            "Anthropic key: " + "sk-" + "ant-" + ("b" * 24),  # hygiene-test-fixture
            "Stripe sk: " + "sk_" + "live_" + ("f" * 24),  # hygiene-test-fixture
            "Stripe rk: " + "rk_" + "live_" + ("g" * 24),  # hygiene-test-fixture
            "GitHub ghp: " + "ghp" + "_" + ("c" * 36),  # hygiene-test-fixture
            "GitHub gho: " + "gho" + "_" + ("d" * 36),  # hygiene-test-fixture
            "GitHub pat: " + "github_" + "pat_" + ("e" * 28),  # hygiene-test-fixture
            "Corp email: " + "eng@" + "company-internal.io",  # hygiene-test-fixture
            "Comma email: " + "a,john@" + "corp.com",  # hygiene-test-fixture
            "Personal email: " + "person@" + "gmail.com",  # hygiene-test-fixture
            "Cred URL: https://" + "alice:hunter2@api.example.com/hook",  # hygiene-test-fixture
            "MySQL URL: mysql://" + "root:pw123@db.example.com/app",  # hygiene-test-fixture
            "AMQP URL: amqp://" + "guest:pw123@mq.example.com/",  # hygiene-test-fixture
            "SMTP URL: smtp://" + "mailer:pw123@smtp.example.com/",  # hygiene-test-fixture
            "Query token: https://api.example.com/v1?" + "secret=xyz123",  # hygiene-test-fixture
            "AWS sig: https://s3.example.com/obj?" + "X-Amz-Signature=deadbeef",  # hygiene-test-fixture
            "AWS cred: https://s3.example.com/obj?" + "X-Amz-Credential=abc123",  # hygiene-test-fixture
        ]
        for sample in secret_samples:
            with self.subTest(sample=sample[:24]):
                with tempfile.TemporaryDirectory() as tmp:
                    repo_copy = self._clone_repo(Path(tmp))
                    target = repo_copy / "bots" / "poteto" / "INSTALL.md"
                    target.write_text(target.read_text(encoding="utf-8") + "\n" + sample + "\n", encoding="utf-8")
                    ok, _ = hygiene.run_all_checks(repo_copy, skip_e2e=True)
                    self.assertFalse(ok, f"Expected failure for {sample[:24]}")

        # Verify placeholder and GitHub noreply emails remain allowed
        with tempfile.TemporaryDirectory() as tmp:
            repo_copy = self._clone_repo(Path(tmp))
            target = repo_copy / "bots" / "poteto" / "INSTALL.md"
            target.write_text(
                target.read_text(encoding="utf-8")
                + "\nExample contact: dev@example.com or 12345+dev@users.noreply.github.com\n",
                encoding="utf-8",
            )
            ok, results = hygiene.run_all_checks(repo_copy, skip_e2e=True)
            self.assertTrue(ok, f"Placeholder emails should be allowed: {results}")

        # Verify tools.json query secret is caught
        with tempfile.TemporaryDirectory() as tmp:
            repo_copy = self._clone_repo(Path(tmp))
            tools = repo_copy / "bots" / "poteto" / "tools.json"
            data = json.loads(tools.read_text(encoding="utf-8"))
            data["mcpHttp"] = [
                {"name": "bad", "url": "https://api.example.com/mcp?" + "api_key=secret123"}  # hygiene-test-fixture
            ]
            tools.write_text(json.dumps(data), encoding="utf-8")
            ok, _ = hygiene.run_all_checks(repo_copy, skip_e2e=True)
            self.assertFalse(ok)

    def test_extra_deny_file_flag_and_env_var(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            repo_copy = self._clone_repo(tmp_path)
            target = repo_copy / "bots" / "poteto" / "INSTALL.md"
            target.write_text(
                target.read_text(encoding="utf-8") + "\nPrivate codename: project-phoenix-99\n",
                encoding="utf-8",
            )
            deny_file = tmp_path / "private-deny.txt"
            deny_file.write_text("project-phoenix-99\n", encoding="utf-8")

            ok_flag, _ = hygiene.run_all_checks(repo_copy, skip_e2e=True, extra_deny_file=deny_file)
            self.assertFalse(ok_flag)

            with mock.patch.dict(os.environ, {"ORCA_BOTS_EXTRA_DENY_FILE": str(deny_file)}):
                ok_env, _ = hygiene.run_all_checks(repo_copy, skip_e2e=True)
            self.assertFalse(ok_env)

    def test_no_whole_file_exemption_for_scripts(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo_copy = self._clone_repo(Path(tmp))
            script = repo_copy / "scripts" / "install.py"
            script.write_text(
                script.read_text(encoding="utf-8") + "\n# accidental leak ~/docs/" + "private\n",  # hygiene-test-fixture
                encoding="utf-8",
            )
            ok, _ = hygiene.run_all_checks(repo_copy, skip_e2e=True)
            self.assertFalse(ok)

    def test_catches_case_folded_forbidden_files_symlinks_and_binaries(self) -> None:
        forbidden_cases = [
            ("bots/mattpocockuk/MEMORY.md", b"# should not exist\n"),
            ("bots/mattpocockuk/memory.md", b"# lowercase bypass\n"),
            ("bots/poteto/Bot.JSON", b"{}\n"),
            ("bots/poteto/agents.md", b"# lowercase agents\n"),
            ("bots/poteto/memory/Corrections.MD", b"# mixed case corrections\n"),
            ("bots/poteto/skills/__pycache__/bad.pyc", b"\x00\x01"),
            ("bots/poteto/avatar.png", b"\x89PNG\r\n\x1a\n"),
        ]
        for rel, payload in forbidden_cases:
            with self.subTest(rel=rel):
                with tempfile.TemporaryDirectory() as tmp:
                    repo_copy = self._clone_repo(Path(tmp))
                    p = repo_copy / rel
                    p.parent.mkdir(parents=True, exist_ok=True)
                    p.write_bytes(payload)
                    ok, _ = hygiene.run_all_checks(repo_copy, skip_e2e=True)
                    self.assertFalse(ok, f"Expected hygiene failure for {rel}")

        # Symlink inside public repository must be rejected
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            repo_copy = self._clone_repo(tmp_path)
            outside = tmp_path / "outside.md"
            outside.write_text("# outside\n", encoding="utf-8")
            (repo_copy / "bots" / "poteto" / "memory" / "sym.md").symlink_to(outside)
            ok, _ = hygiene.run_all_checks(repo_copy, skip_e2e=True)
            self.assertFalse(ok)

    def test_catches_invalid_upstream_sha_mapping_escape_and_absolute_cli(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo_copy = self._clone_repo(Path(tmp))
            up_path = repo_copy / "bots" / "mattpocockuk" / "upstream.json"
            data = json.loads(up_path.read_text(encoding="utf-8"))
            data[0]["sha"] = "61703f8f"
            up_path.write_text(json.dumps(data), encoding="utf-8")
            ok, _ = hygiene.run_all_checks(repo_copy, skip_e2e=True)
            self.assertFalse(ok)

        # upstream.json extraFiles targeting MEMORY.md outside skills/
        with tempfile.TemporaryDirectory() as tmp:
            repo_copy = self._clone_repo(Path(tmp))
            up_path = repo_copy / "bots" / "mattpocockuk" / "upstream.json"
            data = json.loads(up_path.read_text(encoding="utf-8"))
            data[0]["installMapping"]["extraFiles"].append({"src": "README.md", "dst": "MEMORY.md"})
            up_path.write_text(json.dumps(data), encoding="utf-8")
            ok, _ = hygiene.run_all_checks(repo_copy, skip_e2e=True)
            self.assertFalse(ok)

        # upstream.json patch targeting SOUL.md outside skills/
        with tempfile.TemporaryDirectory() as tmp:
            repo_copy = self._clone_repo(Path(tmp))
            up_path = repo_copy / "bots" / "poteto" / "upstream.json"
            data = json.loads(up_path.read_text(encoding="utf-8"))
            data[0]["installMapping"]["patches"].append(
                {"type": "injectAfterHeading", "target": "SOUL.md", "heading": "# poteto", "content": "x"}
            )
            up_path.write_text(json.dumps(data), encoding="utf-8")
            ok, _ = hygiene.run_all_checks(repo_copy, skip_e2e=True)
            self.assertFalse(ok)

        with tempfile.TemporaryDirectory() as tmp:
            repo_copy = self._clone_repo(Path(tmp))
            idx_path = repo_copy / "bots-index.json"
            idx_data = json.loads(idx_path.read_text(encoding="utf-8"))
            idx_data["bots"][0]["slug"] = "mattpocockuk\n"
            idx_path.write_text(json.dumps(idx_data), encoding="utf-8")
            ok, _ = hygiene.run_all_checks(repo_copy, skip_e2e=True)
            self.assertFalse(ok)

        with tempfile.TemporaryDirectory() as tmp:
            repo_copy = self._clone_repo(Path(tmp))
            tools_path = repo_copy / "bots" / "mattpocockuk" / "tools.json"
            data = json.loads(tools_path.read_text(encoding="utf-8"))
            data["cliHints"][0]["command"] = "/usr/bin/git"
            tools_path.write_text(json.dumps(data), encoding="utf-8")
            ok, _ = hygiene.run_all_checks(repo_copy, skip_e2e=True)
            self.assertFalse(ok)

    def test_catches_memory_seed_duplicating_public_facts_and_exceeding_line_budget(self) -> None:
        # 1. Exact duplicate of a memory/public-facts.md bullet in MEMORY.seed.md fails hygiene
        with tempfile.TemporaryDirectory() as tmp:
            repo_copy = self._clone_repo(Path(tmp))
            facts_path = repo_copy / "bots" / "mattpocockuk" / "memory" / "public-facts.md"
            first_bullet = next(
                line for line in facts_path.read_text(encoding="utf-8").splitlines() if line.startswith("- ")
            )
            seed_path = repo_copy / "bots" / "mattpocockuk" / "MEMORY.seed.md"
            seed_path.write_text(seed_path.read_text(encoding="utf-8") + "\n" + first_bullet + "\n", encoding="utf-8")
            ok, results = hygiene.run_all_checks(repo_copy, skip_e2e=True)
            self.assertFalse(ok)
            struct_errs = dict(results)["3. Structure & schema validation"]
            self.assertTrue(any("duplicates memory/public-facts.md" in e for e in struct_errs), struct_errs)

        # 2. Re-dated / lightly paraphrased duplicate of a public-facts.md bullet fails via bigram containment
        with tempfile.TemporaryDirectory() as tmp:
            repo_copy = self._clone_repo(Path(tmp))
            facts_path = repo_copy / "bots" / "poteto" / "memory" / "public-facts.md"
            first_bullet = next(
                line for line in facts_path.read_text(encoding="utf-8").splitlines() if line.startswith("- ")
            )
            reworded = "- 2026-12-27 " + first_bullet[2:].split(" ", 1)[-1]
            seed_path = repo_copy / "bots" / "poteto" / "MEMORY.seed.md"
            seed_path.write_text(seed_path.read_text(encoding="utf-8") + "\n" + reworded + "\n", encoding="utf-8")
            ok, results = hygiene.run_all_checks(repo_copy, skip_e2e=True)
            self.assertFalse(ok)
            struct_errs = dict(results)["3. Structure & schema validation"]
            self.assertTrue(any("duplicates memory/public-facts.md" in e for e in struct_errs), struct_errs)

        # 3. Pointer-only line cap (> 15 lines) in MEMORY.seed.md fails hygiene
        with tempfile.TemporaryDirectory() as tmp:
            repo_copy = self._clone_repo(Path(tmp))
            seed_path = repo_copy / "bots" / "deepnight" / "MEMORY.seed.md"
            filler = "\n".join(f"- 2026-12-27 [scope: global] Unique calibration item number {i}." for i in range(14))
            seed_path.write_text(seed_path.read_text(encoding="utf-8") + "\n" + filler + "\n", encoding="utf-8")
            ok, results = hygiene.run_all_checks(repo_copy, skip_e2e=True)
            self.assertFalse(ok)
            struct_errs = dict(results)["3. Structure & schema validation"]
            self.assertTrue(any("exceeding pointer-only max" in e for e in struct_errs), struct_errs)

        # 4. Direct helper catches MEMORY.md duplicating public-facts.md while allowing clean scoped calibration
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            facts = tmp_dir / "public-facts.md"
            facts.write_text(
                "# Public Facts\n\n- 2026-12-20 Shipped sandcastle v1.4 with container worktree lock and fast rollback.\n",
                encoding="utf-8",
            )
            clean_mem = tmp_dir / "MEMORY.md"
            clean_mem.write_text(
                "# Memory\n\n- Dated public facts live in `memory/public-facts.md`.\n"
                "- 2026-12-27 [scope: domain] Prefer concise Chinese summaries.\n",
                encoding="utf-8",
            )
            self.assertEqual(hygiene.check_memory_vs_public_facts(clean_mem, facts), [])

            dup_mem = tmp_dir / "MEMORY.dup.md"
            dup_mem.write_text(
                clean_mem.read_text(encoding="utf-8")
                + "- 2026-12-20 Shipped sandcastle v1.4 with container worktree lock and fast rollback.\n",
                encoding="utf-8",
            )
            errs = hygiene.check_memory_vs_public_facts(dup_mem, facts)
            self.assertTrue(any("duplicates memory/public-facts.md" in e for e in errs), errs)

        # 5. Regression (#13): [scope: ...]-prefixed copies (short exact AND slightly extended) are caught
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            facts = tmp_dir / "public-facts.md"
            facts.write_text(
                "# Public Facts\n\n"
                "- 2026-12-20 Shipped sandcastle v1.4 with container worktree lock and fast rollback.\n"
                "- 2026-12-18 Based in Orange County, CA.\n",
                encoding="utf-8",
            )

            # Extended copy with [scope: ...] prefix and extra trailing commentary
            extended_mem = tmp_dir / "MEMORY.extended.md"
            extended_mem.write_text(
                "# Memory\n\n"
                "- Dated public facts live in `memory/public-facts.md`.\n"
                "- 2026-12-27 [scope: game-dev] Shipped sandcastle v1.4 with container worktree lock and fast rollback "
                "(noted for reference whenever reviewing sandbox proposals).\n",
                encoding="utf-8",
            )
            ext_errs = hygiene.check_memory_vs_public_facts(extended_mem, facts)
            self.assertTrue(any("duplicates memory/public-facts.md:3" in e for e in ext_errs), ext_errs)

            # Short exact bullet (< 6 tokens) prefixed with [scope: bio]
            short_scoped_mem = tmp_dir / "MEMORY.short.md"
            short_scoped_mem.write_text(
                "# Memory\n\n"
                "- Dated public facts live in `memory/public-facts.md`.\n"
                "- [scope: bio] 2026-12-18 Based in Orange County, CA.\n",
                encoding="utf-8",
            )
            short_errs = hygiene.check_memory_vs_public_facts(short_scoped_mem, facts)
            self.assertTrue(any("duplicates memory/public-facts.md:4" in e and "exact match" in e for e in short_errs), short_errs)


if __name__ == "__main__":
    unittest.main()
