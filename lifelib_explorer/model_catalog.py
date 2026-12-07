"""The model catalogue behind the web app's model-selection page.

Build-time only (``web/build_models.py``, ``tools/model_docs.py``, desktop
tooltips) — never shipped to Pyodide. For every discovered model it gathers,
from the lifelib checkout:

- **static facts** (:func:`static_entry`): market, product type, product title,
  a short **summary** written by lifelib's authors (model docstring, else the
  docs page's overview, else the library index's one-liner), the lifelib.io
  **docs** page, and the docs' own **diagrams**;
- a **profile** (:func:`profile_models`): load + compute the first model point
  once — points, cells, PV or cashflows only, projection length, compute time,
  in-force / stochastic hints and a small cashflow **thumbnail** series.
  Cached by the model zip and engine hash, so rebuilds are quick;
- the **description** (:func:`read_detail`): LLM-written from the model's
  docs and code, ``web/catalog/details/<key>.md``; shown as "not reviewed"
  unless its front matter has a ``reviewed:`` date. See ``tools/model_docs.py``.
"""

from __future__ import annotations

import ast
import hashlib
import json
import re
from pathlib import Path

from .engine_core import ModelInfo, library_category, model_packages, unsupported_reason

DOCS_BASE = "https://lifelib.io/"
ROOT = Path(__file__).resolve().parent.parent
CATALOG_DIR = ROOT / "web" / "catalog"
DETAILS_DIR = CATALOG_DIR / "details"
#: the exact prompt each description was generated from (linked from the page)
PROMPTS_DIR = CATALOG_DIR / "prompts"

MARKETS = {"uslib": "US", "uklib": "UK", "jplib": "JP", "frlib": "FR", "delib": "DE", "krlib": "KR"}
MARKET_NAMES = {"US": "United States", "UK": "United Kingdom", "JP": "Japan", "FR": "France",
                "DE": "Germany", "KR": "Korea", "": "Generic"}

#: (label, pattern) — first match on "<product dir> <model name> <product title>"
PRODUCT_TYPES = (
    ("With-profits", r"with.?profits"),
    ("Protection & health", r"medical|cancer|critical|\bci\b|ci_|ltc|care|pflege|dependance|"
                            r"disab|berufs|income.protection|\bip_|obseques|funeral|emprunteur|child"),
    ("Universal life", r"universal|\b(i|v)?ul\b|ulsg|_ul_|\bul_|iul_|vul_"),
    ("Term", r"term|risikoleben|temporaire"),
    ("Whole life", r"whole|\bwol\b|wol_"),
    ("Endowment", r"endowment|kapitalleben"),
    ("Annuity", r"annuit|rente|pension|spia|\bdia\b|dia_|myga|fia_|rila|riester|basis|sofort"),
    ("Savings & unit-linked", r"savings|cashvalue|assurance.vie|unit.linked|ulb|eurocroissance|"
                              r"per_|\buc_|uc_fr"),
)

_ROLE = re.compile(r"(?::[\w:.-]+:|\{[\w:.-]+\})`~?\.?([^`<]+?)(?:\s*<[^>]+>)?`")
_MDLINK = re.compile(r"\[([^\]]+)\]\([^)]+\)")
_LIT = re.compile(r"``([^`]+)``")
_TICK = re.compile(r"`([^`<]+?)(?:\s*<[^>]+>)?`_*")
_EMPH = re.compile(r"\*\*([^*]+)\*\*|\*([^*\s][^*]*)\*")


def model_key(info: ModelInfo) -> str:
    """Key used by the manifest / zips (Past Libraries are all named ``model``)."""
    return info.name if info.name != "model" else info.library


def _repo(libraries: Path) -> Path | None:
    for d in (libraries, *libraries.parents):
        if (d / "lifelib" / "__init__.py").is_file() and (d / "doc" / "source").is_dir():
            return d
    return None


