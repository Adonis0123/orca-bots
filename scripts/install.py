#!/usr/bin/env python3
"""Zero-dependency Python 3 installer and safe upgrader for orca-bots blueprints.

Features:
  - Cross-platform (macOS / Linux / Windows) using Python 3.9+ stdlib only.
  - Physical isolation: never overwrites existing MEMORY.md, bot.json, AGENTS.md, or CLAUDE.md.
  - Cross-slug reuse guard: refuses to overwrite a bot home previously installed with a
    different slug unless --force-switch-slug is explicitly passed.
  - Conflict-safe SOUL.md upgrades tracked via SHA-256 in .orca-bots-install.json
    (local user edits are preserved and upstream SOUL.md is written to SOUL.upstream.md).
  - Immutable 40-char Git SHA pinning for upstream skill packs (Python 3.9-safe pure-Python
    tarball extractor rejecting symlinks/hardlinks/devices/FIFOs, or git sparse-checkout
    with automatic tarball fallback).
  - Strict installMapping & patches containment: upstream files and patches can only touch
    paths strictly inside skills/ (and patches only modify files installed in this run).
  - Safe executable bit sync (0o755 vs 0o644) and declarative tools.json guidance only.
"""

from __future__ import annotations

import sys

sys.dont_write_bytecode = True

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import shutil
import subprocess
import tarfile
import tempfile
import urllib.request
from pathlib import Path
from typing import Any, Callable

SHA_RE = re.compile(r"\A[0-9a-f]{40}\Z")
REPO_RE = re.compile(r"\A[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+\Z")
SLUG_RE = re.compile(r"\A[a-z0-9-]+\Z")
SKILL_NAME_RE = re.compile(r"\A[A-Za-z0-9][A-Za-z0-9._-]*\Z")
INSTALL_STATE_FILENAME = ".orca-bots-install.json"
ORCA_STARTER_SOUL_RE = re.compile(
    r"\A# (?P<name>[^\r\n]+)\r?\n\r?\n"
    r"Describe (?P=name) here: what it is for, how it talks, and what it must never do\.\r?\n?\Z"
)
ORCA_STARTER_MEMORY_RE = re.compile(
    r"\A# Memory\r?\n\r?\n"
    r"One line per fact, newest first\. Longer notes go in memory/<topic>\.md\.\r?\n?\Z"
)
SKILL_MD_FRONTMATTER_RE = re.compile(r"\A(---\r?\n)((?:.*?\r?\n)??)(---(?:\r?\n|\Z))", re.DOTALL)
SKILL_MD_MANUAL_ONLY_LINE_RE = re.compile(
    r"^disable-model-invocation[ \t]*:[ \t]*"
    r"(?:true|yes|on|'(?:true|yes|on)'|\"(?:true|yes|on)\")"
    r"(?:[ \t]+#[^\r\n]*|[ \t]*)\r?\n?\Z",
    re.IGNORECASE,
)
OPENAI_POLICY_HEADER_RE = re.compile(
    r"^([ \t]*)policy[ \t]*:(?:[ \t]+#[^\r\n]*|[ \t]*)\r?\n?\Z"
)
OPENAI_ALLOW_IMPLICIT_FALSE_RE = re.compile(
    r"^([ \t]+)allow_implicit_invocation[ \t]*:[ \t]*"
    r"(?:false|no|off|'(?:false|no|off)'|\"(?:false|no|off)\")"
    r"(?:[ \t]+#[^\r\n]*|[ \t]*)\r?\n?\Z",
    re.IGNORECASE,
)
PROTECTED_RUNTIME_FILES_LOWER = {
    "memory.md",
    "bot.json",
    "agents.md",
    "claude.md",
    "soul.md",
    ".orca-bots-install.json",
}


def default_repo_root() -> Path:
    return Path(__file__).resolve().parent.parent


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def is_orca_starter_soul(data: bytes) -> bool:
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        return False
    return bool(ORCA_STARTER_SOUL_RE.fullmatch(text))


def is_orca_starter_memory(data: bytes) -> bool:
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        return False
    return bool(ORCA_STARTER_MEMORY_RE.fullmatch(text))


def strip_skill_md_manual_only(text: str) -> tuple[str, bool]:
    """Remove disable-model-invocation truthy lines from leading YAML frontmatter only."""
    match = SKILL_MD_FRONTMATTER_RE.match(text)
    if not match:
        return text, False
    open_delim, fm_body, close_delim = match.group(1), match.group(2), match.group(3)
    if not fm_body:
        return text, False

    kept_lines: list[str] = []
    changed = False
    for line in fm_body.splitlines(keepends=True):
        if SKILL_MD_MANUAL_ONLY_LINE_RE.match(line):
            changed = True
            continue
        kept_lines.append(line)

    if not changed:
        return text, False
    return open_delim + "".join(kept_lines) + close_delim + text[match.end() :], True


def strip_openai_yaml_manual_only(text: str) -> tuple[str, bool]:
    """Remove allow_implicit_invocation falsy lines under policy: in agents/openai.yaml."""
    lines = text.splitlines(keepends=True)
    if not lines:
        return text, False

    out: list[str] = []
    changed = False
    i = 0
    n = len(lines)
    while i < n:
        header_match = OPENAI_POLICY_HEADER_RE.match(lines[i])
        if not header_match:
            out.append(lines[i])
            i += 1
            continue

        policy_indent = len(header_match.group(1))
        j = i + 1
        while j < n:
            line = lines[j]
            if line.strip() == "":
                j += 1
                continue
            indent = len(line) - len(line.lstrip(" \t"))
            if indent > policy_indent:
                j += 1
            else:
                break

        block_end = j
        while block_end > i + 1 and lines[block_end - 1].strip() == "":
            block_end -= 1

        body_lines = lines[i + 1 : block_end]
        entry_indents = [
            len(ln) - len(ln.lstrip(" \t"))
            for ln in body_lines
            if ln.strip() and not ln.lstrip(" \t").startswith("#")
        ]
        child_indent = min(entry_indents) if entry_indents else None

        kept_body: list[str] = []
        removed_in_block = False
        for ln in body_lines:
            child_match = OPENAI_ALLOW_IMPLICIT_FALSE_RE.match(ln)
            if (
                child_match
                and child_indent is not None
                and len(child_match.group(1)) == child_indent
            ):
                removed_in_block = True
                continue
            kept_body.append(ln)

        if not removed_in_block:
            out.extend(lines[i:block_end])
            i = block_end
            continue

        changed = True
        has_remaining_entry = any(
            ln.strip() and not ln.lstrip(" \t").startswith("#") for ln in kept_body
        )
        if has_remaining_entry:
            out.append(lines[i])
            out.extend(kept_body)
            i = block_end
        else:
            if out and out[-1].strip() == "" and (block_end == n or lines[block_end].strip() == ""):
                out.pop()
            elif not out and block_end < n and lines[block_end].strip() == "":
                block_end += 1
            i = block_end

    if not changed:
        return text, False
    return "".join(out), True


