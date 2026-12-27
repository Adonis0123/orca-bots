#!/usr/bin/env python3
"""Deterministic repository hygiene gate for orca-bots (Python 3.9+ stdlib only).

Runs 4 hard checks and exits non-zero on any failure:
  1. Forbidden files, symlinks & binaries check (case-folded runtime files, bytecode, sync logs, images).
  2. Sensitive strings, paths, secrets, emails, URL credentials & typography scan
     (zero whole-file exemption; optional --extra-deny-file / ORCA_BOTS_EXTRA_DENY_FILE).
  3. Structure & schema validation (bots-index.json, upstream.json 40-char SHA + mapping/patch path safety,
     tools.json, export-whitelist.json, required files).
  4. End-to-end mktemp -d install & safe-upgrade verification via scripts/install.py --skip-upstream.
"""

from __future__ import annotations

import sys

sys.dont_write_bytecode = True

import argparse
import fnmatch
import json
import re
import subprocess
import tempfile
import urllib.parse
from pathlib import Path
from typing import Any

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from hygiene_rules import (  # noqa: E402
    DENIED_BASENAMES_LOWER,
    DENIED_BINARY_EXTS_LOWER,
    DENIED_GLOBS_LOWER,
    REPO_RE,
    SENSITIVE_QUERY_KEYS_LOWER,
    SHA_RE,
    SLUG_RE,
    is_denied_relpath,
    load_extra_deny_patterns,
    scan_text_lines,
    validate_upstream_mapping_static,
)

VALID_CATEGORIES = {"engineering", "design", "founders"}
VALID_FETCH_MODES = {"tarball", "sparse-checkout"}
MEMORY_MAX_LINES = 15
MEMORY_DUP_CONTAINMENT = 0.75

BULLET_LINE_RE = re.compile(r"^\s*[-*]\s+(.+?)\s*$")
LEADING_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}\s+")
LEADING_SCOPE_RE = re.compile(r"^\[scope:[^\]]*\]\s*", re.IGNORECASE)
LEADING_TAG_RE = re.compile(r"^【[^】]+】\s*")
WORD_TOKEN_RE = re.compile(r"[a-z0-9]{3,}")
CJK_RUN_RE = re.compile(r"[\u4e00-\u9fff]+")
EN_STOPWORDS = {
    "the",
    "and",
    "for",
    "with",
    "that",
    "this",
    "from",
    "are",
    "was",
    "were",
    "will",
    "not",
    "you",
    "your",
    "its",
    "into",
    "has",
    "have",
    "live",
    "read",
}

LOCAL_ONLY_SOURCE_KEYS = {
    "botHome",
    "docsDir",
    "upstreamFile",
    "syncLogFile",
    "baselineFiles",
}


def default_repo_root() -> Path:
    return Path(__file__).resolve().parent.parent


def is_git_repo(repo_root: Path) -> bool:
    return (repo_root / ".git").exists()


def git_tracked_files(repo_root: Path) -> list[str]:
    if not is_git_repo(repo_root):
        return []
    res = subprocess.run(
        ["git", "-C", str(repo_root), "ls-files"],
        capture_output=True,
        text=True,
        timeout=20,
    )
    if res.returncode != 0:
        return []
    return [line.strip() for line in res.stdout.splitlines() if line.strip()]


