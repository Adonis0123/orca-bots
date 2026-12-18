#!/usr/bin/env python3
"""Shared deterministic hygiene, path-containment, and credential-scanning rules.

Used by scripts/check_hygiene.py and scripts/export_public.py (Python 3.9+ stdlib only).
Contains zero maintainer-specific host paths, ports, or usernames; optional private
patterns can be supplied via --extra-deny-file or ORCA_BOTS_EXTRA_DENY_FILE.
"""

from __future__ import annotations

import sys

sys.dont_write_bytecode = True

import fnmatch
import os
import re
import urllib.parse
from pathlib import Path
from typing import Any

SLUG_RE = re.compile(r"\A[a-z0-9-]+\Z")
SHA_RE = re.compile(r"\A[0-9a-f]{40}\Z")
REPO_RE = re.compile(r"\A[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+\Z")
SKILL_NAME_RE = re.compile(r"\A[A-Za-z0-9][A-Za-z0-9._-]*\Z")

EXTRA_DENY_ENV_VAR = "ORCA_BOTS_EXTRA_DENY_FILE"

PROTECTED_RUNTIME_BASENAMES_LOWER = {
    "memory.md",
    "bot.json",
    "agents.md",
    "claude.md",
    "soul.md",
    ".orca-bots-install.json",
}

DENIED_BASENAMES_LOWER = {
    "bot.json",
    "agents.md",
    "claude.md",
    "memory.md",
    "corrections.md",
    "persona-sources.json",
    "persona-upstream.json",
    "sync.md",
    ".ds_store",
    ".orca-bots-install.json",
    ".env",
}

DENIED_GLOBS_LOWER = (
    "*-sync-log.md",
    "imported-*.md",
    ".env.*",
    "*.pyc",
    "*.pyo",
)

DENIED_BINARY_EXTS_LOWER = {
    ".png",
    ".jpg",
    ".jpeg",
    ".webp",
    ".gif",
    ".bmp",
    ".ico",
    ".tiff",
    ".heic",
    ".pdf",
    ".zip",
    ".tar",
    ".gz",
    ".sqlite",
    ".db",
}

DENIED_PATH_PARTS_LOWER = {
    "journal",
    "__pycache__",
    ".git",
    ".agents",
    ".claude",
}

EXEMPT_EMAIL_DOMAINS_LOWER = {
    "example.com",
    "example.org",
    "example.net",
    "example.invalid",
    "test.invalid",
    "localhost.invalid",
    "users.noreply.github.com",
    "noreply.github.com",
}

SENSITIVE_QUERY_KEYS_LOWER = {
    "token",
    "key",
    "secret",
    "api_key",
    "apikey",
    "access_token",
    "auth",
    "auth_token",
    "password",
    "passwd",
    "pwd",
    "client_secret",
    "private_key",
    "sig",
    "signature",
    "x-amz-signature",
    "x-amz-credential",
    "x-amz-security-token",
}

URL_CANDIDATE_RE = re.compile(
    r"\b[a-z][a-z0-9+.\-]*://[^\s\"'<>)\]`]+",
    re.IGNORECASE,
)

EMAIL_CANDIDATE_RE = re.compile(
    r"(?<![A-Za-z0-9._%+\-/@])[A-Za-z0-9._%+\-]+@([A-Za-z0-9.\-]+\.[A-Za-z]{2,})\b"
)

SECRET_TOKEN_RE = re.compile(
    r"(?:\bsk-proj-[A-Za-z0-9_-]{16,}"  # hygiene-pattern
    r"|\bsk-ant-[A-Za-z0-9_-]{16,}"  # hygiene-pattern
    r"|\bsk-[A-Za-z0-9_-]{16,}"  # hygiene-pattern
    r"|\bsk_live_[A-Za-z0-9]{16,}"  # hygiene-pattern
    r"|\brk_live_[A-Za-z0-9]{16,}"  # hygiene-pattern
    r"|\bgh[pousr]_[A-Za-z0-9]{20,}"  # hygiene-pattern
    r"|\bgithub_pat_[A-Za-z0-9_]{20,}"  # hygiene-pattern
    r"|\bxox[baprs]-[A-Za-z0-9-]{10,}"  # hygiene-pattern
    r"|\bAKIA[0-9A-Z]{16}\b"  # hygiene-pattern
    r"|\bAIza[0-9A-Za-z_-]{35}\b"  # hygiene-pattern
    r"|-----BEGIN (?:RSA |EC |OPENSSH |DSA |PGP )?PRIVATE KEY-----)"  # hygiene-pattern
)

