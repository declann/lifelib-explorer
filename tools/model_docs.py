"""Write the model-selection page's *detail* text with an LLM — and review it.

The detail of each model is generated from lifelib's own documentation for
that model (docs page, product spec / implementation notes, docstrings — see
``lifelib_explorer.model_catalog.llm_sources``) via OpenRouter, and lands in
``web/catalog/drafts/<model>.md``. **Drafts never ship.** Only text you have
accepted is moved to ``web/catalog/details/<model>.md`` (committed), which
``web/build_models.py`` puts on the page; git then shows you the change again.

    uv run python tools/model_docs.py status
    uv run python tools/model_docs.py generate [MODEL ...]     # default: models with no detail yet
    uv run python tools/model_docs.py generate --stale          # docs changed since the detail was written
    uv run python tools/model_docs.py generate --dry-run        # prompt sizes + cost estimate, no calls
    uv run python tools/model_docs.py review [MODEL ...]        # read each draft: accept / edit / discard
    uv run python tools/model_docs.py accept MODEL ...          # after reading drafts in your editor
    uv run python tools/model_docs.py discard MODEL ...

The OpenRouter key and model are read from ``secrets.toml`` at the repo root
(gitignored; copy ``secrets.example.toml``) or ``OPENROUTER_API_KEY`` /
``OPENROUTER_MODEL``.
"""

from __future__ import annotations

import argparse
import concurrent.futures as cf
import datetime as dt
import difflib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
from pathlib import Path

import tomllib

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from lifelib_explorer.engine_core import discover_models  # noqa: E402
from lifelib_explorer.lifelib_info import lifelib_version, version_label  # noqa: E402
from lifelib_explorer.model_catalog import (  # noqa: E402
    CODE_CAP,
    DETAILS_DIR,
    DRAFTS_DIR,
    PROMPT_CAP,
    _front_matter,
    _repo,
    code_sources,
    llm_sources,
    model_key,
    sources_digest,
    static_entry,
    write_detail,
)

LIBRARIES = ROOT / "lifelib" / "lifelib" / "libraries"
SECRETS = ROOT / "secrets.toml"
DEFAULT_MODEL = "anthropic/claude-sonnet-5.5"
API = "https://openrouter.ai/api/v1/chat/completions"

SYSTEM = """You write short, accurate catalogue descriptions of actuarial models from \
lifelib, an open-source library of Python life-insurance models. You use ONLY the \
documentation and formula code you are given: if they don't say something, leave it \
out. Never invent numbers, regulations, formulas, features or limitations. Keep the \
sources' terminology. Output GitHub-flavoured Markdown only."""

PROMPT = """Write the catalogue entry for the lifelib model `{key}`{title}.
Library: {lib} ({category}). Market: {market}.

Readers are actuaries deciding which model to explore. Aim for 150-260 words. Use \
these `###` sections, in this order, and leave a section out only if the sources say \
nothing for it:

### What it models
### How it projects
(time step and horizon, new business or in-force, one model point at a time or \
vectorised over all points, deterministic or stochastic)
### Key inputs and assumptions
### Outputs
### Worth knowing
(simplifications, limitations, how it relates to other lifelib models)

Short bullet points are fine. Put cell, space and file names in `backticks`, and only \
if they appear in the sources. No title, no preamble, no closing remarks, no links.

Facts measured by running the model in the explorer (reliable, use if relevant):
{facts}

The documentation says what the model is meant to do; the formula code (modelx \
cells, docstrings removed) is what it actually computes. Describe from the \
documentation and use the code to confirm and make specifics concrete (time step, \
horizon, which cells produce the results). If the two disagree, describe what the \
code does and say so in "Worth knowing".

=== DOCUMENTATION (lifelib docs for this model) ===
{sources}

=== FORMULA CODE ===
{code}"""


# ------------------------------------------------------------------ config


def config() -> dict:
    cfg: dict = {}
    if SECRETS.is_file():
        cfg = tomllib.loads(SECRETS.read_text()).get("openrouter", {})
    key = os.environ.get("OPENROUTER_API_KEY") or cfg.get("api_key") or ""
    model = os.environ.get("OPENROUTER_MODEL") or cfg.get("model") or DEFAULT_MODEL
    return {"api_key": key.strip(), "model": model.strip(),
            "max_tokens": int(cfg.get("max_tokens", 1400)),
            "temperature": float(cfg.get("temperature", 0.2)),
            "workers": int(cfg.get("workers", 4))}


# ------------------------------------------------------------------ models