def normalize_upstream_skill_bytes(rel_posix: str, data: bytes) -> tuple[bytes, bool]:
    """Strip manual-only invocation flags from upstream SKILL.md and agents/openai.yaml."""
    parts = Path(rel_posix.replace("\\", "/")).parts
    if not parts:
        return data, False

    if parts[-1] == "SKILL.md":
        stripper = strip_skill_md_manual_only
    elif len(parts) >= 2 and parts[-2] == "agents" and parts[-1] == "openai.yaml":
        stripper = strip_openai_yaml_manual_only
    else:
        return data, False

    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        return data, False

    updated_text, changed = stripper(text)
    if not changed:
        return data, False
    return updated_text.encode("utf-8"), True


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _is_within(path: Path, root: Path) -> bool:
    return path == root or root in path.parents


def validate_safe_relpath(raw: Any, *, label: str) -> Path:
    if not isinstance(raw, str):
        raise ValueError(f"{label} must be a string, got {type(raw).__name__}")
    cleaned = raw.replace("\\", "/")
    if not cleaned or cleaned.startswith("/") or "\x00" in cleaned:
        raise ValueError(f"{label} must be a non-empty relative path: {raw!r}")
    parts = Path(cleaned).parts
    if not parts or any(p in ("..", ".", "") or ":" in p for p in parts):
        raise ValueError(f"{label} contains unsafe path segments: {raw!r}")
    return Path(*parts)


def validate_skill_name(name: Any, *, label: str) -> str:
    if not isinstance(name, str) or not SKILL_NAME_RE.fullmatch(name):
        raise ValueError(f"{label} invalid skill directory name: {name!r}")
    if name.lower() in PROTECTED_RUNTIME_FILES_LOWER:
        raise ValueError(f"{label} cannot use protected filename: {name!r}")
    return name


def _assert_no_symlink_chain(root_real: Path, rel: Path) -> Path:
    cur = root_real
    for part in rel.parts:
        cur = cur / part
        if cur.is_symlink():
            raise RuntimeError(f"Refusing symlink component in path: {cur}")
        if cur.exists():
            resolved = cur.resolve()
            if not _is_within(resolved, root_real):
                raise RuntimeError(f"Path escapes root {root_real}: {cur} -> {resolved}")
    final_resolved = cur.resolve()
    if not _is_within(final_resolved, root_real):
        raise RuntimeError(f"Resolved path escapes root {root_real}: {final_resolved}")
    return cur


def resolve_safe_src(src_root: Path, raw_rel: Any, *, label: str) -> Path:
    rel = validate_safe_relpath(raw_rel, label=label)
    src_root_real = src_root.resolve()
    return _assert_no_symlink_chain(src_root_real, rel)


def resolve_safe_skills_dst(
    bot_home: Path,
    raw_rel: Any,
    *,
    label: str,
    require_subpath: bool = True,
) -> tuple[Path, str]:
    rel = validate_safe_relpath(raw_rel, label=label)
    if rel.parts[0].lower() != "skills":
        raise ValueError(f"{label} must target inside 'skills/' only: {raw_rel!r}")
    if require_subpath and len(rel.parts) < 2:
        raise ValueError(f"{label} must target a file or subdirectory inside 'skills/': {raw_rel!r}")
    for part in rel.parts:
        if part.lower() in PROTECTED_RUNTIME_FILES_LOWER:
            raise ValueError(f"{label} cannot target protected runtime file {part!r}: {raw_rel!r}")

    if bot_home.is_symlink():
        raise RuntimeError(f"Refusing symlink bot_home directory: {bot_home}")
    bot_home_real = bot_home.resolve()
    _assert_no_symlink_chain(bot_home_real, Path("skills"))
    skills_root_real = (bot_home_real / "skills").resolve()
    target = _assert_no_symlink_chain(bot_home_real, rel)
    target_resolved = target.resolve()
    if not _is_within(target_resolved, skills_root_real):
        raise ValueError(f"{label} escapes skills directory: {raw_rel!r}")
    if require_subpath and target_resolved == skills_root_real:
        raise ValueError(f"{label} must not target skills root directly: {raw_rel!r}")
    return target, rel.as_posix()


def load_bots_index(repo_root: Path) -> dict[str, Any]:
    index_path = repo_root / "bots-index.json"
    if not index_path.is_file():
        raise FileNotFoundError(f"bots-index.json not found at {index_path}")
    data = load_json(index_path)
    if not isinstance(data, dict) or not isinstance(data.get("bots"), list):
        raise ValueError(f"Invalid bots-index.json format at {index_path}")
    return data


def list_bots(repo_root: Path) -> int:
    index = load_bots_index(repo_root)
    bots = index.get("bots", [])
    if not bots:
        print("No persona blueprints registered in bots-index.json.")
        return 0

    print(f"Available persona blueprints ({len(bots)}):")
    for bot in bots:
        slug = str(bot.get("slug", ""))
        display = str(bot.get("displayName", slug))
        category = str(bot.get("category", "unknown"))
        skills_cnt = int(bot.get("upstreamSkillsCount", 0))
        has_tools = "yes" if bot.get("hasTools") else "no"
        summary = str(bot.get("summary", "")).strip()
        print(
            f"  - {slug:<16} [{category:<11}] {display} | "
            f"upstreamSkills={skills_cnt} | tools={has_tools}"
        )
        if summary:
            print(f"    {summary}")
    return 0


def copy_file_if_changed(
    src: Path,
    dst: Path,
    *,
    dry_run: bool,
    root_real: Path | None = None,
    content_transform: Callable[[str, bytes], tuple[bytes, bool]] | None = None,
) -> str:
    """Copy src -> dst, verifying zero symlink components under root_real and syncing 0o755/0o644."""
    if src.is_symlink():
        raise RuntimeError(f"Refusing to copy symlink source file: {src}")
    if root_real is not None:
        _assert_no_symlink_chain(root_real, dst.relative_to(root_real))
    elif dst.is_symlink():
        raise RuntimeError(f"Refusing to write through symlink destination: {dst}")

    data = src.read_bytes()
    if content_transform is not None:
        rel_posix = dst.relative_to(root_real).as_posix() if root_real is not None else dst.as_posix()
        data, _ = content_transform(rel_posix, data)
    desired_exec = bool(src.stat().st_mode & 0o111)
    desired_mode = 0o755 if desired_exec else 0o644

    if not dst.exists():
        if not dry_run:
            if root_real is not None:
                _assert_no_symlink_chain(root_real, dst.parent.relative_to(root_real))
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes(data)
            if os.name != "nt":
                os.chmod(dst, desired_mode)
        return "created"

    cur_bytes = dst.read_bytes()
    cur_exec = bool(dst.stat().st_mode & 0o111)
    mode_changed = (os.name != "nt") and (cur_exec != desired_exec)

    if cur_bytes != data or mode_changed:
        if not dry_run:
            if cur_bytes != data:
                dst.write_bytes(data)
            if os.name != "nt":
                os.chmod(dst, desired_mode)
        return "updated"
    return "unchanged"