CONTENT_SENSITIVE_RULES: list[tuple[str, re.Pattern[str]]] = [
    ("macOS absolute path", re.compile(r"/Users/")),  # hygiene-pattern
    ("Linux home path", re.compile(r"/home/")),  # hygiene-pattern
    ("Windows user path", re.compile(r"C:\\Users\\")),  # hygiene-pattern
    ("Private docs path", re.compile(r"~/docs/")),  # hygiene-pattern
    ("Private coding workspace path", re.compile(r"~/coding/")),  # hygiene-pattern
    ("Localhost/sub-localhost port", re.compile(r"(?:[a-z0-9-]+\.)?localhost:\d+", re.IGNORECASE)),  # hygiene-pattern
    ("Loopback port", re.compile(r"\b(?:127\.0\.0\.1|0\.0\.0\.0):\d+|\[::1\]:\d+")),  # hygiene-pattern
    ("Personal LaunchAgent bundle id", re.compile(r"\bcom\.[a-z0-9_-]+\.(?:job|agent|schedule|local)\.", re.IGNORECASE)),  # hygiene-pattern
    ("Local ops note", re.compile(r"\bLocal ops\b")),  # hygiene-pattern
    ("Inter-agent local marker", re.compile(r"from:\s*another agent")),  # hygiene-pattern
    ("Bearer auth token", re.compile(r"\bBearer\s+\S+")),  # hygiene-pattern
    ("Hardcoded secret token prefix", SECRET_TOKEN_RE),  # hygiene-pattern
]

ALWAYS_SENSITIVE_RULES: list[tuple[str, re.Pattern[str]]] = [
    ("Hardcoded secret token prefix", SECRET_TOKEN_RE),  # hygiene-pattern
    ("Real macOS user path", re.compile(r"/Users/[A-Za-z0-9._-]+/")),  # hygiene-pattern
    ("Real Linux user path", re.compile(r"/home/[A-Za-z0-9._-]+/")),  # hygiene-pattern
]


def is_within(path: Path, root: Path) -> bool:
    return path == root or root in path.parents


def is_denied_relpath(rel_posix: str) -> str | None:
    """Return denial reason if rel_posix matches any case-folded forbidden file/dir/ext."""
    raw = str(rel_posix).replace("\\", "/")
    if not raw or raw.startswith("/") or "\x00" in raw:
        return "unsafe path"
    path = Path(raw)
    if path.is_absolute() or any(part in ("..", "") or ":" in part for part in path.parts):
        return "unsafe relative path"
    for part in path.parts:
        if part.lower() in DENIED_PATH_PARTS_LOWER:
            return f"denied directory component: {part}"
    name_lower = path.name.lower()
    if name_lower in DENIED_BASENAMES_LOWER:
        return f"denied filename (case-folded): {path.name}"
    for pattern in DENIED_GLOBS_LOWER:
        if fnmatch.fnmatchcase(name_lower, pattern):
            return f"denied filename pattern ({pattern}): {path.name}"
    if path.suffix.lower() in DENIED_BINARY_EXTS_LOWER:
        return f"denied binary/image extension: {path.suffix}"
    return None


def assert_no_symlink_under_root(
    root_real: Path,
    rel_posix: str,
    *,
    must_exist: bool = False,
) -> Path:
    """Validate rel_posix stays under root_real with zero symlink components along the path."""
    raw = str(rel_posix).replace("\\", "/")
    if not raw or raw.startswith("/") or "\x00" in raw:
        raise ValueError(f"Unsafe relative path: {rel_posix!r}")
    parts = Path(raw).parts
    if not parts or any(part in ("..", ".", "") or ":" in part for part in parts):
        raise ValueError(f"Unsafe relative path segments: {rel_posix!r}")

    cur = root_real
    for part in parts:
        cur = cur / part
        if cur.is_symlink():
            raise ValueError(f"Refusing symlink component in path: {cur}")
        if cur.exists():
            resolved = cur.resolve()
            if not is_within(resolved, root_real):
                raise ValueError(f"Path escapes root directory {root_real}: {cur} -> {resolved}")

    if must_exist and not cur.exists():
        raise FileNotFoundError(f"Expected path not found: {cur}")

    final_resolved = cur.resolve()
    if not is_within(final_resolved, root_real):
        raise ValueError(f"Resolved path escapes root directory {root_real}: {final_resolved}")
    return cur