def check_forbidden_files(repo_root: Path) -> list[str]:
    errors: list[str] = []

    # 1a. Git-tracked bytecode anywhere in repo.
    for rel in git_tracked_files(repo_root):
        parts_lower = [p.lower() for p in Path(rel).parts]
        if "__pycache__" in parts_lower or rel.lower().endswith((".pyc", ".pyo")):
            errors.append(f"tracked bytecode forbidden: {rel}")

    # 1b. Filesystem walk across repository (excluding .git).
    for item in sorted(repo_root.rglob("*")):
        rel = item.relative_to(repo_root)
        if ".git" in rel.parts:
            continue
        rel_posix = rel.as_posix()

        if item.is_symlink():
            errors.append(f"forbidden symlink in public repository: {rel_posix}")
            continue

        if item.is_dir():
            name_lower = item.name.lower()
            if name_lower == "__pycache__":
                if rel_posix != "tests/__pycache__":
                    errors.append(f"forbidden __pycache__ directory: {rel_posix}")
            elif name_lower == "journal" and len(rel.parts) >= 2 and rel.parts[0].lower() == "bots":
                errors.append(f"forbidden local journal directory: {rel_posix}")
            continue

        if not item.is_file():
            continue

        suffix_lower = item.suffix.lower()
        if suffix_lower in (".pyc", ".pyo"):
            if not rel_posix.startswith("tests/__pycache__/"):
                errors.append(f"forbidden Python bytecode file: {rel_posix}")
            continue

        name_lower = item.name.lower()
        if name_lower in DENIED_BASENAMES_LOWER:
            errors.append(f"forbidden file (case-folded): {rel_posix}")
            continue

        for glob_pat in DENIED_GLOBS_LOWER:
            if fnmatch.fnmatchcase(name_lower, glob_pat):
                errors.append(f"forbidden file pattern ({glob_pat}): {rel_posix}")
                break

        if suffix_lower in DENIED_BINARY_EXTS_LOWER:
            errors.append(f"forbidden binary/image asset: {rel_posix}")

    return errors


def check_sensitive_strings(
    repo_root: Path,
    *,
    extra_patterns: list[tuple[str, re.Pattern[str]]] | None = None,
) -> list[str]:
    errors: list[str] = []
    for item in sorted(repo_root.rglob("*")):
        rel = item.relative_to(repo_root)
        if ".git" in rel.parts or "__pycache__" in rel.parts or item.is_symlink() or not item.is_file():
            continue
        if item.suffix.lower() in (".pyc", ".pyo") or item.suffix.lower() in DENIED_BINARY_EXTS_LOWER:
            continue

        rel_posix = rel.as_posix()
        try:
            text = item.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            errors.append(f"non-UTF-8 file found: {rel_posix}")
            continue

        # Never exempt entire files: only honor explicit single-line markers inside scripts/ or tests/.
        allow_pattern_marker = rel_posix == "scripts/hygiene_rules.py"
        allow_fixture_marker = rel.parts[0] == "tests" and item.suffix == ".py"
        bot_slug = rel.parts[1] if len(rel.parts) >= 2 and rel.parts[0] == "bots" else None

        errors.extend(
            scan_text_lines(
                rel_posix,
                text,
                slug=bot_slug,
                extra_patterns=extra_patterns,
                allow_pattern_marker=allow_pattern_marker,
                allow_fixture_marker=allow_fixture_marker,
            )
        )

    return errors


def _validate_tools_json(slug: str, tools_path: Path) -> tuple[list[str], bool]:
    errors: list[str] = []
    if not tools_path.is_file():
        return [f"bots/{slug}/tools.json missing"], False
    try:
        data = json.loads(tools_path.read_text(encoding="utf-8"))
    except Exception as exc:
        return [f"bots/{slug}/tools.json invalid JSON: {exc}"], False

    if not isinstance(data, dict):
        return [f"bots/{slug}/tools.json must be a JSON object"], False
    if data.get("schemaVersion") != 1:
        errors.append(f"bots/{slug}/tools.json schemaVersion must be 1")

    mcp_http = data.get("mcpHttp")
    cli_hints = data.get("cliHints")
    if not isinstance(mcp_http, list):
        errors.append(f"bots/{slug}/tools.json mcpHttp must be a list")
        mcp_http = []
    if not isinstance(cli_hints, list):
        errors.append(f"bots/{slug}/tools.json cliHints must be a list")
        cli_hints = []

    for idx, item in enumerate(mcp_http):
        if not isinstance(item, dict):
            errors.append(f"bots/{slug}/tools.json mcpHttp[{idx}] must be an object")
            continue
        url = str(item.get("url", ""))
        parsed = urllib.parse.urlsplit(url)
        if parsed.scheme.lower() != "https" or not parsed.hostname:
            errors.append(f"bots/{slug}/tools.json mcpHttp[{idx}].url must be a valid https:// URL")
        if parsed.username or parsed.password:
            errors.append(f"bots/{slug}/tools.json mcpHttp[{idx}].url must not embed credentials")
        host_lower = (parsed.hostname or "").lower()
        if host_lower in ("localhost", "127.0.0.1", "0.0.0.0", "::1") or host_lower.endswith(".localhost"):
            errors.append(f"bots/{slug}/tools.json mcpHttp[{idx}].url must not target local host")
        for k, v in urllib.parse.parse_qsl(parsed.query, keep_blank_values=True):
            if k.lower() in SENSITIVE_QUERY_KEYS_LOWER and v.strip():
                errors.append(f"bots/{slug}/tools.json mcpHttp[{idx}].url must not contain query secret {k!r}")
        headers = item.get("headers")
        if isinstance(headers, dict):
            for hk, hv in headers.items():
                if hk.lower() in ("authorization", "x-api-key", "cookie") or "bearer" in str(hv).lower():
                    errors.append(
                        f"bots/{slug}/tools.json mcpHttp[{idx}].headers contains forbidden secret header {hk!r}"
                    )

    for idx, item in enumerate(cli_hints):
        if not isinstance(item, dict):
            errors.append(f"bots/{slug}/tools.json cliHints[{idx}] must be an object")
            continue
        cmd = str(item.get("command", ""))
        if not cmd or any(ch in cmd for ch in ("/", "\\", "~")):
            errors.append(
                f"bots/{slug}/tools.json cliHints[{idx}].command must be a bare executable name without paths: {cmd!r}"
            )

    return errors, bool(mcp_http or cli_hints)