def clean_markup(text: str) -> str:
    """reST / MyST inline markup → plain text, whitespace collapsed."""
    text = _ROLE.sub(lambda m: m.group(1).split(".")[-1], text)
    text = _MDLINK.sub(r"\1", text)
    text = _LIT.sub(r"\1", text)
    text = _TICK.sub(r"\1", text)
    text = _EMPH.sub(lambda m: m.group(1) or m.group(2), text)
    return re.sub(r"\s+", " ", text).strip()


def _paragraphs(text: str) -> list[str]:
    """Prose paragraphs: no headings/underlines, directives, tables, lists, code."""
    out = []
    for block in re.split(r"\n\s*\n", text):
        lines = [ln for ln in block.strip().splitlines() if ln.strip()]
        if not lines:
            continue
        first = lines[0].lstrip()
        if (first.startswith(("..", ":", "#", "```", "|", ">>>", "* ", "- ", "+-", "=", "Attributes:"))
                or re.fullmatch(r"[=\-^~*#`]{3,}", lines[-1].strip())
                or lines[0].startswith((" ", "\t"))):
            continue
        out.append(" ".join(ln.strip() for ln in lines))
    return out


def _shorten(text: str, limit: int = 320) -> str:
    if len(text) <= limit:
        return text
    cut = text[:limit]
    end = max(cut.rfind(". "), cut.rfind("。"))
    return cut[: end + 1] if end > 80 else cut.rsplit(" ", 1)[0] + " …"


def _docstring(path: Path) -> str:
    try:
        return ast.get_docstring(ast.parse(path.read_text(encoding="utf-8"))) or ""
    except (OSError, SyntaxError, ValueError):
        return ""


def doc_page(info: ModelInfo, repo: Path) -> Path | None:
    """The model's own page under ``doc/source`` (``<key>.rst|md``), if any."""
    key = model_key(info)
    docs = repo / "doc" / "source"
    lib_rel = Path(info.path).resolve().relative_to(repo / "lifelib" / "libraries")
    cands = [docs / "libraries" / lib_rel / f"{key}.rst", docs / "libraries" / lib_rel / f"{key}.md",
             docs / "libraries" / lib_rel.parent / f"{key}.rst",
             docs / "libraries" / lib_rel.parent / f"{key}.md",
             docs / "projects" / f"{key}.rst"]
    return next((c for c in cands if c.is_file()), None)


def library_index(info: ModelInfo, repo: Path) -> Path | None:
    lib = Path(info.path).resolve().relative_to(repo / "lifelib" / "libraries").parts[0]
    d = repo / "doc" / "source" / "libraries" / lib
    return next((p for p in (d / "index.rst", d / "index.md") if p.is_file()), None)


def doc_url(page: Path | None, repo: Path) -> str | None:
    if page is None:
        return None
    rel = page.relative_to(repo / "doc" / "source").with_suffix(".html")
    return DOCS_BASE + rel.as_posix()


def _product_dir(info: ModelInfo) -> Path | None:
    p = Path(info.path).resolve()
    return p.parent if p.parent.parent.name == "products" else None


def product_title(info: ModelInfo, repo: Path) -> str | None:
    """``Level Premium Term Life`` — the reference library's product page H1."""
    pdir = _product_dir(info)
    if pdir is None:
        return None
    rel = pdir.relative_to(repo / "lifelib" / "libraries")
    idx = repo / "doc" / "source" / "libraries" / rel / "index.md"
    if idx.is_file():
        for ln in idx.read_text(encoding="utf-8").splitlines():
            if ln.startswith("# "):
                return ln[2:].strip()
    return None


def _overview(page: Path) -> str | None:
    text = page.read_text(encoding="utf-8")
    m = re.search(r"^Overview\s*\n[-=^~]{3,}\s*\n(.*?)(?=\n\S[^\n]*\n[-=^~]{3,}\s*\n|\Z)", text, re.S | re.M)
    paras = _paragraphs(m.group(1) if m else text)
    return paras[0] if paras else None