def load_extra_deny_patterns(extra_deny_file: Path | str | None = None) -> list[tuple[str, re.Pattern[str]]]:
    """Load optional maintainer-local regex denylist from flag or ORCA_BOTS_EXTRA_DENY_FILE."""
    raw_path = extra_deny_file or os.environ.get(EXTRA_DENY_ENV_VAR, "").strip()
    if not raw_path:
        return []
    path = Path(raw_path).expanduser().resolve()
    if not path.is_file():
        raise FileNotFoundError(f"Extra deny file not found: {path}")

    patterns: list[tuple[str, re.Pattern[str]]] = []
    for idx, raw_line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        try:
            rx = re.compile(line, re.IGNORECASE)
        except re.error as exc:
            raise ValueError(f"Invalid regex in extra deny file {path}:{idx}: {exc}") from exc
        patterns.append((f"extra-deny rule ({path.name}:{idx})", rx))
    return patterns


def scan_url_credentials(line: str) -> list[str]:
    """Parse URLs via urllib.parse.urlsplit to detect embedded credentials, local hosts, and secret params."""
    hits: list[str] = []
    for match in URL_CANDIDATE_RE.finditer(line):
        url = match.group(0).rstrip(".,;:!?")
        try:
            parsed = urllib.parse.urlsplit(url)
        except ValueError:
            continue

        if parsed.username or parsed.password:
            hits.append("URL embedded username/password credentials")

        host = (parsed.hostname or "").lower()
        if host in ("localhost", "127.0.0.1", "0.0.0.0", "::1") or host.endswith(".localhost"):
            if parsed.port is not None or host != "localhost":
                hits.append(f"local host URL ({host})")

        for raw_qs in (parsed.query, parsed.fragment):
            if not raw_qs:
                continue
            for key, val in urllib.parse.parse_qsl(raw_qs, keep_blank_values=True):
                if key.lower() in SENSITIVE_QUERY_KEYS_LOWER and val.strip():
                    hits.append(f"URL sensitive parameter ({key})")
    return hits


def scan_emails(line: str) -> list[str]:
    """Flag personal and corporate emails while exempting obvious placeholder/noreply domains."""
    hits: list[str] = []
    for match in EMAIL_CANDIDATE_RE.finditer(line):
        domain = match.group(1).lower().rstrip(".")
        if domain in EXEMPT_EMAIL_DOMAINS_LOWER or domain.endswith(".example.com"):
            continue
        hits.append(f"non-example email address (@{domain})")
    return hits


def scan_text_lines(
    rel_posix: str,
    text: str,
    *,
    slug: str | None = None,
    extra_patterns: list[tuple[str, re.Pattern[str]]] | None = None,
    allow_pattern_marker: bool = False,
    allow_fixture_marker: bool = False,
) -> list[str]:
    """Scan UTF-8 text line by line against all hygiene, secret, email, and URL rules."""
    errors: list[str] = []
    extra = extra_patterns or []

    for line_no, line in enumerate(text.splitlines(), start=1):
        line_exempt_generic = (
            (allow_pattern_marker and "# hygiene-pattern" in line)
            or (allow_fixture_marker and "# hygiene-test-fixture" in line)
        )

        if line_exempt_generic:
            for label, rx in ALWAYS_SENSITIVE_RULES:
                if rx.search(line):
                    errors.append(f"{rel_posix}:{line_no}: forbidden {label}")
            continue

        for label, rx in CONTENT_SENSITIVE_RULES:
            if rx.search(line):
                errors.append(f"{rel_posix}:{line_no}: forbidden {label}")
        for label, rx in extra:
            if rx.search(line):
                errors.append(f"{rel_posix}:{line_no}: forbidden {label}")
        for url_hit in scan_url_credentials(line):
            errors.append(f"{rel_posix}:{line_no}: forbidden {url_hit}")
        for email_hit in scan_emails(line):
            errors.append(f"{rel_posix}:{line_no}: forbidden {email_hit}")

        if slug == "mattpocockuk" and "\u2014" in line:
            errors.append(
                f"{rel_posix}:{line_no}: forbidden Unicode em-dash (U+2014) in bots/mattpocockuk/"
            )

    return errors


def _validate_safe_relpath_str(raw: Any, *, label: str, allow_empty: bool = False) -> list[str]:
    if not isinstance(raw, str):
        return [f"{label} must be a string"]
    cleaned = raw.replace("\\", "/")
    if cleaned == "":
        return [] if allow_empty else [f"{label} must be a non-empty relative path"]
    if cleaned.startswith("/") or "\x00" in cleaned:
        return [f"{label} must be a relative path (no leading slash): {raw!r}"]
    parts = Path(cleaned).parts
    if not parts or any(p in ("..", ".") or ":" in p for p in parts):
        return [f"{label} contains unsafe path segments: {raw!r}"]
    return []


