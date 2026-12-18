#!/usr/bin/env python3
"""Strict explicit-whitelist exporter from a local Orca bot directory into orca-bots/bots/<slug>/.

Safety properties:
  - Explicit whitelist only: reads bots/<slug>/export-whitelist.json (or --whitelist-file),
    falling back only to a fixed core file list; never auto-scans memory/*.md or skills/ on disk.
  - Case-folded hard denylist: refuses MEMORY.md/memory.md, bot.json, AGENTS.md, CLAUDE.md,
    corrections.md, persona-sources.json, persona-upstream.json, *-sync-log.md, journal/,
    imported-*.md, __pycache__, *.pyc, and binary/image assets.
  - Strict slug and symlink traversal checks: validates slug matches ^[a-z0-9-]+$ and rejects
    any symlink component in source or destination paths before reading or writing.
  - Pre-write hygiene gate: scans host paths, secrets, emails, URL credentials, optional
    --extra-deny-file / ORCA_BOTS_EXTRA_DENY_FILE rules, and U+2014 em-dashes (mattpocockuk).
  - Idempotent: exits 0 without touching file mtimes when nothing changed.
"""

from __future__ import annotations

import sys

sys.dont_write_bytecode = True

import argparse
import json
from pathlib import Path
from typing import Any

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from hygiene_rules import (  # noqa: E402
    SHA_RE,
    SLUG_RE,
    assert_no_symlink_under_root,
    is_denied_relpath,
    is_within,
    load_extra_deny_patterns,
    scan_text_lines,
)

DEFAULT_EXPLICIT_WHITELIST = (
    "SOUL.md",
    "memory/public-facts.md",
    "memory/casebook.md",
    "memory/voice.md",
    "memory/genealogy-timeline.md",
)


def validate_slug(slug: str) -> str:
    if not isinstance(slug, str) or not SLUG_RE.fullmatch(slug):
        raise ValueError(f"Invalid bot slug (must match ^[a-z0-9-]+$): {slug!r}")
    return slug


def resolve_repo_bot_dir(repo_root_real: Path, slug: str) -> Path:
    bots_root = repo_root_real / "bots"
    if bots_root.is_symlink():
        raise ValueError(f"Refusing symlink bots directory: {bots_root}")
    repo_bot_dir = bots_root / slug
    if repo_bot_dir.is_symlink():
        raise ValueError(f"Refusing symlink target bot directory: {repo_bot_dir}")
    resolved = repo_bot_dir.resolve()
    if not is_within(resolved, bots_root.resolve()):
        raise ValueError(f"Target bot directory escapes bots root: {resolved}")
    return repo_bot_dir


def load_explicit_whitelist(
    repo_bot_dir: Path,
    whitelist_file: Path | None = None,
) -> list[str]:
    """Load an explicit whitelist of allowed relative paths; never auto-discover files on disk."""
    candidate = whitelist_file
    if candidate is None:
        default_wl = repo_bot_dir / "export-whitelist.json"
        if default_wl.is_symlink():
            raise ValueError(f"Refusing symlink whitelist file: {default_wl}")
        if default_wl.is_file():
            candidate = default_wl

    if candidate is None:
        raw_entries: list[Any] = list(DEFAULT_EXPLICIT_WHITELIST)
    else:
        if candidate.is_symlink():
            raise ValueError(f"Refusing symlink whitelist file: {candidate}")
        if not candidate.is_file():
            raise FileNotFoundError(f"Whitelist file not found: {candidate}")
        wl_data = json.loads(candidate.read_text(encoding="utf-8"))
        if isinstance(wl_data, dict):
            raw_entries = wl_data.get("files")
            if not isinstance(raw_entries, list):
                raise ValueError(f"Invalid whitelist JSON (expected 'files' list): {candidate}")
        elif isinstance(wl_data, list):
            raw_entries = wl_data
        else:
            raise ValueError(f"Invalid whitelist JSON format: {candidate}")

    allowed: list[str] = []
    for raw in raw_entries:
        if not isinstance(raw, str) or not raw.strip():
            raise ValueError(f"Whitelist entry must be a non-empty string, got {raw!r}")
        rel = raw.replace("\\", "/")
        if rel.startswith("./"):
            rel = rel[2:]
        deny_reason = is_denied_relpath(rel)
        if deny_reason:
            raise ValueError(f"Whitelist entry {rel!r} violates hard denylist ({deny_reason})")
        if rel not in allowed:
            allowed.append(rel)
    return allowed