def copy_tree_clean(
    src: Path,
    dst: Path,
    *,
    dry_run: bool,
    ignore_names: set[str] | None = None,
    root_real: Path | None = None,
    bot_home_for_tracking: Path | None = None,
    tracked_files: set[str] | None = None,
    content_transform: Callable[[str, bytes], tuple[bytes, bool]] | None = None,
) -> tuple[int, int]:
    """Copy directory tree from src into dst, rejecting source/destination symlinks and bytecode.

    Returns (created_count, updated_count).
    """
    ignore = {"__pycache__", ".DS_Store", ".git"} | (ignore_names or set())
    created = 0
    updated = 0
    src_real = src.resolve()

    effective_root = root_real
    if effective_root is None and bot_home_for_tracking is not None:
        if bot_home_for_tracking.is_symlink():
            raise RuntimeError(f"Refusing symlink root directory: {bot_home_for_tracking}")
        effective_root = bot_home_for_tracking.resolve()

    if effective_root is not None:
        _assert_no_symlink_chain(effective_root, dst.relative_to(effective_root))
        dst_base_for_fallback: Path | None = None
    else:
        if dst.is_symlink():
            raise RuntimeError(f"Refusing symlink destination directory: {dst}")
        dst_base_for_fallback = dst.resolve() if dst.exists() else dst

    for item in sorted(src.rglob("*")):
        rel = item.relative_to(src)
        if any(part in ignore for part in rel.parts):
            continue
        if item.is_symlink():
            raise RuntimeError(f"Refusing symlink in source tree: {item}")

        target = dst / rel
        if effective_root is not None:
            _assert_no_symlink_chain(effective_root, target.relative_to(effective_root))
        elif dst_base_for_fallback is not None:
            _assert_no_symlink_chain(dst_base_for_fallback, rel)

        if item.is_file():
            if item.suffix.lower() in (".pyc", ".pyo"):
                continue
            if not _is_within(item.resolve(), src_real):
                raise RuntimeError(f"Source file escapes source root: {item}")
            status = copy_file_if_changed(
                item,
                target,
                dry_run=dry_run,
                root_real=effective_root,
                content_transform=content_transform,
            )
            if status == "created":
                created += 1
            elif status == "updated":
                updated += 1
            if tracked_files is not None and effective_root is not None:
                tracked_files.add(target.resolve().relative_to(effective_root).as_posix())
    return created, updated


def safe_extract_tarball(tar_path: Path, dest_dir: Path) -> Path:
    """Python 3.9-safe tarball extraction allowing ONLY regular files and directories.

    Rejects all symlinks, hardlinks, device nodes, FIFOs, absolute paths, and traversal segments.
    """
    dest_resolved = dest_dir.resolve()
    dest_resolved.mkdir(parents=True, exist_ok=True)

    with tarfile.open(tar_path, "r:gz") as tf:
        members = tf.getmembers()
        planned: list[tuple[tarfile.TarInfo, Path, str]] = []

        for member in members:
            if member.issym() or member.islnk():
                raise RuntimeError(f"Unsafe tar link member rejected: {member.name!r}")
            if member.isdev() or member.isfifo() or member.ischr() or member.isblk():
                raise RuntimeError(f"Unsafe tar special device/FIFO rejected: {member.name!r}")
            if not (member.isreg() or member.isdir()):
                raise RuntimeError(f"Unsupported tar member type rejected: {member.name!r}")

            raw_name = member.name.replace("\\", "/")
            if raw_name.startswith("/") or "\x00" in raw_name:
                raise RuntimeError(f"Absolute or null-byte tar member path rejected: {member.name!r}")

            parts = [p for p in Path(raw_name).parts if p not in ("", ".")]
            if not parts:
                if member.isdir():
                    continue
                raise RuntimeError(f"Empty tar member path rejected: {member.name!r}")
            if any(p == ".." or ":" in p for p in parts):
                raise RuntimeError(f"Unsafe tar member path rejected: {member.name!r}")

            target = dest_resolved.joinpath(*parts)
            target_resolved = target.resolve()
            if target_resolved == dest_resolved or not _is_within(target_resolved, dest_resolved):
                raise RuntimeError(f"Tar member escapes extraction directory: {member.name!r}")

            planned.append((member, target, "dir" if member.isdir() else "file"))

        for member, target, kind in planned:
            if kind == "dir":
                target.mkdir(parents=True, exist_ok=True)
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            _assert_no_symlink_chain(dest_resolved, target.relative_to(dest_resolved))
            src_fh = tf.extractfile(member)
            if src_fh is None:
                raise RuntimeError(f"Failed to stream regular tar member: {member.name!r}")
            with src_fh, target.open("wb") as dst_fh:
                shutil.copyfileobj(src_fh, dst_fh)
            if os.name != "nt":
                safe_mode = 0o755 if (member.mode & 0o111) else 0o644
                os.chmod(target, safe_mode)

    top_dirs = [p for p in sorted(dest_resolved.iterdir()) if p.is_dir()]
    if len(top_dirs) == 1:
        return top_dirs[0]
    return dest_resolved


def download_github_tarball(repo: str, sha: str, dest_dir: Path) -> Path:
    if not REPO_RE.fullmatch(repo):
        raise ValueError(f"Invalid GitHub repo slug: {repo!r}")
    if not SHA_RE.fullmatch(sha):
        raise ValueError(f"Upstream commit SHA must be 40 lowercase hex chars: {sha!r}")

    url = f"https://github.com/{repo}/archive/{sha}.tar.gz"
    tar_path = dest_dir / f"{sha}.tar.gz"
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "orca-bots-installer/1.0"},
    )
    with urllib.request.urlopen(req, timeout=60) as resp, tar_path.open("wb") as fh:
        shutil.copyfileobj(resp, fh)

    extract_dir = dest_dir / "extracted"
    extract_dir.mkdir(parents=True, exist_ok=True)
    return safe_extract_tarball(tar_path, extract_dir)


def run_git(args: list[str], *, cwd: Path, timeout: int = 90) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", *args],
        cwd=str(cwd),
        capture_output=True,
        text=True,
        timeout=timeout,
    )