def _index_line(info: ModelInfo, repo: Path) -> str | None:
    """``CashValue_ME_EX1   The example model for savings_example1.ipynb``."""
    idx = library_index(info, repo)
    if idx is None:
        return None
    key = re.escape(model_key(info))
    m = re.search(rf"^\s+(?::mod:`[^`]*`|{key})\s{{2,}}(\S.*)$", idx.read_text(encoding="utf-8"), re.M)
    return m.group(1).strip() if m else None


def summary(info: ModelInfo, repo: Path) -> tuple[str | None, str | None]:
    """(summary, where it came from) — lifelib's own words, never generated."""
    ds = _docstring(Path(info.path) / "__init__.py")
    paras = _paragraphs(ds)
    if paras:
        return _shorten(clean_markup(paras[0])), "model docstring"
    page = doc_page(info, repo)
    if page is not None:
        ov = _overview(page)
        if ov:
            return _shorten(clean_markup(ov)), "lifelib docs"
    line = _index_line(info, repo)
    if line:
        return _shorten(clean_markup(line)), "library index"
    return None, None


_IMG = re.compile(r"^\.\. (?:figure|image):: (\S+)|!\[[^\]]*\]\(([^)\s]+)\)", re.M)


def doc_images(page: Path | None, repo: Path) -> list[str]:
    """Image paths (relative to ``doc/source``) the model's docs page shows."""
    if page is None:
        return []
    docs = repo / "doc" / "source"
    out = []
    for m in _IMG.finditer(page.read_text(encoding="utf-8")):
        ref = m.group(1) or m.group(2)
        p = (docs / ref.lstrip("/")) if ref.startswith("/") else (page.parent / ref)
        try:
            rel = p.resolve().relative_to(docs.resolve()).as_posix()
        except ValueError:
            continue
        if p.is_file() and p.suffix.lower() in (".png", ".jpg", ".jpeg", ".svg", ".gif") and rel not in out:
            out.append(rel)
    return out


def product_type(info: ModelInfo, title: str | None) -> str:
    if library_category(info) == "Past Libraries":
        return "Past library"
    pdir = _product_dir(info)
    hay = " ".join(x for x in (pdir.name if pdir else "", info.name, title or "") if x).lower()
    for label, pat in PRODUCT_TYPES:
        if re.search(pat, hay):
            return label
    return "Other"


# -------------------------------------------------------------- LLM sources

#: per-file cap (characters) when feeding docs to the LLM; docs budget; the
#: model's formula code gets its own budget so it never crowds out the docs.
#: Code is sent with its cell docstrings and comments, so the largest models
#: (the US *_SEC ones, ~250 k chars) need a big budget: ~100 k tokens/prompt.
SOURCE_CAP = 45_000
PROMPT_CAP = 140_000
CODE_CAP = 300_000
_INCLUDE = re.compile(r"^```\{include\}\s+(\S+)\s*\n```|^\.\. include:: (\S+)", re.M)
_AUTOMOD = re.compile(r"^\.\. automodule:: (\S+)|^```\{automodule\}\s+(\S+)", re.M)


def _resolve_page(page: Path, repo: Path, depth: int = 0) -> str:
    """A docs page with its ``{include}``s inlined and ``automodule``s replaced
    by the module docstring (which is where the reference libraries' text is)."""
    text = page.read_text(encoding="utf-8")
    if depth > 2:
        return text

    def inc(m: re.Match) -> str:
        ref = m.group(1) or m.group(2)
        p = (repo / "doc" / "source" / ref.lstrip("/")) if ref.startswith("/") else (page.parent / ref)
        try:
            return _resolve_page(p.resolve(), repo, depth + 1) if p.is_file() else ""
        except OSError:
            return ""

    def auto(m: re.Match) -> str:
        mod = (m.group(1) or m.group(2)).split(".")
        p = repo / "lifelib" / "libraries" / Path(*mod) / "__init__.py"
        return _docstring(p) if p.is_file() else ""

    return _AUTOMOD.sub(auto, _INCLUDE.sub(inc, text))