def _validate_skills_dst_str(raw: Any, *, label: str, require_subpath: bool = False) -> list[str]:
    errs = _validate_safe_relpath_str(raw, label=label, allow_empty=False)
    if errs:
        return errs
    parts = Path(str(raw).replace("\\", "/")).parts
    if parts[0].lower() != "skills":
        return [f"{label} must target under 'skills/' only: {raw!r}"]
    if require_subpath and len(parts) < 2:
        return [f"{label} must target a file/subdir inside 'skills/': {raw!r}"]
    for part in parts:
        if part.lower() in PROTECTED_RUNTIME_BASENAMES_LOWER or part.lower() in DENIED_BASENAMES_LOWER:
            return [f"{label} targets forbidden/protected filename {part!r}: {raw!r}"]
    return []


def validate_upstream_mapping_static(prefix: str, mapping: dict[str, Any]) -> list[str]:
    """Static validator for upstream.json installMapping & patches path safety."""
    errors: list[str] = []
    mode = str(mapping.get("mode", "generic"))
    if mode not in ("claude-plugin-skills", "pstack-layout", "generic"):
        errors.append(f"{prefix}.mode invalid: {mode!r}")

    for src_key in ("pluginManifest", "betaSourceDir", "skillsSubdir", "skillsDir"):
        if src_key in mapping and mapping[src_key] is not None:
            errors.extend(_validate_safe_relpath_str(mapping[src_key], label=f"{prefix}.{src_key}"))

    for idx, bucket in enumerate(mapping.get("betaFallbackBuckets") or []):
        errors.extend(_validate_safe_relpath_str(bucket, label=f"{prefix}.betaFallbackBuckets[{idx}]"))

    for dst_dir_key in ("promotedTargetDir", "betaTargetDir", "principlesTargetDir", "bundleTargetDir"):
        if dst_dir_key in mapping and mapping[dst_dir_key] is not None:
            errors.extend(
                _validate_skills_dst_str(mapping[dst_dir_key], label=f"{prefix}.{dst_dir_key}", require_subpath=False)
            )

    for idx, name in enumerate(mapping.get("topLevelSkills") or []):
        if not isinstance(name, str) or not SKILL_NAME_RE.fullmatch(name) or name.lower() in PROTECTED_RUNTIME_BASENAMES_LOWER:
            errors.append(f"{prefix}.topLevelSkills[{idx}] invalid skill name: {name!r}")

    rename_map = mapping.get("renameSkills") or {}
    if not isinstance(rename_map, dict):
        errors.append(f"{prefix}.renameSkills must be an object")
    else:
        for old_name, new_name in rename_map.items():
            for tag, val in (("key", old_name), ("value", new_name)):
                if not isinstance(val, str) or not SKILL_NAME_RE.fullmatch(val) or val.lower() in PROTECTED_RUNTIME_BASENAMES_LOWER:
                    errors.append(f"{prefix}.renameSkills {tag} invalid skill name: {val!r}")

    for list_key in ("extraFiles", "extraDirs", "copyFiles", "copyDirs"):
        entries = mapping.get(list_key) or []
        if not isinstance(entries, list):
            errors.append(f"{prefix}.{list_key} must be a list")
            continue
        for idx, item in enumerate(entries):
            if not isinstance(item, dict):
                errors.append(f"{prefix}.{list_key}[{idx}] must be an object")
                continue
            errors.extend(_validate_safe_relpath_str(item.get("src"), label=f"{prefix}.{list_key}[{idx}].src"))
            if item.get("fallbackSrc") is not None:
                errors.extend(
                    _validate_safe_relpath_str(item.get("fallbackSrc"), label=f"{prefix}.{list_key}[{idx}].fallbackSrc")
                )
            errors.extend(
                _validate_skills_dst_str(
                    item.get("dst"),
                    label=f"{prefix}.{list_key}[{idx}].dst",
                    require_subpath=True,
                )
            )

    for idx, rel in enumerate(mapping.get("preserveFiles") or []):
        errors.extend(_validate_skills_dst_str(rel, label=f"{prefix}.preserveFiles[{idx}]", require_subpath=True))

    patches = mapping.get("patches") or []
    if not isinstance(patches, list):
        errors.append(f"{prefix}.patches must be a list")
    else:
        for idx, patch in enumerate(patches):
            if not isinstance(patch, dict):
                errors.append(f"{prefix}.patches[{idx}] must be an object")
                continue
            ptype = patch.get("type")
            if ptype not in ("injectAfterHeading", "replaceFrontmatter"):
                errors.append(f"{prefix}.patches[{idx}].type invalid: {ptype!r}")
            errors.extend(
                _validate_skills_dst_str(
                    patch.get("target"),
                    label=f"{prefix}.patches[{idx}].target",
                    require_subpath=True,
                )
            )

    return errors