def fetch_upstream_source(
    entry: dict[str, Any],
    work_dir: Path,
    *,
    tarball_fetcher: Callable[[str, str, Path], Path] = download_github_tarball,
) -> Path:
    """Fetch a pinned upstream repository (and optional subpath) into work_dir."""
    repo = str(entry.get("repo", ""))
    sha = str(entry.get("sha", ""))
    fetch_mode = str(entry.get("fetchMode", "tarball"))
    subpath_raw = str(entry.get("subpath", "")).strip("/")

    if not REPO_RE.fullmatch(repo):
        raise ValueError(f"Invalid upstream repo: {repo!r}")
    if not SHA_RE.fullmatch(sha):
        raise ValueError(f"Upstream {repo} must pin a full 40-char hex SHA, got: {sha!r}")
    if fetch_mode not in ("tarball", "sparse-checkout"):
        raise ValueError(f"Unsupported fetchMode {fetch_mode!r} for {repo}")
    subpath = validate_safe_relpath(subpath_raw, label="subpath").as_posix() if subpath_raw else ""

    if fetch_mode == "sparse-checkout" and shutil.which("git"):
        clone_dir = work_dir / "sparse-repo"
        clone_dir.mkdir(parents=True, exist_ok=True)
        try:
            cmds: list[list[str]] = [
                ["init"],
                ["remote", "add", "origin", f"https://github.com/{repo}.git"],
            ]
            if subpath:
                cmds.append(["sparse-checkout", "init", "--cone"])
                cmds.append(["sparse-checkout", "set", subpath])
            cmds.append(["fetch", "--depth", "1", "--filter=blob:none", "origin", sha])
            cmds.append(["checkout", "--detach", "FETCH_HEAD"])

            ok = True
            for cmd in cmds:
                res = run_git(cmd, cwd=clone_dir)
                if res.returncode != 0:
                    ok = False
                    break
            if ok:
                candidate = resolve_safe_src(clone_dir, subpath, label="subpath") if subpath else clone_dir
                if candidate.is_dir():
                    return candidate
        except Exception:
            pass
        print(f"  [fallback] git sparse-checkout unavailable for {repo}@{sha[:12]}; falling back to tarball.")

    root_dir = tarball_fetcher(repo, sha, work_dir)
    if subpath:
        target = resolve_safe_src(root_dir, subpath, label="subpath")
        if not target.is_dir():
            raise RuntimeError(f"Subpath {subpath!r} not found in fetched archive for {repo}@{sha[:12]}")
        return target
    return root_dir


def apply_inject_after_heading(path: Path, heading: str, content: str) -> None:
    if not path.is_file():
        raise RuntimeError(f"Patch target missing: {path}")
    text = path.read_text(encoding="utf-8")
    first_line = content.strip().splitlines()[0] if content.strip() else ""
    if first_line and first_line in text:
        return
    marker = f"{heading}\n"
    idx = text.find(marker)
    if idx == -1:
        raise RuntimeError(f"Anchor heading {heading!r} not found in {path}")
    insert_at = idx + len(marker)
    patched = text[:insert_at] + "\n" + content.rstrip("\n") + "\n" + text[insert_at:]
    path.write_text(patched, encoding="utf-8")


def apply_replace_frontmatter(path: Path, fields: dict[str, str]) -> None:
    if not path.is_file():
        raise RuntimeError(f"Frontmatter patch target missing: {path}")
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        raise RuntimeError(f"Missing YAML frontmatter in {path}")
    end = text.find("\n---\n", 4)
    if end == -1:
        raise RuntimeError(f"Unterminated YAML frontmatter in {path}")
    fm_lines = text[4:end].splitlines()
    out_lines: list[str] = []
    replaced: set[str] = set()
    for line in fm_lines:
        matched_key = None
        for key in fields:
            if line.startswith(f"{key}:"):
                matched_key = key
                break
        if matched_key is not None:
            out_lines.append(f"{matched_key}: {fields[matched_key]}")
            replaced.add(matched_key)
        else:
            out_lines.append(line)
    for key, value in fields.items():
        if key not in replaced:
            out_lines.append(f"{key}: {value}")
    patched = "---\n" + "\n".join(out_lines) + text[end:]
    path.write_text(patched, encoding="utf-8")


def apply_patches(
    bot_home: Path,
    patches: list[dict[str, Any]],
    *,
    dry_run: bool,
    installed_targets: set[str],
) -> int:
    applied = 0
    for idx, patch in enumerate(patches):
        if not isinstance(patch, dict):
            raise ValueError(f"patches[{idx}] must be an object")
        ptype = patch.get("type")
        target, norm_rel = resolve_safe_skills_dst(
            bot_home,
            patch.get("target"),
            label=f"patches[{idx}].target",
            require_subpath=True,
        )
        if dry_run:
            if ptype not in ("injectAfterHeading", "replaceFrontmatter"):
                raise ValueError(f"Unsupported patch type: {ptype!r}")
            applied += 1
            continue

        if norm_rel not in installed_targets:
            raise RuntimeError(
                f"Refusing to patch {norm_rel!r}: patch targets must be files installed under skills/ in this run"
            )

        if ptype == "injectAfterHeading":
            apply_inject_after_heading(target, str(patch["heading"]), str(patch["content"]))
            applied += 1
        elif ptype == "replaceFrontmatter":
            fields = patch.get("fields")
            if not isinstance(fields, dict):
                raise ValueError(f"replaceFrontmatter requires fields object for {norm_rel}")
            apply_replace_frontmatter(target, {str(k): str(v) for k, v in fields.items()})
            applied += 1
        else:
            raise ValueError(f"Unsupported patch type: {ptype!r}")
    return applied


def _copy_extra_mappings(
    src_root: Path,
    bot_home: Path,
    mapping: dict[str, Any],
    *,
    dry_run: bool,
    installed_targets: set[str],
    content_transform: Callable[[str, bytes], tuple[bytes, bool]] | None = None,
) -> tuple[int, int]:
    created = 0
    updated = 0
    for idx, item in enumerate(mapping.get("extraFiles", [])):
        if not isinstance(item, dict):
            raise ValueError(f"extraFiles[{idx}] must be an object")
        src = resolve_safe_src(src_root, item.get("src"), label=f"extraFiles[{idx}].src")
        if not src.is_file() and item.get("fallbackSrc"):
            src = resolve_safe_src(src_root, item.get("fallbackSrc"), label=f"extraFiles[{idx}].fallbackSrc")
        if not src.is_file():
            if item.get("optional"):
                continue
            raise RuntimeError(f"Expected upstream file missing: {item.get('src')}")
        dst, norm_rel = resolve_safe_skills_dst(
            bot_home, item.get("dst"), label=f"extraFiles[{idx}].dst", require_subpath=True
        )
        status = copy_file_if_changed(
            src,
            dst,
            dry_run=dry_run,
            root_real=bot_home,
            content_transform=content_transform,
        )
        installed_targets.add(norm_rel)
        if status == "created":
            created += 1
        elif status == "updated":
            updated += 1

    for idx, item in enumerate(mapping.get("extraDirs", [])):
        if not isinstance(item, dict):
            raise ValueError(f"extraDirs[{idx}] must be an object")
        src = resolve_safe_src(src_root, item.get("src"), label=f"extraDirs[{idx}].src")
        if not src.is_dir() and item.get("fallbackSrc"):
            src = resolve_safe_src(src_root, item.get("fallbackSrc"), label=f"extraDirs[{idx}].fallbackSrc")
        if not src.is_dir():
            if item.get("optional"):
                continue
            raise RuntimeError(f"Expected upstream directory missing: {item.get('src')}")
        dst, _ = resolve_safe_skills_dst(
            bot_home, item.get("dst"), label=f"extraDirs[{idx}].dst", require_subpath=True
        )
        c, u = copy_tree_clean(
            src,
            dst,
            dry_run=dry_run,
            bot_home_for_tracking=bot_home,
            tracked_files=installed_targets,
            content_transform=content_transform,
        )
        created += c
        updated += u
    return created, updated