def llm_sources(info: ModelInfo, repo: Path) -> list[tuple[str, str]]:
    """``[(label, text)]`` of lifelib's docs for this model (the formula code
    is :func:`code_sources`). Order = priority: later ones get truncated
    first — model docstring, docs page, space docstrings, then the long
    product spec / implementation notes / technical notes."""
    out: list[tuple[str, str]] = []
    docs = repo / "doc" / "source"
    mdir = Path(info.path)
    ds = _docstring(mdir / "__init__.py")
    if ds:
        out.append((f"{model_key(info)} model docstring", ds))
    page = doc_page(info, repo)
    if page is not None:
        out.append((f"docs page {page.relative_to(docs).as_posix()}", _resolve_page(page, repo)))
    # space docstrings: what each space is for (short, always useful)
    for sp in sorted(p for p in mdir.iterdir() if (p / "__init__.py").is_file()):
        d = _docstring(sp / "__init__.py")
        if d:
            out.append((f"space {sp.name} docstring", d))
    pdir = _product_dir(info)
    if pdir is not None:
        sec = info.name.endswith("_SEC")
        for name in ("product-spec.md", "model-sec.md" if sec else "model.md", "technical-notes.md"):
            p = pdir / name
            if p.is_file():
                out.append((f"product docs {name}", p.read_text(encoding="utf-8")))
    if page is None:
        idx = library_index(info, repo)
        if idx is not None:
            out.append((f"library index {idx.relative_to(docs).as_posix()}", idx.read_text(encoding="utf-8")))
    seen, uniq = set(), []
    for label, text in out:
        h = hashlib.sha1(text.encode()).hexdigest()
        if text.strip() and h not in seen:
            seen.add(h)
            uniq.append((label, text[:SOURCE_CAP]))
    return uniq


def strip_module_docstring(src: str) -> str:
    """The formula module verbatim — cell docstrings and comments included —
    minus only its *module* docstring, which the docs part of the prompt
    already carries ("model/space … docstring"). Cut by source lines, so
    nothing else changes."""
    try:
        body = ast.parse(src).body
    except SyntaxError:
        return src
    if (body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant)
            and isinstance(body[0].value.value, str)):
        lines = src.splitlines(keepends=True)
        return "".join(lines[: body[0].lineno - 1] + lines[body[0].end_lineno:])
    return src


def code_sources(info: ModelInfo) -> list[tuple[str, str]]:
    """``[(label, code)]``: every space's formulas and references as written —
    cell docstrings and comments included — what the model actually computes."""
    mdir = Path(info.path)
    out = []
    for p in sorted(mdir.rglob("__init__.py")):
        rel = p.parent.relative_to(mdir)
        if any(part in ("__pycache__", "tests") for part in rel.parts):
            continue
        name = ".".join(rel.parts) or model_key(info)
        try:
            code = strip_module_docstring(p.read_text(encoding="utf-8")).strip()
        except OSError:
            continue
        if code and code != "pass":
            out.append((f"code: {'space ' + name if rel.parts else 'model ' + name} (with cell docstrings and comments)", code))
    return out


def sources_digest(sources: list[tuple[str, str]]) -> str:
    h = hashlib.sha256()
    for label, text in sources:
        h.update(label.encode() + b"\0" + text.encode() + b"\0")
    return h.hexdigest()[:16]


# ------------------------------------------------------------- static entry