def _validate_upstream_json(slug: str, upstream_path: Path) -> tuple[list[str], int]:
    errors: list[str] = []
    if not upstream_path.is_file():
        return [f"bots/{slug}/upstream.json missing"], 0
    try:
        entries = json.loads(upstream_path.read_text(encoding="utf-8"))
    except Exception as exc:
        return [f"bots/{slug}/upstream.json invalid JSON: {exc}"], 0

    if not isinstance(entries, list):
        return [f"bots/{slug}/upstream.json must be a JSON array"], 0

    for idx, entry in enumerate(entries):
        prefix = f"bots/{slug}/upstream.json[{idx}]"
        if not isinstance(entry, dict):
            errors.append(f"{prefix} must be an object")
            continue
        repo = str(entry.get("repo", ""))
        sha = str(entry.get("sha", ""))
        fetch_mode = str(entry.get("fetchMode", ""))
        if not REPO_RE.fullmatch(repo):
            errors.append(f"{prefix}.repo invalid: {repo!r}")
        if not SHA_RE.fullmatch(sha):
            errors.append(f"{prefix}.sha must be 40 lowercase hex chars: {sha!r}")
        for req_key in ("branch", "version", "license"):
            if not str(entry.get(req_key, "")).strip():
                errors.append(f"{prefix}.{req_key} is required")
        if fetch_mode not in VALID_FETCH_MODES:
            errors.append(f"{prefix}.fetchMode invalid: {fetch_mode!r}")
        subpath = entry.get("subpath", "")
        if not isinstance(subpath, str) or ".." in Path(subpath.replace("\\", "/")).parts or subpath.startswith("/"):
            errors.append(f"{prefix}.subpath invalid: {subpath!r}")
        mapping = entry.get("installMapping")
        if not isinstance(mapping, dict):
            errors.append(f"{prefix}.installMapping must be an object")
        else:
            errors.extend(validate_upstream_mapping_static(f"{prefix}.installMapping", mapping))

    return errors, len(entries)


def _validate_export_whitelist(slug: str, whitelist_path: Path) -> list[str]:
    if not whitelist_path.is_file():
        return []
    errors: list[str] = []
    try:
        data = json.loads(whitelist_path.read_text(encoding="utf-8"))
    except Exception as exc:
        return [f"bots/{slug}/export-whitelist.json invalid JSON: {exc}"]
    if not isinstance(data, dict) or data.get("schemaVersion") != 1 or not isinstance(data.get("files"), list):
        return [f"bots/{slug}/export-whitelist.json must have schemaVersion: 1 and a 'files' list"]
    for idx, rel in enumerate(data["files"]):
        if not isinstance(rel, str) or not rel.strip():
            errors.append(f"bots/{slug}/export-whitelist.json files[{idx}] must be a non-empty string")
            continue
        reason = is_denied_relpath(rel)
        if reason:
            errors.append(f"bots/{slug}/export-whitelist.json files[{idx}] forbidden ({reason}): {rel!r}")
    return errors