def apply_install_mapping(
    entry: dict[str, Any],
    src_root: Path,
    bot_home: Path,
    *,
    dry_run: bool,
    keep_manual_only: bool = False,
) -> dict[str, int]:
    """Map fetched upstream source tree strictly into bot_home/skills/ per entry['installMapping']."""
    mapping = entry.get("installMapping")
    if not isinstance(mapping, dict):
        raise ValueError(f"Upstream entry {entry.get('repo')} missing installMapping object")

    mode = str(mapping.get("mode", "generic"))
    if bot_home.is_symlink():
        raise RuntimeError(f"Refusing symlink bot_home directory: {bot_home}")
    bot_home = bot_home.resolve()
    _assert_no_symlink_chain(bot_home, Path("skills"))
    created = 0
    updated = 0
    installed_targets: set[str] = set()
    content_transform = None if keep_manual_only else normalize_upstream_skill_bytes

    if mode == "claude-plugin-skills":
        manifest_rel = mapping.get("pluginManifest", ".claude-plugin/plugin.json")
        manifest_path = resolve_safe_src(src_root, manifest_rel, label="pluginManifest")
        if not manifest_path.is_file():
            raise RuntimeError(f"Upstream manifest missing: {manifest_rel}")
        manifest = load_json(manifest_path)
        raw_skills = manifest.get("skills")
        if not isinstance(raw_skills, list) or not raw_skills:
            raise RuntimeError(f"Upstream manifest has empty skills list: {manifest_rel}")

        promoted_target, _ = resolve_safe_skills_dst(
            bot_home,
            mapping.get("promotedTargetDir", "skills"),
            label="promotedTargetDir",
            require_subpath=False,
        )
        promoted_names: set[str] = set()
        for idx, raw_entry in enumerate(raw_skills):
            if not isinstance(raw_entry, str):
                continue
            rel = raw_entry[2:] if raw_entry.startswith("./") else raw_entry
            skill_src = resolve_safe_src(src_root, rel, label=f"pluginManifest.skills[{idx}]")
            if not skill_src.is_dir() or not (skill_src / "SKILL.md").is_file():
                raise RuntimeError(f"Promoted upstream skill missing SKILL.md: {raw_entry}")
            skill_name = validate_skill_name(skill_src.name, label=f"pluginManifest.skills[{idx}]")
            promoted_names.add(skill_name)
            c, u = copy_tree_clean(
                skill_src,
                promoted_target / skill_name,
                dry_run=dry_run,
                bot_home_for_tracking=bot_home,
                tracked_files=installed_targets,
                content_transform=content_transform,
            )
            created += c
            updated += u

        beta_target_rel = mapping.get("betaTargetDir")
        if beta_target_rel:
            beta_target, _ = resolve_safe_skills_dst(
                bot_home, beta_target_rel, label="betaTargetDir", require_subpath=True
            )
            beta_src = resolve_safe_src(
                src_root, mapping.get("betaSourceDir", "skills/in-progress"), label="betaSourceDir"
            )
            beta_seen: set[str] = set()
            if beta_src.is_dir():
                readme = beta_src / "README.md"
                if readme.is_file() and not readme.is_symlink():
                    st = copy_file_if_changed(
                        readme,
                        beta_target / "README.md",
                        dry_run=dry_run,
                        root_real=bot_home,
                        content_transform=content_transform,
                    )
                    installed_targets.add((beta_target / "README.md").resolve().relative_to(bot_home).as_posix())
                    created += int(st == "created")
                    updated += int(st == "updated")
                for p in sorted(beta_src.iterdir()):
                    if p.is_symlink():
                        continue
                    if p.is_dir() and (p / "SKILL.md").is_file() and p.name not in promoted_names:
                        bname = validate_skill_name(p.name, label="betaSkill")
                        beta_seen.add(bname)
                        c, u = copy_tree_clean(
                            p,
                            beta_target / bname,
                            dry_run=dry_run,
                            bot_home_for_tracking=bot_home,
                            tracked_files=installed_targets,
                            content_transform=content_transform,
                        )
                        created += c
                        updated += u
            for b_idx, bucket in enumerate(mapping.get("betaFallbackBuckets", [])):
                bucket_dir = resolve_safe_src(src_root, bucket, label=f"betaFallbackBuckets[{b_idx}]")
                if not bucket_dir.is_dir():
                    continue
                for p in sorted(bucket_dir.iterdir()):
                    if p.is_symlink():
                        continue
                    if (
                        p.is_dir()
                        and (p / "SKILL.md").is_file()
                        and p.name not in promoted_names
                        and p.name not in beta_seen
                    ):
                        bname = validate_skill_name(p.name, label="betaFallbackSkill")
                        beta_seen.add(bname)
                        c, u = copy_tree_clean(
                            p,
                            beta_target / bname,
                            dry_run=dry_run,
                            bot_home_for_tracking=bot_home,
                            tracked_files=installed_targets,
                            content_transform=content_transform,
                        )
                        created += c
                        updated += u

        c, u = _copy_extra_mappings(
            src_root,
            bot_home,
            mapping,
            dry_run=dry_run,
            installed_targets=installed_targets,
            content_transform=content_transform,
        )
        created += c
        updated += u

    elif mode == "pstack-layout":
        skills_src = resolve_safe_src(
            src_root, mapping.get("skillsSubdir", "skills"), label="skillsSubdir"
        )
        if not skills_src.is_dir():
            raise RuntimeError(f"Upstream skills directory missing: {skills_src}")

        top_skills = [
            validate_skill_name(n, label=f"topLevelSkills[{i}]")
            for i, n in enumerate(mapping.get("topLevelSkills", []))
        ]
        top_set = set(top_skills)
        rename_map = {
            validate_skill_name(k, label="renameSkills key"): validate_skill_name(v, label="renameSkills value")
            for k, v in (mapping.get("renameSkills") or {}).items()
        }
        principles_prefix = str(mapping.get("principlesPrefix", "principle-"))
        principles_target, _ = resolve_safe_skills_dst(
            bot_home,
            mapping.get("principlesTargetDir", "skills/poteto-mode/principles"),
            label="principlesTargetDir",
            require_subpath=True,
        )
        bundle_target, _ = resolve_safe_skills_dst(
            bot_home,
            mapping.get("bundleTargetDir", "skills/poteto-mode/bundle"),
            label="bundleTargetDir",
            require_subpath=True,
        )

        for name in top_skills:
            sdir = resolve_safe_src(skills_src, name, label=f"topLevelSkills.{name}")
            if not sdir.is_dir():
                continue
            dst, _ = resolve_safe_skills_dst(bot_home, f"skills/{name}", label=f"topLevelSkills.{name}")
            c, u = copy_tree_clean(
                sdir,
                dst,
                dry_run=dry_run,
                bot_home_for_tracking=bot_home,
                tracked_files=installed_targets,
                content_transform=content_transform,
            )
            created += c
            updated += u

        for old_name, new_name in rename_map.items():
            sdir = resolve_safe_src(skills_src, old_name, label=f"renameSkills.{old_name}")
            if sdir.is_dir():
                dst, _ = resolve_safe_skills_dst(bot_home, f"skills/{new_name}", label=f"renameSkills.{new_name}")
                c, u = copy_tree_clean(
                    sdir,
                    dst,
                    dry_run=dry_run,
                    bot_home_for_tracking=bot_home,
                    tracked_files=installed_targets,
                    content_transform=content_transform,
                )
                created += c
                updated += u

        for p in sorted(skills_src.iterdir()):
            if p.is_symlink() or not p.is_dir():
                continue
            if p.name in top_set or p.name in rename_map:
                continue
            sname = validate_skill_name(p.name, label="upstreamSkill")
            if principles_prefix and sname.startswith(principles_prefix):
                c, u = copy_tree_clean(
                    p,
                    principles_target / sname,
                    dry_run=dry_run,
                    bot_home_for_tracking=bot_home,
                    tracked_files=installed_targets,
                    content_transform=content_transform,
                )
            else:
                c, u = copy_tree_clean(
                    p,
                    bundle_target / sname,
                    dry_run=dry_run,
                    bot_home_for_tracking=bot_home,
                    tracked_files=installed_targets,
                    content_transform=content_transform,
                )
            created += c
            updated += u

        c, u = _copy_extra_mappings(
            src_root,
            bot_home,
            mapping,
            dry_run=dry_run,
            installed_targets=installed_targets,
            content_transform=content_transform,
        )
        created += c
        updated += u

    elif mode == "generic":
        skills_subdir = mapping.get("skillsDir")
        if skills_subdir:
            skills_src = resolve_safe_src(src_root, skills_subdir, label="skillsDir")
            rename_map = {
                validate_skill_name(k, label="renameSkills key"): validate_skill_name(v, label="renameSkills value")
                for k, v in (mapping.get("renameSkills") or {}).items()
            }
            if not skills_src.is_dir():
                raise RuntimeError(f"Upstream skillsDir missing: {skills_subdir}")
            for p in sorted(skills_src.iterdir()):
                if p.is_symlink():
                    continue
                if p.is_dir() and (p / "SKILL.md").is_file():
                    sname = validate_skill_name(p.name, label="genericSkill")
                    dst_name = rename_map.get(sname, sname)
                    dst, _ = resolve_safe_skills_dst(bot_home, f"skills/{dst_name}", label="genericSkillDst")
                    c, u = copy_tree_clean(
                        p,
                        dst,
                        dry_run=dry_run,
                        bot_home_for_tracking=bot_home,
                        tracked_files=installed_targets,
                        content_transform=content_transform,
                    )
                    created += c
                    updated += u

        for idx, item in enumerate(mapping.get("copyDirs", [])):
            if not isinstance(item, dict):
                raise ValueError(f"copyDirs[{idx}] must be an object")
            src = resolve_safe_src(src_root, item.get("src"), label=f"copyDirs[{idx}].src")
            if not src.is_dir():
                raise RuntimeError(f"Upstream copyDirs source missing: {item.get('src')}")
            dst, _ = resolve_safe_skills_dst(
                bot_home, item.get("dst"), label=f"copyDirs[{idx}].dst", require_subpath=True
            )
            c, u = copy_tree_clean(
                src,
                dst,
                dry_run=dry_run,
                bot_home_for_tracking=bot_home,
                tracked_files=installed_targets,
                content_transform=content_transform,
            )
            created += c
            updated += u

        for idx, item in enumerate(mapping.get("copyFiles", [])):
            if not isinstance(item, dict):
                raise ValueError(f"copyFiles[{idx}] must be an object")
            src = resolve_safe_src(src_root, item.get("src"), label=f"copyFiles[{idx}].src")
            if not src.is_file():
                raise RuntimeError(f"Upstream copyFiles source missing: {item.get('src')}")
            dst, norm_rel = resolve_safe_skills_dst(
                bot_home, item.get("dst"), label=f"copyFiles[{idx}].dst", require_subpath=True
            )
            st = copy_file_if_changed(
                src,
                dst,
                dry_run=dry_run,
                root_real=bot_home,
                content_transform=content_transform,
            )
            installed_targets.add(norm_rel)
            created += int(st == "created")
            updated += int(st == "updated")

        c, u = _copy_extra_mappings(
            src_root,
            bot_home,
            mapping,
            dry_run=dry_run,
            installed_targets=installed_targets,
            content_transform=content_transform,
        )
        created += c
        updated += u
    else:
        raise ValueError(f"Unsupported installMapping.mode: {mode!r}")

    # Guarantee upstream LICENSE is preserved inside skills/ even if extraFiles omitted it.
    has_license_extra = any(
        Path(str(item.get("src", ""))).name.upper().startswith("LICENSE")
        for item in mapping.get("extraFiles", [])
        if isinstance(item, dict)
    )
    if not has_license_extra:
        for candidate_name in ("LICENSE", "LICENSE.md", "LICENSE.txt"):
            lic_src = src_root / candidate_name
            if lic_src.is_file() and not lic_src.is_symlink():
                entry_id = re.sub(r"[^a-zA-Z0-9._-]+", "-", str(entry.get("id") or entry["repo"]))
                dst, norm_rel = resolve_safe_skills_dst(
                    bot_home, f"skills/{entry_id}-LICENSE", label="upstreamLicense", require_subpath=True
                )
                st = copy_file_if_changed(lic_src, dst, dry_run=dry_run, root_real=bot_home)
                installed_targets.add(norm_rel)
                created += int(st == "created")
                updated += int(st == "updated")
                break

    patches_applied = apply_patches(
        bot_home,
        list(mapping.get("patches", [])),
        dry_run=dry_run,
        installed_targets=installed_targets,
    )
    return {"created": created, "updated": updated, "patches": patches_applied}