def entries() -> dict[str, tuple]:
    """``{key: (ModelInfo, static_entry)}`` for every *supported* model."""
    out = {}
    for info in discover_models(LIBRARIES):
        e = static_entry(info, LIBRARIES)
        if e["supported"]:
            out[model_key(info)] = (info, e)
    return out


def profiles() -> dict:
    """Measured facts from the last web build (optional)."""
    mf = ROOT / "web" / "dist" / "manifest.json"
    if not mf.is_file():
        return {}
    try:
        return {m["name"]: m.get("profile") or {} for m in json.loads(mf.read_text())["models"]}
    except (ValueError, KeyError):
        return {}


def facts(prof: dict) -> str:
    if not prof or "points" not in prof:
        return "(not available)"
    bits = [f"- {prof['points']} sample model points, {prof['fields']} fields each",
            f"- {prof['steps']} projection steps in result_cf",
            f"- present-value results: {'yes' if prof.get('has_pv') else 'no (cash flows only)'}",
            f"- {'vectorised over model points' if prof.get('vectorised') else 'one model point per projection'}"]
    if prof.get("inforce"):
        bits.append("- sample points include policies already in force (duration > 0)")
    if prof.get("stochastic"):
        bits.append("- driven by stochastic scenarios")
    return "\n".join(bits)


def _pack(srcs: list[tuple[str, str]], cap: int) -> str:
    body, used = [], 0
    for label, text in srcs:
        room = cap - used
        if room <= 2000:
            body.append(f"--- {label} --- [omitted: over the size limit]")
            continue
        chunk = text if len(text) <= room else text[:room] + "\n[… truncated]"
        body.append(f"--- {label} ---\n{chunk}")
        used += len(chunk)
    return "\n\n".join(body)


def all_sources(info) -> list[tuple[str, str]]:
    """Docs + code — what the prompt is built from (and what staleness hashes)."""
    return llm_sources(info, _repo(LIBRARIES.resolve())) + code_sources(info)


def build_prompt(key: str, info, e: dict, prof: dict) -> tuple[str, list[tuple[str, str]]]:
    docs = llm_sources(info, _repo(LIBRARIES.resolve()))
    code = code_sources(info)
    srcs = docs + code
    title = f" ({e['title']})" if e.get("title") else ""
    prompt = PROMPT.format(key=key, title=title, lib=e["lib"], category=e["category"],
                           market=e["market"] or "generic", facts=facts(prof),
                           sources=_pack(docs, PROMPT_CAP), code=_pack(code, CODE_CAP))
    return prompt, srcs


# ------------------------------------------------------------------ status


def detail_state(key: str, srcs_sha: str | None = None) -> dict:
    d, f = DETAILS_DIR / f"{key}.md", DRAFTS_DIR / f"{key}.md"
    st = {"detail": d.is_file(), "draft": f.is_file(), "stale": False}
    if d.is_file() and srcs_sha:
        meta, _ = _front_matter(d.read_text(encoding="utf-8"))
        st["stale"] = meta.get("sources_sha") not in (None, srcs_sha)
    return st


def cmd_status(args) -> int:
    es = entries()
    rows, n = [], {"detail": 0, "draft": 0, "stale": 0}
    for key, (info, _e) in sorted(es.items()):
        st = detail_state(key, sources_digest(all_sources(info)))
        for k in n:
            n[k] += st[k]
        if args.all or not st["detail"] or st["draft"] or st["stale"]:
            rows.append(f"  {key:22} {'reviewed' if st['detail'] else '—':9} "
                        f"{'draft waiting' if st['draft'] else '':14} {'STALE' if st['stale'] else ''}")
    print(f"{len(es)} supported models: {n['detail']} reviewed details, "
          f"{n['draft']} drafts awaiting review, {n['stale']} stale")
    print("\n".join(rows) if rows else "  (all models have a reviewed, current detail)")
    cfg = config()
    print(f"\nOpenRouter: model {cfg['model']}, key {'set' if cfg['api_key'] else 'MISSING — edit secrets.toml'}")
    return 0


# ---------------------------------------------------------------- generate