def refresh_upstream_json(
    bot_home_real: Path,
    repo_bot_dir: Path,
) -> tuple[bytes | None, list[str]]:
    """Sanitize and refresh only sha/version in bots/<slug>/upstream.json from local skill states."""
    repo_upstream_path = assert_no_symlink_under_root(repo_bot_dir, "upstream.json")
    if not repo_upstream_path.is_file():
        return None, []

    entries = json.loads(repo_upstream_path.read_text(encoding="utf-8"))
    if not isinstance(entries, list) or not entries:
        return None, []

    local_states: dict[tuple[str, str], dict[str, Any]] = {}
    skills_dir = bot_home_real / "skills"
    if skills_dir.exists() and not skills_dir.is_symlink() and skills_dir.is_dir():
        for pack_dir in sorted(skills_dir.iterdir()):
            if pack_dir.is_symlink() or not pack_dir.is_dir():
                continue
            rel_state = f"skills/{pack_dir.name}/upstream.json"
            state_file = bot_home_real / rel_state
            if not state_file.exists():
                continue
            try:
                checked_state = assert_no_symlink_under_root(bot_home_real, rel_state, must_exist=True)
                st = json.loads(checked_state.read_text(encoding="utf-8"))
            except Exception:
                continue
            if not isinstance(st, dict):
                continue
            repo = str(st.get("repo", "")).strip()
            subpath = str(st.get("path", st.get("subpath", ""))).strip("/")
            if repo:
                local_states[(repo, subpath)] = st

    changes: list[str] = []
    updated_entries = json.loads(json.dumps(entries))
    for entry in updated_entries:
        repo = str(entry.get("repo", "")).strip()
        subpath = str(entry.get("subpath", "")).strip("/")
        local = local_states.get((repo, subpath))
        if not local:
            continue
        commit = str(local.get("commit", local.get("sha", ""))).strip()
        version = str(local.get("version", "")).strip()
        if commit and SHA_RE.fullmatch(commit) and commit != entry.get("sha"):
            changes.append(f"upstream.json[{repo}].sha: {str(entry.get('sha', ''))[:12]} -> {commit[:12]}")
            entry["sha"] = commit
        if version and version != "unknown" and version != entry.get("version"):
            changes.append(f"upstream.json[{repo}].version: {entry.get('version', '')} -> {version}")
            entry["version"] = version

    if not changes:
        return None, []

    rendered = (json.dumps(updated_entries, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    if rendered == repo_upstream_path.read_bytes():
        return None, []
    return rendered, changes


def export_public(
    slug: str,
    bot_home: Path,
    repo_root: Path,
    *,
    dry_run: bool = False,
    whitelist_file: Path | None = None,
    extra_deny_file: Path | str | None = None,
) -> dict[str, Any]:
    validate_slug(slug)

    if bot_home.is_symlink():
        raise ValueError(f"Refusing symlink bot_home directory: {bot_home}")
    if not bot_home.is_dir():
        raise FileNotFoundError(f"Local bot home not found: {bot_home}")
    if repo_root.is_symlink():
        raise ValueError(f"Refusing symlink repo_root directory: {repo_root}")
    if not repo_root.is_dir():
        raise FileNotFoundError(f"Repository root not found: {repo_root}")

    bot_home_real = bot_home.resolve(strict=True)
    repo_root_real = repo_root.resolve(strict=True)
    repo_bot_dir = resolve_repo_bot_dir(repo_root_real, slug)

    extra_patterns = load_extra_deny_patterns(extra_deny_file)
    whitelist = load_explicit_whitelist(repo_bot_dir, whitelist_file=whitelist_file)

    staged_writes: list[tuple[Path, bytes, str]] = []
    hygiene_errors: list[str] = []
    unchanged: list[str] = []
    skipped_missing: list[str] = []

    for rel in whitelist:
        deny_reason = is_denied_relpath(rel)
        if deny_reason:
            raise ValueError(f"Refusing denied path {rel!r}: {deny_reason}")

        # Validate source path against symlink traversal even when checking existence.
        src = assert_no_symlink_under_root(bot_home_real, rel, must_exist=False)
        if not src.exists():
            skipped_missing.append(rel)
            continue
        if not src.is_file():
            raise ValueError(f"Whitelisted source path is not a regular file: {src}")

        # Validate destination path against symlink traversal before reading or writing.
        dst = assert_no_symlink_under_root(repo_bot_dir, rel, must_exist=False)

        raw = src.read_bytes()
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError as exc:
            raise ValueError(f"Refusing non-UTF-8 binary file {rel!r}: {exc}") from exc

        hygiene_errors.extend(
            scan_text_lines(rel, text, slug=slug, extra_patterns=extra_patterns)
        )

        if dst.is_file() and dst.read_bytes() == raw:
            unchanged.append(rel)
        else:
            action = "updated" if dst.exists() else "created"
            staged_writes.append((dst, raw, f"{action}: {rel}"))

    upstream_bytes, upstream_changes = refresh_upstream_json(bot_home_real, repo_bot_dir)
    if upstream_bytes is not None:
        hygiene_errors.extend(
            scan_text_lines(
                "upstream.json",
                upstream_bytes.decode("utf-8"),
                slug=slug,
                extra_patterns=extra_patterns,
            )
        )
        upstream_dst = assert_no_symlink_under_root(repo_bot_dir, "upstream.json", must_exist=False)
        staged_writes.append((upstream_dst, upstream_bytes, "updated: upstream.json"))

    if hygiene_errors:
        details = "\n  - ".join(hygiene_errors)
        raise RuntimeError(f"Hygiene gate blocked export for {slug}:\n  - {details}")

    if not dry_run:
        for dst, data, _ in staged_writes:
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes(data)

    changed_labels = [label for _, _, label in staged_writes]
    mode_tag = "DRY-RUN" if dry_run else ("EXPORTED" if changed_labels else "UNCHANGED")
    print(f"[{mode_tag}] {slug}: {len(changed_labels)} changed, {len(unchanged)} unchanged")
    for label in changed_labels:
        print(f"  {label}")
    for note in upstream_changes:
        print(f"  {note}")

    return {
        "slug": slug,
        "dryRun": dry_run,
        "changed": changed_labels,
        "unchanged": unchanged,
        "skippedMissing": skipped_missing,
        "upstreamChanges": upstream_changes,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Strict explicit-whitelist exporter from local Orca bot directory to orca-bots."
    )
    parser.add_argument("--bot", required=True, help="Bot slug (e.g. mattpocockuk, poteto)")
    parser.add_argument("--bot-home", required=True, help="Local Orca bot directory")
    parser.add_argument(
        "--repo-root",
        default=str(Path(__file__).resolve().parent.parent),
        help="Path to orca-bots repository root",
    )
    parser.add_argument("--dry-run", action="store_true", help="Validate and diff without writing files")
    parser.add_argument("--whitelist-file", help="Optional explicit whitelist JSON path")
    parser.add_argument(
        "--extra-deny-file",
        help="Optional newline-delimited regex denylist file (or set ORCA_BOTS_EXTRA_DENY_FILE)",
    )
    args = parser.parse_args(argv)

    try:
        export_public(
            args.bot,
            Path(args.bot_home).expanduser(),
            Path(args.repo_root).expanduser(),
            dry_run=args.dry_run,
            whitelist_file=Path(args.whitelist_file).expanduser() if args.whitelist_file else None,
            extra_deny_file=args.extra_deny_file,
        )
        return 0
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