def print_tools_guidance(tools_path: Path) -> None:
    if not tools_path.is_file():
        return
    data = load_json(tools_path)
    mcp_http = data.get("mcpHttp") or []
    cli_hints = data.get("cliHints") or []
    if not mcp_http and not cli_hints:
        return

    print("\nToolbox Guidance (declarative only; nothing was executed automatically):")
    if mcp_http:
        print("  MCP HTTP endpoints (configure manually if desired):")
        for item in mcp_http:
            name = item.get("name", "unnamed")
            url = item.get("url", "")
            purpose = item.get("purpose", "")
            auth_note = item.get("authNote", "supply any credentials locally via environment or Orca settings")
            print(f"    - {name}: {url}")
            if purpose:
                print(f"      Purpose: {purpose}")
            print(f"      Manual setup hint: orca bot tools add --name {name} --url {url}  ({auth_note})")
    if cli_hints:
        print("  CLI hints (optional companion tools to verify yourself):")
        for item in cli_hints:
            name = item.get("name", item.get("command", "tool"))
            check = item.get("check") or f"{item.get('command', name)} --version"
            req = "required" if item.get("required") else "optional"
            purpose = item.get("purpose", "")
            print(f"    - {name} [{req}] | check: `{check}`")
            if purpose:
                print(f"      {purpose}")