def call_openrouter(cfg: dict, prompt: str) -> tuple[str, dict]:
    body = json.dumps({
        "model": cfg["model"],
        "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": prompt}],
        "temperature": cfg["temperature"],
        "max_tokens": cfg["max_tokens"],
        "usage": {"include": True},
    }).encode()
    req = urllib.request.Request(API, data=body, method="POST", headers={
        "Authorization": f"Bearer {cfg['api_key']}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://github.com/declann/lifelib-explorer",
        "X-Title": "lifelib Explorer model docs",
    })
    try:
        with urllib.request.urlopen(req, timeout=300) as r:  # noqa: S310 (fixed https host)
            data = json.loads(r.read())
    except urllib.error.HTTPError as exc:
        raise RuntimeError(f"HTTP {exc.code}: {exc.read()[:400].decode(errors='replace')}") from None
    if "error" in data:
        raise RuntimeError(str(data["error"])[:400])
    text = (data["choices"][0]["message"].get("content") or "").strip()
    if not text:
        raise RuntimeError("empty response")
    return text, data.get("usage") or {}


def cmd_generate(args) -> int:
    cfg = config()
    if args.model:
        cfg["model"] = args.model
    es, profs = entries(), profiles()
    unknown = [k for k in args.models if k not in es]
    if unknown:
        print(f"unknown or unsupported model(s): {', '.join(unknown)}")
        return 2
    keys = args.models or sorted(es)
    jobs = []
    for key in keys:
        info, e = es[key]
        srcs_sha = sources_digest(all_sources(info))
        st = detail_state(key, srcs_sha)
        explicit = bool(args.models) or args.force
        if not explicit and st["draft"]:
            continue
        if not explicit and st["detail"] and not (args.stale and st["stale"]):
            continue
        if args.stale and not args.models and not st["stale"]:
            continue
        jobs.append((key, info, e))
    if not jobs:
        print("nothing to generate (try: status, or name models / --force)")
        return 0
    prompts = {k: build_prompt(k, info, e, profs.get(k, {})) for k, info, e in jobs}
    chars = sum(len(p) for p, _ in prompts.values())
    print(f"{len(jobs)} model(s), ~{chars // 4:,} prompt tokens with {cfg['model']}")
    if args.dry_run:
        for k, (p, srcs) in prompts.items():
            print(f"  {k:22} {len(p) // 4:>7,} tokens  ← {'; '.join(lbl for lbl, _ in srcs)}")
        return 0
    if not cfg["api_key"]:
        print(f"No OpenRouter key: put it in {SECRETS.relative_to(ROOT)} (see secrets.example.toml) "
              "or set OPENROUTER_API_KEY.")
        return 2
    ver = version_label(lifelib_version(LIBRARIES))

    def run(key: str):
        prompt, srcs = prompts[key]
        text, usage = call_openrouter(cfg, prompt)
        meta = {
            "model": key,
            "generated_by": f"{cfg['model']} via OpenRouter",
            "generated": dt.date.today().isoformat(),
            "lifelib": ver,
            "sources": "; ".join(lbl for lbl, _ in srcs),
            "sources_sha": sources_digest(srcs),
        }
        write_detail(DRAFTS_DIR / f"{key}.md", meta, text)
        return key, usage

    failed, cost = [], 0.0
    with cf.ThreadPoolExecutor(max(1, cfg["workers"])) as ex:
        futs = {ex.submit(run, k): k for k in prompts}
        for f in cf.as_completed(futs):
            k = futs[f]
            try:
                _, usage = f.result()
                cost += float(usage.get("cost") or 0)
                print(f"  draft {k:22} {usage.get('prompt_tokens', '?')} in / "
                      f"{usage.get('completion_tokens', '?')} out")
            except Exception as exc:  # noqa: BLE001
                failed.append(k)
                print(f"  FAILED {k}: {exc}")
    print(f"\n{len(prompts) - len(failed)} draft(s) in {DRAFTS_DIR.relative_to(ROOT)}/"
          + (f", ${cost:.2f}" if cost else "") + (f"; failed: {', '.join(failed)}" if failed else ""))
    print("Nothing is published until you review it:  uv run python tools/model_docs.py review")
    return 1 if failed else 0


# ------------------------------------------------------------------ review


def _accept(key: str) -> None:
    src = DRAFTS_DIR / f"{key}.md"
    meta, body = _front_matter(src.read_text(encoding="utf-8"))
    meta["reviewed"] = dt.date.today().isoformat()
    write_detail(DETAILS_DIR / f"{key}.md", meta, body)
    src.unlink()


def _drafts(keys: list[str]) -> list[str]:
    have = sorted(p.stem for p in DRAFTS_DIR.glob("*.md")) if DRAFTS_DIR.is_dir() else []
    return [k for k in (keys or have) if k in have]