def _extract_markdown_bullets(text: str) -> list[tuple[int, str]]:
    bullets: list[tuple[int, str]] = []
    for line_no, raw in enumerate(text.splitlines(), start=1):
        match = BULLET_LINE_RE.match(raw)
        if match:
            bullets.append((line_no, match.group(1).strip()))
    return bullets


def _normalize_fact_bullet(text: str) -> str:
    cleaned = re.sub(r"\s+", " ", text.strip())
    while True:
        updated = LEADING_DATE_RE.sub("", cleaned)
        updated = LEADING_SCOPE_RE.sub("", updated)
        updated = LEADING_TAG_RE.sub("", updated)
        if updated == cleaned:
            break
        cleaned = updated.strip()
    return cleaned.strip().lower()


def _fact_tokens(text: str) -> set[str]:
    """Mixed language tokens: English words (>=3 chars, minus stopwords) + CJK char 2-grams."""
    lowered = text.lower()
    tokens = {w for w in WORD_TOKEN_RE.findall(lowered) if w not in EN_STOPWORDS}
    for run in CJK_RUN_RE.findall(lowered):
        if len(run) >= 2:
            tokens.update(run[i : i + 2] for i in range(len(run) - 1))
    return tokens


def check_memory_vs_public_facts(
    memory_path: Path,
    public_facts_path: Path | None,
    *,
    label: str | None = None,
    max_lines: int = MEMORY_MAX_LINES,
    containment_threshold: float = MEMORY_DUP_CONTAINMENT,
) -> list[str]:
    """Enforce pointer-only MEMORY.md / MEMORY.seed.md line budget and zero public-facts.md duplication."""
    errors: list[str] = []
    display = label or memory_path.as_posix()
    if not memory_path.is_file():
        return errors

    mem_text = memory_path.read_text(encoding="utf-8")
    mem_lines = mem_text.splitlines()
    if len(mem_lines) > max_lines:
        errors.append(
            f"{display} has {len(mem_lines)} lines, exceeding pointer-only max of {max_lines} lines"
        )

    if public_facts_path is None or not public_facts_path.is_file():
        return errors

    facts_text = public_facts_path.read_text(encoding="utf-8")
    fact_entries: list[tuple[int, str, str, set[str]]] = []
    for fact_line_no, fact_raw in _extract_markdown_bullets(facts_text):
        fact_norm = _normalize_fact_bullet(fact_raw)
        fact_entries.append((fact_line_no, fact_raw, fact_norm, _fact_tokens(fact_norm)))

    if not fact_entries:
        return errors

    for mem_line_no, mem_raw in _extract_markdown_bullets(mem_text):
        mem_norm = _normalize_fact_bullet(mem_raw)
        mem_toks = _fact_tokens(mem_norm)
        is_pointer = "memory/public-facts.md" in mem_raw.lower()

        for fact_line_no, fact_raw, fact_norm, fact_toks in fact_entries:
            if mem_raw == fact_raw or (len(mem_norm) >= 12 and mem_norm == fact_norm):
                errors.append(
                    f"{display}:{mem_line_no} duplicates memory/public-facts.md:{fact_line_no} (exact match)"
                )
                break
            if is_pointer:
                continue
            if len(mem_toks) >= 6 and len(fact_toks) >= 6:
                overlap = len(mem_toks & fact_toks) / min(len(mem_toks), len(fact_toks))
                if overlap >= containment_threshold:
                    errors.append(
                        f"{display}:{mem_line_no} duplicates memory/public-facts.md:{fact_line_no} "
                        f"(token containment {overlap:.2f} >= {containment_threshold:.2f})"
                    )
                    break

    return errors


def _walk_keys(obj: Any) -> set[str]:
    keys: set[str] = set()
    if isinstance(obj, dict):
        for k, v in obj.items():
            keys.add(str(k))
            keys.update(_walk_keys(v))
    elif isinstance(obj, list):
        for item in obj:
            keys.update(_walk_keys(item))
    return keys


