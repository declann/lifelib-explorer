"""Which lifelib the models come from, and what changed in its recent releases.

Read from the lifelib checkout (``lifelib/__init__.py`` and git), never by
importing lifelib — it isn't installed. Used by the desktop app at start-up
and by ``web/build_models.py``, which writes the result into
``manifest.json`` for the web app. Everything degrades to "unknown" without
git or tags (e.g. a shallow CI checkout): callers get ``None``/``[]``.
"""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

from .engine_core import SIBLING_INPUT_SUFFIXES, ModelInfo

#: how many releases (newest first) the change log covers
RELEASES_SHOWN = 6
_TAG = re.compile(r"^v\d+\.\d+\.\d+$")
#: files in a model dir that don't affect what it computes
_IGNORED_PARTS = {"tests", "_research", "__pycache__", ".ipynb_checkpoints"}
_IGNORED_SUFFIXES = {".md", ".rst", ".ipynb", ".png"}
#: commits that by convention don't change results (docstring typo fixes etc.)
_IGNORED_SUBJECT = re.compile(r"^(DOC|DOCS|TST|TEST|MAINT|STY|STYLE|CI)\b", re.I)


def _git(repo: Path, *args: str) -> str | None:
    try:
        r = subprocess.run(
            ["git", "-C", str(repo), *args],
            capture_output=True, text=True, timeout=30, check=True,
        )
        return r.stdout
    except Exception:
        return None


def _checkout_root(libraries: Path) -> Path | None:
    """The lifelib repo dir (holding ``lifelib/__init__.py``) above *libraries*."""
    for d in (libraries, *libraries.parents):
        if (d / "lifelib" / "__init__.py").is_file():
            return d
    return None


def lifelib_version(libraries: str | Path) -> dict:
    """``{"version": "0.17.6", "commit": "5de8cd6", "tag": "v0.17.6"}`` for the
    checkout holding *libraries*; ``tag`` only if HEAD is exactly a release."""
    libraries = Path(libraries).resolve()
    out: dict = {"version": None, "commit": None, "tag": None}
    repo = _checkout_root(libraries)
    if repo is None:
        return out
    m = re.search(
        r"^VERSION\s*=\s*\(([\d,\s]+)\)", (repo / "lifelib" / "__init__.py").read_text(), re.M
    )
    if m:
        out["version"] = ".".join(x.strip() for x in m.group(1).split(",") if x.strip())
    commit = _git(repo, "rev-parse", "--short", "HEAD")
    out["commit"] = commit.strip() if commit else None
    tags = _git(repo, "tag", "--points-at", "HEAD") or ""
    out["tag"] = next((t for t in tags.split() if _TAG.match(t)), None)
    return out


def version_label(v: dict | None) -> str:
    """``lifelib 0.17.6 (5de8cd6)``; ``""`` when nothing is known."""
    if not v or not (v.get("version") or v.get("commit")):
        return ""
    s = f"lifelib {v.get('version') or '?'}"
    return f"{s} ({v['commit']})" if v.get("commit") else s


def _model_for(path: str, dirs: dict[str, str], parents: dict[str, list[str]]):
    """Map a changed repo path to the model keys it affects (and whether it is
    an input file *beside* the model dirs rather than inside one)."""
    p = Path(path)
    if any(part in _IGNORED_PARTS for part in p.parts) or p.suffix in _IGNORED_SUFFIXES:
        return [], False
    for anc in p.parents:
        key = dirs.get(anc.as_posix())
        if key:
            return [key], False
    # Reference libraries keep input CSVs next to the model dirs
    if p.suffix in SIBLING_INPUT_SUFFIXES:
        return parents.get(p.parent.as_posix(), []), True
    return [], False