def install_bot(
    slug: str,
    bot_home: Path,
    *,
    repo_root: Path,
    dry_run: bool = False,
    skip_upstream: bool = False,
    force_switch_slug: bool = False,
    keep_manual_only: bool = False,
    upstream_fetcher: Callable[[dict[str, Any], Path], Path] | None = None,
) -> dict[str, Any]:
    if not isinstance(slug, str) or not SLUG_RE.fullmatch(slug):
        raise ValueError(f"Invalid bot slug {slug!r}")
    if bot_home.is_symlink():
        raise RuntimeError(f"Refusing symlink bot_home directory: {bot_home}")
    bot_home_real = bot_home.resolve()

    index = load_bots_index(repo_root)
    entry_meta = next((b for b in index["bots"] if b.get("slug") == slug), None)
    if entry_meta is None:
        known = ", ".join(str(b.get("slug", "")) for b in index["bots"])
        raise KeyError(f"Unknown bot slug {slug!r}. Available: {known}")

    bot_dir = repo_root / str(entry_meta["path"])
    soul_src = bot_dir / "SOUL.md"
    seed_src = bot_dir / "MEMORY.seed.md"
    if not soul_src.is_file() or not seed_src.is_file():
        raise FileNotFoundError(f"Blueprint directory incomplete: {bot_dir}")

    state_path = _assert_no_symlink_chain(bot_home_real, Path(INSTALL_STATE_FILENAME))
    has_state_file = state_path.is_file()
    prev_state: dict[str, Any] = load_json(state_path) if has_state_file else {}
    prev_slug = str(prev_state.get("slug") or "").strip()
    if prev_slug and prev_slug != slug and not force_switch_slug:
        raise RuntimeError(
            f"Target {bot_home} is already installed for slug {prev_slug!r}; "
            f"refusing to mix blueprints by installing {slug!r}. "
            f"Choose a separate --bot-home or pass --force-switch-slug to override."
        )

    new_soul_bytes = soul_src.read_bytes()
    new_soul_sha = sha256_bytes(new_soul_bytes)
    soul_dst = _assert_no_symlink_chain(bot_home_real, Path("SOUL.md"))
    soul_upstream_dst = _assert_no_symlink_chain(bot_home_real, Path("SOUL.upstream.md"))
    memory_dst = _assert_no_symlink_chain(bot_home_real, Path("MEMORY.md"))
    memory_dir = _assert_no_symlink_chain(bot_home_real, Path("memory"))
    skills_dir = _assert_no_symlink_chain(bot_home_real, Path("skills"))

    existing_soul_bytes = soul_dst.read_bytes() if soul_dst.exists() else None
    starter_soul_detected = (
        not has_state_file
        and existing_soul_bytes is not None
        and is_orca_starter_soul(existing_soul_bytes)
    )

    if not has_state_file and existing_soul_bytes is not None and not starter_soul_detected:
        cur_soul_sha = sha256_bytes(existing_soul_bytes)
        if cur_soul_sha != new_soul_sha and not force_switch_slug:
            raise RuntimeError(
                f"Target {bot_home} already contains a manually created SOUL.md without "
                f"{INSTALL_STATE_FILENAME}, and its contents differ from {slug!r}; "
                f"refusing to mix another persona's memory/skills into an existing bot. "
                f"Pass --force-switch-slug to override."
            )

    # When forcing a cross-slug switch, clear prev_soul_sha so existing SOUL.md is safely
    # preserved via SOUL.upstream.md instead of silently clobbered.
    prev_soul_sha = "" if (prev_slug and prev_slug != slug) else str(prev_state.get("soulSha256") or "")

    if not dry_run:
        bot_home_real.mkdir(parents=True, exist_ok=True)
        memory_dir.mkdir(parents=True, exist_ok=True)
        skills_dir.mkdir(parents=True, exist_ok=True)

    # 1. Conflict-safe SOUL.md install / upgrade
    soul_upstream_written = False

    if existing_soul_bytes is None:
        soul_status = "created"
        recorded_soul_sha = new_soul_sha
        if not dry_run:
            _assert_no_symlink_chain(bot_home_real, Path("SOUL.md"))
            soul_dst.write_bytes(new_soul_bytes)
    elif starter_soul_detected:
        soul_status = "replaced-starter"
        recorded_soul_sha = new_soul_sha
        if not dry_run:
            _assert_no_symlink_chain(bot_home_real, Path("SOUL.md"))
            soul_dst.write_bytes(new_soul_bytes)
    else:
        cur_soul_sha = sha256_bytes(existing_soul_bytes)
        if cur_soul_sha == new_soul_sha:
            soul_status = "unchanged"
            recorded_soul_sha = new_soul_sha
        elif prev_soul_sha and cur_soul_sha == prev_soul_sha:
            soul_status = "updated"
            recorded_soul_sha = new_soul_sha
            if not dry_run:
                _assert_no_symlink_chain(bot_home_real, Path("SOUL.md"))
                soul_dst.write_bytes(new_soul_bytes)
        else:
            soul_status = "preserved-conflict"
            recorded_soul_sha = prev_soul_sha
            soul_upstream_written = True
            if not dry_run:
                _assert_no_symlink_chain(bot_home_real, Path("SOUL.upstream.md"))
                soul_upstream_dst.write_bytes(new_soul_bytes)

    # 2. Seed MEMORY.md ONLY if missing or untouched Orca starter template on first install;
    #    never overwrite custom MEMORY.md or touch MEMORY.md on subsequent upgrades.
    if not memory_dst.exists():
        memory_status = "seeded"
        if not dry_run:
            _assert_no_symlink_chain(bot_home_real, Path("MEMORY.md"))
            memory_dst.write_bytes(seed_src.read_bytes())
    elif not has_state_file and is_orca_starter_memory(memory_dst.read_bytes()):
        memory_status = "seeded-over-starter"
        if not dry_run:
            _assert_no_symlink_chain(bot_home_real, Path("MEMORY.md"))
            memory_dst.write_bytes(seed_src.read_bytes())
    else:
        memory_status = "preserved"

    # 3. Copy public memory/*.md files
    memory_stats = {"created": 0, "updated": 0, "unchanged": 0}
    managed_memory: list[str] = []
    src_mem_dir = bot_dir / "memory"
    if src_mem_dir.is_dir():
        for md_file in sorted(src_mem_dir.glob("*.md")):
            if md_file.name.lower() == "corrections.md":
                continue
            st = copy_file_if_changed(
                md_file,
                memory_dir / md_file.name,
                dry_run=dry_run,
                root_real=bot_home_real,
            )
            memory_stats[st] += 1
            managed_memory.append(f"memory/{md_file.name}")

    # 4. Copy original thin adapter skills/
    adapter_created = 0
    adapter_updated = 0
    src_skills_dir = bot_dir / "skills"
    if src_skills_dir.is_dir():
        adapter_created, adapter_updated = copy_tree_clean(
            src_skills_dir,
            skills_dir,
            dry_run=dry_run,
            root_real=bot_home_real,
        )

    # 5. Fetch & map pinned upstream skills (unless --skip-upstream)
    upstream_path = bot_dir / "upstream.json"
    upstream_entries: list[dict[str, Any]] = load_json(upstream_path) if upstream_path.is_file() else []
    upstream_results: list[dict[str, Any]] = []
    fetcher = upstream_fetcher or fetch_upstream_source

    for entry in upstream_entries:
        repo = str(entry.get("repo", ""))
        sha = str(entry.get("sha", ""))
        version = str(entry.get("version", ""))
        fetch_mode = str(entry.get("fetchMode", "tarball"))
        if not SHA_RE.fullmatch(sha):
            raise ValueError(f"Upstream {repo} has invalid non-40-char SHA: {sha!r}")

        if skip_upstream:
            upstream_results.append(
                {"repo": repo, "sha": sha, "version": version, "status": "skipped"}
            )
            continue

        if dry_run:
            upstream_results.append(
                {
                    "repo": repo,
                    "sha": sha,
                    "version": version,
                    "fetchMode": fetch_mode,
                    "status": "planned",
                }
            )
            continue

        with tempfile.TemporaryDirectory(prefix=f"orca-bots-{slug}-") as tmp:
            fetched_root = fetcher(entry, Path(tmp))
            counts = apply_install_mapping(
                entry,
                fetched_root,
                bot_home_real,
                dry_run=False,
                keep_manual_only=keep_manual_only,
            )
            upstream_results.append(
                {
                    "repo": repo,
                    "sha": sha,
                    "version": version,
                    "fetchMode": fetch_mode,
                    "status": "installed",
                    **counts,
                }
            )

    # Re-apply in-repo thin adapter files after upstream extraction so preserveFiles always win.
    if src_skills_dir.is_dir() and not skip_upstream and not dry_run and upstream_entries:
        c2, u2 = copy_tree_clean(
            src_skills_dir,
            skills_dir,
            dry_run=False,
            root_real=bot_home_real,
        )
        adapter_created += c2
        adapter_updated += u2

    # 6. Persist install state
    now_iso = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    new_state = {
        "schemaVersion": 1,
        "slug": slug,
        "installedAt": prev_state.get("installedAt") or now_iso,
        "updatedAt": now_iso,
        "soulSha256": recorded_soul_sha,
        "managedMemoryFiles": managed_memory,
        "upstream": [
            {
                "repo": r["repo"],
                "sha": r["sha"],
                "version": r.get("version", ""),
                "status": r["status"],
            }
            for r in upstream_results
        ],
    }
    if not dry_run:
        _assert_no_symlink_chain(bot_home_real, Path(INSTALL_STATE_FILENAME))
        state_path.write_text(json.dumps(new_state, indent=2) + "\n", encoding="utf-8")

    # 7. Print clean human summary
    mode_tag = "DRY-RUN" if dry_run else "INSTALLED"
    print(f"[{mode_tag}] {slug} -> {bot_home}")
    print(f"  SOUL.md: {soul_status}")
    if soul_upstream_written:
        print(
            "  NOTICE: Local SOUL.md has custom edits and was NOT overwritten. "
            "Review SOUL.upstream.md and merge manually."
        )
        if not recorded_soul_sha:
            print(
                "  HINT: If you replace SOUL.md with SOUL.upstream.md, re-run with "
                "--skip-upstream once so future upgrades track its SHA-256."
            )
    print(f"  MEMORY.md: {memory_status} (protected runtime files untouched)")
    print(
        f"  memory/*.md: +{memory_stats['created']} ~{memory_stats['updated']} "
        f"={memory_stats['unchanged']}"
    )
    print(f"  adapter skills/: +{adapter_created} ~{adapter_updated}")
    for r in upstream_results:
        extra = ""
        if r["status"] == "installed":
            extra = f" (+{r['created']} ~{r['updated']} files, {r['patches']} patches)"
        print(
            f"  upstream {r['repo']}@{r['sha'][:12]} (v{r.get('version', '?')}): "
            f"{r['status']}{extra}"
        )

    print_tools_guidance(bot_dir / "tools.json")

    return {
        "slug": slug,
        "dryRun": dry_run,
        "soulStatus": soul_status,
        "soulUpstreamWritten": soul_upstream_written,
        "memoryStatus": memory_status,
        "memoryStats": memory_stats,
        "adapterCreated": adapter_created,
        "adapterUpdated": adapter_updated,
        "upstream": upstream_results,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Zero-dependency installer and safe upgrader for orca-bots blueprints."
    )
    parser.add_argument("slug", nargs="?", help="Bot slug from bots-index.json (e.g. mattpocockuk, poteto)")
    parser.add_argument("--list", action="store_true", help="List available persona blueprints")
    parser.add_argument("--bot-home", help="Target Orca bot directory (e.g. ~/.orca/bots/<slug>)")
    parser.add_argument("--dry-run", action="store_true", help="Preview install/upgrade without modifying files")
    parser.add_argument("--skip-upstream", action="store_true", help="Skip fetching pinned upstream skill packs")
    parser.add_argument(
        "--force-switch-slug",
        action="store_true",
        help="Allow installing a different bot slug into an existing --bot-home",
    )
    parser.add_argument(
        "--keep-manual-only",
        action="store_true",
        help="Preserve upstream manual-only skill invocation flags instead of stripping them by default",
    )
    parser.add_argument("--repo-root", default=str(default_repo_root()), help="Path to orca-bots repository root")
    args = parser.parse_args(argv)

    repo_root = Path(args.repo_root).expanduser().resolve()

    try:
        if args.list:
            return list_bots(repo_root)

        if not args.slug:
            parser.error("provide a bot <slug> or pass --list")
        if not args.bot_home:
            parser.error("--bot-home is required when installing a bot")

        bot_home = Path(args.bot_home).expanduser()
        install_bot(
            args.slug,
            bot_home,
            repo_root=repo_root,
            dry_run=args.dry_run,
            skip_upstream=args.skip_upstream,
            force_switch_slug=args.force_switch_slug,
            keep_manual_only=args.keep_manual_only,
        )
        return 0
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