def check_structure_and_schema(repo_root: Path) -> list[str]:
    errors: list[str] = []

    for req_root in (
        "README.md",
        "README.zh-CN.md",
        "LICENSE",
        "THIRD-PARTY-NOTICES.md",
        ".gitignore",
        "bots-index.json",
    ):
        if not (repo_root / req_root).is_file():
            errors.append(f"missing required root file: {req_root}")

    skill_md = repo_root / "skills" / "create-persona-bot" / "SKILL.md"
    if not skill_md.is_file():
        errors.append("missing skills/create-persona-bot/SKILL.md")
    else:
        stext = skill_md.read_text(encoding="utf-8")
        if not stext.startswith("---\n") or "name: create-persona-bot" not in stext:
            errors.append("skills/create-persona-bot/SKILL.md missing required frontmatter name: create-persona-bot")

    seed_tpl = repo_root / "skills" / "create-persona-bot" / "templates" / "MEMORY.seed.template.md"
    if not seed_tpl.is_file():
        errors.append("missing skills/create-persona-bot/templates/MEMORY.seed.template.md")
    else:
        tpl_text = seed_tpl.read_text(encoding="utf-8")
        if "memory/public-facts.md" not in tpl_text:
            errors.append("skills/create-persona-bot/templates/MEMORY.seed.template.md must reference memory/public-facts.md")
        errors.extend(
            check_memory_vs_public_facts(
                seed_tpl,
                None,
                label="skills/create-persona-bot/templates/MEMORY.seed.template.md",
            )
        )

    index_path = repo_root / "bots-index.json"
    if not index_path.is_file():
        return errors

    try:
        index = json.loads(index_path.read_text(encoding="utf-8"))
    except Exception as exc:
        return errors + [f"bots-index.json invalid JSON: {exc}"]

    if not isinstance(index, dict) or index.get("schemaVersion") != 1:
        errors.append("bots-index.json must be an object with schemaVersion: 1")
        return errors

    bots = index.get("bots")
    if not isinstance(bots, list) or not bots:
        errors.append("bots-index.json bots must be a non-empty array")
        return errors

    indexed_slugs: set[str] = set()
    for idx, bot in enumerate(bots):
        if not isinstance(bot, dict):
            errors.append(f"bots-index.json bots[{idx}] must be an object")
            continue

        slug = bot.get("slug")
        if not isinstance(slug, str) or not SLUG_RE.fullmatch(slug):
            errors.append(f"bots-index.json bots[{idx}].slug invalid: {slug!r}")
            continue
        if slug in indexed_slugs:
            errors.append(f"duplicate slug in bots-index.json: {slug}")
        indexed_slugs.add(slug)

        for req_str in ("displayName", "summary", "summaryZh", "path"):
            if not str(bot.get(req_str, "")).strip():
                errors.append(f"bots-index.json[{slug}].{req_str} is required")
        if bot.get("category") not in VALID_CATEGORIES:
            errors.append(f"bots-index.json[{slug}].category must be one of {sorted(VALID_CATEGORIES)}")
        if bot.get("path") != f"bots/{slug}":
            errors.append(f"bots-index.json[{slug}].path must equal 'bots/{slug}'")
        if not isinstance(bot.get("hasUpstreamSkills"), bool):
            errors.append(f"bots-index.json[{slug}].hasUpstreamSkills must be boolean")
        if not isinstance(bot.get("hasTools"), bool):
            errors.append(f"bots-index.json[{slug}].hasTools must be boolean")
        if not isinstance(bot.get("upstreamSkillsCount"), int) or bot["upstreamSkillsCount"] < 0:
            errors.append(f"bots-index.json[{slug}].upstreamSkillsCount must be non-negative int")

        bot_dir = repo_root / "bots" / slug
        if not bot_dir.is_dir():
            errors.append(f"bot directory missing: bots/{slug}")
            continue

        for req_rel in ("SOUL.md", "MEMORY.seed.md", "memory/public-facts.md", "INSTALL.md", "sources.example.json"):
            p = bot_dir / req_rel
            if not p.is_file() or not p.read_text(encoding="utf-8").strip():
                errors.append(f"bots/{slug}/{req_rel} missing or empty")

        soul_path = bot_dir / "SOUL.md"
        if soul_path.is_file() and "memory/public-facts.md" not in soul_path.read_text(encoding="utf-8"):
            errors.append(f"bots/{slug}/SOUL.md must reference memory/public-facts.md in its Memory Map")

        seed_path = bot_dir / "MEMORY.seed.md"
        facts_path = bot_dir / "memory" / "public-facts.md"
        if seed_path.is_file():
            if "memory/public-facts.md" not in seed_path.read_text(encoding="utf-8"):
                errors.append(f"bots/{slug}/MEMORY.seed.md must reference memory/public-facts.md")
            errors.extend(
                check_memory_vs_public_facts(
                    seed_path,
                    facts_path,
                    label=f"bots/{slug}/MEMORY.seed.md",
                )
            )
        runtime_memory = bot_dir / "MEMORY.md"
        if runtime_memory.is_file():
            errors.extend(
                check_memory_vs_public_facts(
                    runtime_memory,
                    facts_path,
                    label=f"bots/{slug}/MEMORY.md",
                )
            )

        up_errs, up_count = _validate_upstream_json(slug, bot_dir / "upstream.json")
        errors.extend(up_errs)
        if isinstance(bot.get("hasUpstreamSkills"), bool) and bot["hasUpstreamSkills"] != (up_count > 0):
            errors.append(f"bots-index.json[{slug}].hasUpstreamSkills disagrees with upstream.json")

        tool_errs, has_tools = _validate_tools_json(slug, bot_dir / "tools.json")
        errors.extend(tool_errs)
        if isinstance(bot.get("hasTools"), bool) and bot["hasTools"] != has_tools:
            errors.append(f"bots-index.json[{slug}].hasTools disagrees with tools.json")

        errors.extend(_validate_export_whitelist(slug, bot_dir / "export-whitelist.json"))

        sources_path = bot_dir / "sources.example.json"
        if sources_path.is_file():
            try:
                src_data = json.loads(sources_path.read_text(encoding="utf-8"))
                bad_keys = sorted(LOCAL_ONLY_SOURCE_KEYS & _walk_keys(src_data))
                if bad_keys:
                    errors.append(
                        f"bots/{slug}/sources.example.json contains local-only keys: {', '.join(bad_keys)}"
                    )
            except Exception as exc:
                errors.append(f"bots/{slug}/sources.example.json invalid JSON: {exc}")

    bots_root = repo_root / "bots"
    if bots_root.is_dir():
        actual_dirs = {p.name for p in bots_root.iterdir() if p.is_dir()}
        unregistered = sorted(actual_dirs - indexed_slugs)
        if unregistered:
            errors.append(f"unregistered bot directories under bots/: {', '.join(unregistered)}")

    return errors