def static_entry(info: ModelInfo, libraries: Path) -> dict:
    repo = _repo(Path(libraries).resolve())
    key = model_key(info)
    lib_rel = Path(info.path).resolve()
    out = {
        "name": key,
        "library": info.library,
        "label": info.label,
        "category": library_category(info),
        "supported": unsupported_reason(info) is None,
        "reason": unsupported_reason(info),
        "packages": model_packages(info.path),
    }
    lib = None
    if repo is not None:
        lib = lib_rel.relative_to(repo / "lifelib" / "libraries").parts[0]
    out["lib"] = lib or info.library
    out["market"] = MARKETS.get(lib or "", "")
    pdir = _product_dir(info)
    out["product"] = pdir.name if pdir else None
    if repo is None:
        out.update(title=None, summary=None, summary_source=None, docs=None, images=[],
                   product_type=product_type(info, None))
        return out
    title = product_title(info, repo)
    page = doc_page(info, repo)
    s, src = summary(info, repo)
    docs = []
    if page is not None:
        docs.append({"label": "Model docs", "url": doc_url(page, repo)})
    if pdir is not None:
        rel = pdir.relative_to(repo / "lifelib" / "libraries")
        idx = repo / "doc" / "source" / "libraries" / rel / "index.md"
        if idx.is_file():
            docs.append({"label": "Product docs", "url": doc_url(idx, repo)})
    if not docs:
        idx = library_index(info, repo)
        if idx is not None:
            docs.append({"label": f"{lib} library docs", "url": doc_url(idx, repo)})
    out.update(title=title, summary=s, summary_source=src, docs=docs,
               images=doc_images(page, repo), product_type=product_type(info, title))
    return out


# ------------------------------------------------------------------ details


def _front_matter(text: str) -> tuple[dict, str]:
    if not text.startswith("---\n"):
        return {}, text
    end = text.find("\n---\n", 4)
    if end < 0:
        return {}, text
    meta = {}
    for ln in text[4:end].splitlines():
        if ":" in ln:
            k, v = ln.split(":", 1)
            meta[k.strip()] = v.strip()
    return meta, text[end + 5:].lstrip("\n")