def model_changes(libraries: str | Path, models: list[ModelInfo], key=None) -> list[dict]:
    """Per-release model changes for the last :data:`RELEASES_SHOWN` releases,
    newest first, plus unreleased commits if HEAD is past the newest tag::

        [{"tag": "v0.17.6", "date": "2026-12-06",
          "models": {key: {"status": "new"|"changed", "notes": [subject, …]}}}]

    *key* maps a ModelInfo to the key used in the result (default: its name).
    A model is ``new`` in the release that added its ``_system.json``;
    otherwise ``changed`` when its formulas/data or its sibling inputs were
    modified (an input file merely *added* beside it — e.g. the ``_sec.csv``
    tables of the new SEC models — doesn't count). Notes are the commit
    subjects; merges and DOC/TST/MAINT commits are skipped.
    """
    libraries = Path(libraries).resolve()
    repo = _checkout_root(libraries)
    if repo is None:
        return []
    key = key or (lambda info: info.name)
    dirs: dict[str, str] = {}
    parents: dict[str, list[str]] = {}
    for info in models:
        rel = Path(info.path).resolve().relative_to(repo).as_posix()
        dirs[rel] = key(info)
        parents.setdefault(Path(rel).parent.as_posix(), []).append(key(info))

    out_tags = _git(repo, "for-each-ref", "--sort=-creatordate",
                    "--format=%(refname:short) %(creatordate:short)", "refs/tags")
    if not out_tags:
        return []
    tags = [ln.split() for ln in out_tags.splitlines() if _TAG.match(ln.split()[0])]
    head = (_git(repo, "rev-parse", "HEAD") or "").strip()
    # only releases HEAD contains (a checkout behind a newer tag ignores it)
    tags = [t for t in tags if _git(repo, "merge-base", "--is-ancestor", t[0], "HEAD") is not None]
    if not tags:
        return []
    newest = (_git(repo, "rev-list", "-n1", tags[0][0]) or "").strip()
    ranges: list[tuple[str, str, str, str]] = []  # (label, date, from, to)
    if head and head != newest:
        date = (_git(repo, "log", "-1", "--format=%cs", "HEAD") or "").strip()
        ranges.append(("unreleased", date, tags[0][0], "HEAD"))
    for i, (tag, date) in enumerate(tags[:RELEASES_SHOWN]):
        if i + 1 < len(tags):
            ranges.append((tag, date, tags[i + 1][0], tag))

    libs = libraries.relative_to(repo).as_posix()
    releases = []
    for label, date, a, b in ranges:
        log = _git(repo, "log", "--no-merges", "--format=%x00%s", "--name-status",
                   f"{a}..{b}", "--", libs)
        if log is None:
            continue
        found: dict[str, dict] = {}
        for chunk in log.split("\x00")[1:]:
            lines = chunk.strip("\n").splitlines()
            subject, files = (lines[0] if lines else ""), lines[1:]
            if _IGNORED_SUBJECT.match(subject):
                continue
            for ln in files:
                parts = ln.split("\t")
                if len(parts) < 2:
                    continue
                status, path = parts[0][0], parts[-1]
                keys, beside = _model_for(path, dirs, parents)
                if beside and status != "M":
                    continue
                for k in keys:
                    e = found.setdefault(k, {"status": "changed", "notes": []})
                    if status == "A" and Path(path).name == "_system.json":
                        e["status"] = "new"
                    if subject and subject not in e["notes"]:
                        e["notes"].append(subject)
        releases.append({"tag": label, "date": date, "models": found})
    return releases


def model_badges(releases: list[dict]) -> dict[str, str]:
    """``{key: "new in 0.17.6"}`` / ``"changed in 0.17.6"`` — the newest
    release that touched each model, ``new`` winning within the window."""
    out: dict[str, str] = {}
    for rel in reversed(releases):  # oldest first, newer releases overwrite
        ver = rel["tag"].lstrip("v")
        for k, e in rel["models"].items():
            if out.get(k, "").startswith("new") and e["status"] != "new":
                continue
            out[k] = f"{e['status']} in {ver}"
    return out