def check_e2e_install(repo_root: Path) -> list[str]:
    errors: list[str] = []
    install_script = repo_root / "scripts" / "install.py"
    index_path = repo_root / "bots-index.json"
    if not install_script.is_file() or not index_path.is_file():
        return ["missing scripts/install.py or bots-index.json for e2e install check"]

    index = json.loads(index_path.read_text(encoding="utf-8"))
    slugs = [str(b["slug"]) for b in index.get("bots", []) if isinstance(b, dict) and b.get("slug")]

    for slug in slugs:
        with tempfile.TemporaryDirectory(prefix=f"hygiene-e2e-{slug}-") as tmp:
            bot_home = Path(tmp)

            # 1. Fresh install
            res1 = subprocess.run(
                [
                    sys.executable,
                    "-B",
                    str(install_script),
                    slug,
                    "--bot-home",
                    str(bot_home),
                    "--skip-upstream",
                    "--repo-root",
                    str(repo_root),
                ],
                capture_output=True,
                text=True,
                timeout=30,
            )
            if res1.returncode != 0:
                errors.append(f"e2e fresh install failed for {slug}: {res1.stderr.strip() or res1.stdout.strip()}")
                continue

            blueprint_dir = repo_root / "bots" / slug
            soul_dst = bot_home / "SOUL.md"
            memory_dst = bot_home / "MEMORY.md"
            facts_dst = bot_home / "memory" / "public-facts.md"
            state_dst = bot_home / ".orca-bots-install.json"

            for req_p in (soul_dst, memory_dst, facts_dst, state_dst):
                if not req_p.is_file():
                    errors.append(f"e2e fresh install missing {req_p.name} for {slug}")
            if errors:
                continue

            if soul_dst.read_bytes() != (blueprint_dir / "SOUL.md").read_bytes():
                errors.append(f"e2e fresh install SOUL.md mismatch for {slug}")
            if memory_dst.read_bytes() != (blueprint_dir / "MEMORY.seed.md").read_bytes():
                errors.append(f"e2e fresh install MEMORY.md did not seed from MEMORY.seed.md for {slug}")

            # 2. Simulate user customizations & protected Orca runtime files
            custom_memory = memory_dst.read_bytes() + b"\n- 2026-12-19 User private preference note\n"
            custom_soul = soul_dst.read_bytes() + b"\n<!-- Local user customization -->\n"
            bot_json_bytes = b'{"name": "local-test"}\n'
            agents_bytes = b"# Local AGENTS\n"
            claude_bytes = b"# Local CLAUDE\n"

            memory_dst.write_bytes(custom_memory)
            soul_dst.write_bytes(custom_soul)
            (bot_home / "bot.json").write_bytes(bot_json_bytes)
            (bot_home / "AGENTS.md").write_bytes(agents_bytes)
            (bot_home / "CLAUDE.md").write_bytes(claude_bytes)

            # 3. Secondary upgrade
            res2 = subprocess.run(
                [
                    sys.executable,
                    "-B",
                    str(install_script),
                    slug,
                    "--bot-home",
                    str(bot_home),
                    "--skip-upstream",
                    "--repo-root",
                    str(repo_root),
                ],
                capture_output=True,
                text=True,
                timeout=30,
            )
            if res2.returncode != 0:
                errors.append(f"e2e upgrade failed for {slug}: {res2.stderr.strip() or res2.stdout.strip()}")
                continue

            if memory_dst.read_bytes() != custom_memory:
                errors.append(f"e2e upgrade mutated user MEMORY.md for {slug}")
            if soul_dst.read_bytes() != custom_soul:
                errors.append(f"e2e upgrade overwrote locally edited SOUL.md for {slug}")
            if (bot_home / "bot.json").read_bytes() != bot_json_bytes:
                errors.append(f"e2e upgrade mutated bot.json for {slug}")
            if (bot_home / "AGENTS.md").read_bytes() != agents_bytes:
                errors.append(f"e2e upgrade mutated AGENTS.md for {slug}")
            if (bot_home / "CLAUDE.md").read_bytes() != claude_bytes:
                errors.append(f"e2e upgrade mutated CLAUDE.md for {slug}")

            upstream_soul = bot_home / "SOUL.upstream.md"
            if not upstream_soul.is_file():
                errors.append(f"e2e upgrade did not write SOUL.upstream.md on SOUL.md conflict for {slug}")
            elif upstream_soul.read_bytes() != (blueprint_dir / "SOUL.md").read_bytes():
                errors.append(f"e2e upgrade SOUL.upstream.md content mismatch for {slug}")

    return errors