def write_detail(path: Path, meta: dict, body: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    head = "".join(f"{k}: {v}\n" for k, v in meta.items())
    path.write_text(f"---\n{head}---\n\n{body.strip()}\n", encoding="utf-8")


def read_detail(key: str, directory: Path = DETAILS_DIR) -> dict | None:
    """``{"markdown", "meta"}`` of a model's description, or None."""
    p = directory / f"{key}.md"
    if not p.is_file():
        return None
    meta, body = _front_matter(p.read_text(encoding="utf-8"))
    return {"markdown": body, "meta": meta}


# ------------------------------------------------------------------ profile

#: bump when the profile's shape changes (invalidates the cache)
PROFILE_VERSION = 6
#: thumbnail resolution: models with up to this many steps are shown exactly
THUMB_POINTS = 160


def _downsample(ys: list[float], n: int = THUMB_POINTS) -> list[float]:
    """Bucket means over whole numbers of steps. The thumbnail draws each
    value as a step (a cash flow is the flow over its period) and a bucket
    mean keeps the bucket's total. The bucket size divides or is a multiple
    of 12, so monthly models with annual flows (premiums, anniversaries)
    don't beat against the buckets (720 steps / 4.5 did)."""
    if len(ys) <= n:
        return ys
    need = len(ys) / n
    k = next(c for c in (1, 2, 3, 4, 6, 12, 24, 36, 48, 60, 120, 240, len(ys)) if c >= need)
    return [sum(ys[i:i + k]) / len(ys[i:i + k]) for i in range(0, len(ys), k)]


_NOT_FLOW = re.compile(
    r"asset.?share|account|\bav\b|^av_|_av\b|fund.?value|unit.?(price|fund)|^units|reserve|"
    r"balance|smooth|bonus.?(rate|reserve)|^pols|policies|in.?force|\bif\b|_if$|sum.?assured|"
    r"discount|^disc|rate$|factor|ratio|age$|duration|count|^cv_|_pp$|^crd$", re.I)


def _sig(x: float) -> float:
    return float(f"{x:.4g}")


def profile_model(path: str) -> dict:
    """Load + compute the first point (run in a worker process)."""
    import time
    import warnings

    import numpy as np

    from .engine_core import ModelSession

    warnings.filterwarnings("ignore")
    s = ModelSession()
    t0 = time.perf_counter()
    info = s.load(path)
    t_load = time.perf_counter() - t0
    tbl = info["model_point_table"]
    t0 = time.perf_counter()
    r = s.compute(0, {})
    t_compute = time.perf_counter() - t0
    cf, pv = r["result_cf"], r["result_pv"]
    names = {e["name"] for e in info["cells_index"]}
    inforce = False
    for c in ("duration_mth", "duration", "duration_m", "policy_duration"):
        if c in tbl.columns:
            try:
                inforce = inforce or bool((tbl[c].astype(float).fillna(0) > 0).any())
            except (TypeError, ValueError):
                pass
    # scenario-driven: vectorised over scenarios (scen_index / scen_size > 1) or
    # a scenario parameter (Past Libraries' ScenID); CashValue_ME has scen_id = 1 only
    try:
        scen_size = int(getattr(s._target, "scen_size", 1) or 1)
    except (TypeError, ValueError):
        scen_size = 1
    stochastic = "scen_index" in names or scen_size > 1
    thumb = None
    if cf is not None and len(cf) > 1:
        num = cf.select_dtypes("number")
        # flows only: result_cf often carries balances / counts too (asset
        # share, account value, reserves, policies in force), which dwarf the
        # flows and aren't cash flows
        flows = [c for c in num.columns if not _NOT_FLOW.search(str(c))]
        num = num[flows] if flows else num
        if len(num.columns):
            sums = num.abs().sum().sort_values(ascending=False)
            net = [c for c in num.columns if "net" in str(c).lower()]
            cols = (net[:1] + [c for c in sums.index if c not in net])[:3]
            thumb = {"n": len(cf), "lines": [
                {"label": str(c), "y": [_sig(v) for v in _downsample(
                    [0.0 if not np.isfinite(x) else float(x) for x in num[c].to_numpy()])]}
                for c in cols]}
    return {
        "points": len(tbl),
        "fields": len(tbl.columns),
        "cells": len(info["cells_index"]),
        "has_pv": pv is not None,
        "cf_columns": [str(c) for c in cf.columns][:30] if cf is not None else [],
        "steps": len(cf) if cf is not None else 0,
        "load_s": round(t_load, 2),
        "compute_s": round(t_compute, 2),
        "vectorised": not s._parameterized,
        "positional": s._positional,
        "inforce": inforce,
        "stochastic": stochastic,
        "thumb": thumb,
    }


def _profile_job(args: tuple[str, str]) -> tuple[str, dict]:
    key, path = args
    try:
        return key, profile_model(path)
    except Exception as exc:  # noqa: BLE001 — reported, not fatal for the build
        return key, {"error": f"{type(exc).__name__}: {str(exc).splitlines()[0][:200]}"}


def profile_models(items: list[tuple[str, str, Path]], cache: Path, workers: int = 4,
                   log=print) -> dict[str, dict]:
    """``{key: profile}`` for ``[(key, model_path, zip_path)]``; cached under
    *cache* by model-zip + engine hash. Runs uncached ones in a process pool
    (spawned: each modelx model gets a clean interpreter)."""
    import concurrent.futures as cf
    import multiprocessing as mp

    engine = (Path(__file__).parent / "engine_core.py").read_bytes()
    here = Path(__file__).read_bytes()
    cache.mkdir(parents=True, exist_ok=True)
    out, todo, digests = {}, [], {}
    for key, path, zpath in items:
        h = hashlib.sha256(zpath.read_bytes() + engine + here + str(PROFILE_VERSION).encode()).hexdigest()[:20]
        digests[key] = h
        f = cache / f"{key}-{h}.json"
        if f.is_file():
            out[key] = json.loads(f.read_text())
        else:
            todo.append((key, path))
    if todo:
        log(f"  profiling {len(todo)} models ({workers} processes; cached afterwards) …")
        with cf.ProcessPoolExecutor(workers, mp_context=mp.get_context("spawn")) as ex:
            for key, prof in ex.map(_profile_job, todo):
                out[key] = prof
                if "error" not in prof:
                    (cache / f"{key}-{digests[key]}.json").write_text(json.dumps(prof))
                else:
                    log(f"    {key}: {prof['error']}")
    return out