def _edit(path: Path) -> None:
    editor = os.environ.get("VISUAL") or os.environ.get("EDITOR") or next(
        (e for e in ("nano", "vim", "vi") if shutil.which(e)), None)
    if not editor:
        print(f"  no $EDITOR — edit {path} yourself, then run: accept {path.stem}")
        return
    subprocess.call([*editor.split(), str(path)])


def cmd_review(args) -> int:
    keys = _drafts(args.models)
    if not keys:
        print("no drafts to review (generate some first)")
        return 0
    es = entries()
    for i, key in enumerate(keys, 1):
        draft = DRAFTS_DIR / f"{key}.md"
        while draft.is_file():
            meta, body = _front_matter(draft.read_text(encoding="utf-8"))
            e = es.get(key, (None, {}))[1]
            print("\n" + "=" * 78)
            print(f"[{i}/{len(keys)}] {key}  {e.get('title') or ''}")
            print(f"  summary (lifelib's own): {e.get('summary') or '—'}")
            print(f"  sources: {meta.get('sources', '?')}")
            print(f"  by {meta.get('generated_by', '?')} on {meta.get('generated', '?')} — {meta.get('lifelib', '')}")
            for d in e.get("docs") or []:
                print(f"  check against: {d['url']}")
            print("-" * 78)
            old = DETAILS_DIR / f"{key}.md"
            if old.is_file():
                _, prev = _front_matter(old.read_text(encoding="utf-8"))
                diff = list(difflib.unified_diff(prev.splitlines(), body.splitlines(),
                                                 "published", "draft", lineterm=""))
                print("\n".join(diff) if diff else "(identical to the published detail)")
            else:
                print(body)
            print("-" * 78)
            ans = input("[a]ccept  [e]dit  [d]iscard  [s]kip  [q]uit > ").strip().lower()[:1]
            if ans == "a":
                _accept(key)
                print(f"  accepted → {(DETAILS_DIR / f'{key}.md').relative_to(ROOT)}")
            elif ans == "e":
                _edit(draft)
            elif ans == "d":
                draft.unlink()
                print("  discarded")
            elif ans == "q":
                return 0
            else:
                break
    left = _drafts([])
    print(f"\n{len(left)} draft(s) still waiting." if left else "\nAll drafts reviewed.")
    print("Then: git diff web/catalog/details  →  commit  →  rebuild the web.")
    return 0


def cmd_accept(args) -> int:
    keys = _drafts(args.models)
    missing = sorted(set(args.models) - set(keys))
    for k in keys:
        _accept(k)
        print(f"accepted {k}")
    if missing:
        print(f"no draft for: {', '.join(missing)}")
    return 1 if missing else 0


def cmd_discard(args) -> int:
    for k in _drafts(args.models):
        (DRAFTS_DIR / f"{k}.md").unlink()
        print(f"discarded {k}")
    return 0


def cmd_prompt(args) -> int:
    es = entries()
    info, e = es[args.model]
    prompt, _ = build_prompt(args.model, info, e, profiles().get(args.model, {}))
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, dir="/tmp") as f:
        f.write(SYSTEM + "\n\n" + prompt)
    print(f"{len(prompt):,} chars → {f.name}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("status", help="which models have reviewed / draft / stale details")
    p.add_argument("--all", action="store_true", help="list every model")
    p.set_defaults(fn=cmd_status)
    p = sub.add_parser("generate", help="write drafts with the LLM (never published directly)")
    p.add_argument("models", nargs="*")
    p.add_argument("--stale", action="store_true", help="regenerate details whose docs changed")
    p.add_argument("--force", action="store_true", help="also models that already have a detail/draft")
    p.add_argument("--model", help="OpenRouter model id (overrides secrets.toml)")
    p.add_argument("--dry-run", action="store_true", help="show prompt sizes, call nothing")
    p.set_defaults(fn=cmd_generate)
    p = sub.add_parser("review", help="read each draft and accept / edit / discard it")
    p.add_argument("models", nargs="*")
    p.set_defaults(fn=cmd_review)
    p = sub.add_parser("accept", help="publish drafts you have read")
    p.add_argument("models", nargs="+")
    p.set_defaults(fn=cmd_accept)
    p = sub.add_parser("discard", help="delete drafts")
    p.add_argument("models", nargs="+")
    p.set_defaults(fn=cmd_discard)
    p = sub.add_parser("prompt", help="write one model's full prompt to a file (to inspect it)")
    p.add_argument("model")
    p.set_defaults(fn=cmd_prompt)
    args = ap.parse_args()
    return args.fn(args)


if __name__ == "__main__":
    raise SystemExit(main())