def run_all_checks(
    repo_root: Path,
    *,
    skip_e2e: bool = False,
    extra_deny_file: Path | str | None = None,
) -> tuple[bool, list[tuple[str, list[str]]]]:
    extra_patterns = load_extra_deny_patterns(extra_deny_file)
    checks: list[tuple[str, list[str]]] = [
        ("1. Forbidden files, symlinks & binaries", check_forbidden_files(repo_root)),
        (
            "2. Sensitive strings, paths, secrets, emails & typography",
            check_sensitive_strings(repo_root, extra_patterns=extra_patterns),
        ),
        ("3. Structure & schema validation", check_structure_and_schema(repo_root)),
    ]
    if not skip_e2e:
        checks.append(("4. End-to-end mktemp install & upgrade", check_e2e_install(repo_root)))
    ok = all(not errs for _, errs in checks)
    return ok, checks


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Deterministic hygiene gate for orca-bots.")
    parser.add_argument(
        "--repo-root",
        default=str(default_repo_root()),
        help="Path to orca-bots repository root",
    )
    parser.add_argument("--skip-e2e", action="store_true", help="Skip check 4 (mktemp e2e install test)")
    parser.add_argument(
        "--extra-deny-file",
        help="Optional newline-delimited regex denylist file (or set ORCA_BOTS_EXTRA_DENY_FILE)",
    )
    args = parser.parse_args(argv)

    repo_root = Path(args.repo_root).expanduser().resolve()
    try:
        ok, results = run_all_checks(
            repo_root,
            skip_e2e=args.skip_e2e,
            extra_deny_file=args.extra_deny_file,
        )
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    for title, errs in results:
        status = "PASS" if not errs else f"FAIL ({len(errs)})"
        print(f"[{status}] {title}")
        for err in errs:
            print(f"  - {err}")

    print("HYGIENE RESULT:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
