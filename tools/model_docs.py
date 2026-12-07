"""Write the model page's *description* text with an LLM; review it if you like.

Each model's description is generated from lifelib's documentation **and
formula code** for that model (see ``lifelib_explorer.model_catalog``) via
OpenRouter and written to ``web/catalog/details/<model>.md`` (committed),
which ``web/build_models.py`` puts on the model page **labelled "LLM
generated · not reviewed"**. Reviewing is optional: ``review`` lets you read
each one and stamp it reviewed (the label then says so), edit or delete it.
A regenerated description is unreviewed again.

    uv run python tools/model_docs.py status
    uv run python tools/model_docs.py generate                 # models with no description, or whose docs/code changed
    uv run python tools/model_docs.py generate MODEL ...       # (re)generate exactly these
    uv run python tools/model_docs.py generate --all           # regenerate every model
    uv run python tools/model_docs.py generate --dry-run        # prompt sizes, no calls
    uv run python tools/model_docs.py review [MODEL ...]        # read unreviewed ones: mark reviewed / edit / delete
    uv run python tools/model_docs.py mark-reviewed MODEL ...   # after reading them in your editor
    uv run python tools/model_docs.py unreview MODEL ...
    uv run python tools/model_docs.py delete MODEL ...
    uv run python tools/model_docs.py prompt MODEL               # write one model's prompt to a file
    uv run python tools/model_docs.py record-prompts             # backfill prompts/ for older descriptions

Every generation records the exact prompt it sent in ``web/catalog/prompts/
<model>.txt`` (committed); the model page links to it.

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
    PROMPT_CAP,
    PROMPTS_DIR,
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
cells, with their docstrings and comments) is what it actually computes. Describe from the \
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


def _meta(key: str) -> dict | None:
    p = DETAILS_DIR / f"{key}.md"
    return _front_matter(p.read_text(encoding="utf-8"))[0] if p.is_file() else None


def detail_state(key: str, srcs_sha: str | None = None) -> dict:
    meta = _meta(key)
    st = {"detail": meta is not None, "reviewed": bool(meta and meta.get("reviewed")), "stale": False}
    if meta is not None and srcs_sha:
        st["stale"] = meta.get("sources_sha") not in (None, srcs_sha)
    return st


def cmd_status(args) -> int:
    es = entries()
    rows, n = [], {"detail": 0, "reviewed": 0, "stale": 0}
    for key, (info, _e) in sorted(es.items()):
        st = detail_state(key, sources_digest(all_sources(info)))
        for k in n:
            n[k] += st[k]
        if args.all or not st["detail"] or not st["reviewed"] or st["stale"]:
            what = "reviewed" if st["reviewed"] else "not reviewed" if st["detail"] else "—"
            rows.append(f"  {key:22} {what:13} {'STALE' if st['stale'] else ''}")
    print(f"{len(es)} supported models: {n['detail']} with a description "
          f"({n['reviewed']} reviewed, {n['detail'] - n['reviewed']} not), "
          f"{len(es) - n['detail']} without, {n['stale']} stale")
    print("\n".join(rows) if rows else "  (every model has a reviewed, current description)")
    cfg = config()
    print(f"\nOpenRouter: model {cfg['model']}, key {'set' if cfg['api_key'] else 'MISSING — edit secrets.toml'}")
    return 0


# ---------------------------------------------------------------- generate


#: completion tokens per description (150–260 words of Markdown ≈ 450–650
#: tokens; the two first ones came out at ~2.8 k chars ≈ 700 tokens)
EST_OUTPUT_TOKENS = 750


def pricing(model: str) -> dict | None:
    """OpenRouter's public price list for *model*: ``{"prompt", "completion",
    "overrides"}`` in $/token, or None (offline / unknown id)."""
    try:
        with urllib.request.urlopen("https://openrouter.ai/api/v1/models", timeout=20) as r:  # noqa: S310
            data = json.loads(r.read())["data"]
    except (OSError, ValueError, KeyError):
        return None
    m = next((x for x in data if x.get("id") == model), None)
    return m.get("pricing") if m else None


def estimate(prices: dict, prompt_tokens: int, out_tokens: int = EST_OUTPUT_TOKENS) -> float:
    """$ for one call, honouring long-prompt price tiers (``overrides``)."""
    p = {"prompt": prices.get("prompt"), "completion": prices.get("completion")}
    for o in sorted(prices.get("overrides") or [], key=lambda o: o.get("min_prompt_tokens", 0)):
        if prompt_tokens >= o.get("min_prompt_tokens", 0):
            p = {"prompt": o.get("prompt", p["prompt"]), "completion": o.get("completion", p["completion"])}
    return prompt_tokens * float(p["prompt"] or 0) + out_tokens * float(p["completion"] or 0)


def _rel(p: Path) -> str:
    try:
        return p.relative_to(ROOT).as_posix()
    except ValueError:
        return str(p)


def prompt_record(key: str, cfg: dict, prompt: str, when: str) -> str:
    """The exact request as plain text: settings, system message, user message."""
    return (f"# Prompt sent to generate the lifelib Explorer description of {key}\n"
            f"# model: {cfg['model']} via OpenRouter ({API})\n"
            f"# temperature: {cfg['temperature']}, max_tokens: {cfg['max_tokens']}\n"
            f"# sent: {when}; written by tools/model_docs.py\n\n"
            f"======== SYSTEM ========\n{SYSTEM}\n\n======== USER ========\n{prompt}\n")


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
        # default: fill in what's missing or out of date; named models and
        # --all regenerate regardless (a regenerated one is unreviewed again)
        if not (args.models or args.all) and st["detail"] and not st["stale"]:
            continue
        why = "named" if args.models else "--all" if args.all and st["detail"] and not st["stale"] \
            else "changed" if st["stale"] else "missing"
        jobs.append((key, info, e, why))
    if not jobs:
        print("nothing to generate: every model has a current description "
              "(name models, or --all, to regenerate)")
        return 0
    from collections import Counter

    print("to generate: " + ", ".join(f"{n} {w}" for w, n in Counter(j[3] for j in jobs).items()))
    jobs = [j[:3] for j in jobs]
    prompts = {k: build_prompt(k, info, e, profs.get(k, {})) for k, info, e in jobs}
    chars = sum(len(p) for p, _ in prompts.values())
    prices = pricing(cfg["model"])
    if prices:
        est = sum(estimate(prices, len(p) // 4) for p, _ in prompts.values())
        total = (f"Estimated cost: ≈ ${est:.2f} for {len(jobs)} model(s), ~{chars // 4:,} prompt + "
                 f"~{EST_OUTPUT_TOKENS * len(jobs):,} output tokens with {cfg['model']} "
                 f"(${float(prices['prompt']) * 1e6:g}/M in, ${float(prices['completion']) * 1e6:g}/M out; "
                 f"tokens ≈ chars/4, ~{EST_OUTPUT_TOKENS} out each, so ±30%)")
    else:
        total = (f"Estimated cost: unknown — no OpenRouter price for {cfg['model']} "
                 f"(unknown model id or offline); ~{chars // 4:,} prompt tokens for {len(jobs)} model(s)")
    if args.dry_run:
        for k, (p, srcs) in prompts.items():
            c = f"  ${estimate(prices, len(p) // 4):.3f}" if prices else ""
            print(f"  {k:22} {len(p) // 4:>7,} tokens{c}  ← {'; '.join(lbl for lbl, _ in srcs)}")
        print(f"\n{total}\n(dry run: nothing was sent)")
        return 0
    print(total)
    if not cfg["api_key"]:
        print(f"No OpenRouter key: put it in {SECRETS.relative_to(ROOT)} (see secrets.example.toml) "
              "or set OPENROUTER_API_KEY.")
        return 2
    ver = version_label(lifelib_version(LIBRARIES))

    def run(key: str):
        prompt, srcs = prompts[key]
        when = dt.datetime.now().isoformat(timespec="seconds")
        text, usage = call_openrouter(cfg, prompt)
        PROMPTS_DIR.mkdir(parents=True, exist_ok=True)
        (PROMPTS_DIR / f"{key}.txt").write_text(prompt_record(key, cfg, prompt, when), encoding="utf-8")
        meta = {
            "model": key,
            "generated_by": f"{cfg['model']} via OpenRouter",
            "llm": cfg["model"],
            "generated": dt.date.today().isoformat(),
            "lifelib": ver,
            "sources": "; ".join(lbl for lbl, _ in srcs),
            "sources_sha": sources_digest(srcs),
            "prompt": f"prompts/{key}.txt",
        }
        # published straight away, unreviewed (no `reviewed:` key)
        write_detail(DETAILS_DIR / f"{key}.md", meta, text)
        return key, usage

    failed, cost = [], 0.0
    with cf.ThreadPoolExecutor(max(1, cfg["workers"])) as ex:
        futs = {ex.submit(run, k): k for k in prompts}
        for f in cf.as_completed(futs):
            k = futs[f]
            try:
                _, usage = f.result()
                cost += float(usage.get("cost") or 0)
                print(f"  wrote {k:22} {usage.get('prompt_tokens', '?')} in / "
                      f"{usage.get('completion_tokens', '?')} out")
            except Exception as exc:  # noqa: BLE001
                failed.append(k)
                print(f"  FAILED {k}: {exc}")
    print(f"\n{len(prompts) - len(failed)} description(s) written to {_rel(DETAILS_DIR)}/ "
          f"(prompts in {_rel(PROMPTS_DIR)}/)"
          + (f", ${cost:.2f}" if cost else "") + (f"; failed: {', '.join(failed)}" if failed else ""))
    print("They show on the model page as 'LLM generated · not reviewed'. Optional: "
          "uv run python tools/model_docs.py review   — then rebuild the web.")
    return 1 if failed else 0


# ------------------------------------------------------------------ review


def _set_reviewed(key: str, on: bool) -> None:
    p = DETAILS_DIR / f"{key}.md"
    meta, body = _front_matter(p.read_text(encoding="utf-8"))
    meta.pop("reviewed", None)
    if on:
        meta["reviewed"] = dt.date.today().isoformat()
    write_detail(p, meta, body)


def _details(keys: list[str], unreviewed_only: bool) -> list[str]:
    have = sorted(p.stem for p in DETAILS_DIR.glob("*.md")) if DETAILS_DIR.is_dir() else []
    out = [k for k in (keys or have) if k in have]
    return [k for k in out if not (_meta(k) or {}).get("reviewed")] if unreviewed_only and not keys else out


def _committed(key: str) -> str | None:
    """The description as last committed (to diff a regenerated one against)."""
    rel = (DETAILS_DIR / f"{key}.md").relative_to(ROOT).as_posix()
    try:
        r = subprocess.run(["git", "-C", str(ROOT), "show", f"HEAD:{rel}"],
                           capture_output=True, text=True, check=True)
        return _front_matter(r.stdout)[1]
    except (OSError, subprocess.CalledProcessError):
        return None


def _edit(path: Path) -> None:
    editor = os.environ.get("VISUAL") or os.environ.get("EDITOR") or next(
        (e for e in ("nano", "vim", "vi") if shutil.which(e)), None)
    if not editor:
        print(f"  no $EDITOR — edit {path} yourself")
        return
    subprocess.call([*editor.split(), str(path)])


def cmd_review(args) -> int:
    keys = _details(args.models, unreviewed_only=True)
    if not keys:
        print("nothing to review (no unreviewed descriptions" + (" for those models" if args.models else "") + ")")
        return 0
    es = entries()
    for i, key in enumerate(keys, 1):
        path = DETAILS_DIR / f"{key}.md"
        while path.is_file():
            meta, body = _front_matter(path.read_text(encoding="utf-8"))
            e = es.get(key, (None, {}))[1]
            print("\n" + "=" * 78)
            print(f"[{i}/{len(keys)}] {key}  {e.get('title') or ''}   "
                  f"({'reviewed ' + meta['reviewed'] if meta.get('reviewed') else 'not reviewed'})")
            print(f"  summary (lifelib's own): {e.get('summary') or '—'}")
            print(f"  sources: {meta.get('sources', '?')}")
            print(f"  by {meta.get('generated_by', '?')} on {meta.get('generated', '?')} — {meta.get('lifelib', '')}")
            for d in e.get("docs") or []:
                print(f"  check against: {d['url']}")
            print("-" * 78)
            prev = _committed(key)
            if prev is not None and prev.strip() != body.strip():
                print("\n".join(difflib.unified_diff(prev.splitlines(), body.splitlines(),
                                                    "committed", "current", lineterm="")))
            else:
                print(body)
            print("-" * 78)
            try:
                ans = input("[r]eviewed  [e]dit  [d]elete  [s]kip  [q]uit > ").strip().lower()[:1]
            except EOFError:
                return 0
            if ans == "r":
                _set_reviewed(key, True)
                print("  marked reviewed")
                break
            if ans == "e":
                _edit(path)
            elif ans == "d":
                path.unlink()
                (PROMPTS_DIR / f"{key}.txt").unlink(missing_ok=True)
                print("  deleted (the page shows the placeholder again)")
            elif ans == "q":
                return 0
            else:
                break
    left = _details([], unreviewed_only=True)
    print(f"\n{len(left)} description(s) not reviewed (they still show, labelled so)."
          if left else "\nEvery description is reviewed.")
    print("Then: git diff web/catalog/details  →  commit  →  rebuild the web.")
    return 0


def _apply(args, fn, verb: str) -> int:
    keys = _details(args.models, unreviewed_only=False)
    for k in keys:
        fn(k)
        print(f"{verb} {k}")
    missing = sorted(set(args.models) - set(keys))
    if missing:
        print(f"no description for: {', '.join(missing)}")
    return 1 if missing else 0


def cmd_mark_reviewed(args) -> int:
    return _apply(args, lambda k: _set_reviewed(k, True), "marked reviewed:")


def cmd_unreview(args) -> int:
    return _apply(args, lambda k: _set_reviewed(k, False), "marked not reviewed:")


def cmd_delete(args) -> int:
    def rm(k: str) -> None:
        (DETAILS_DIR / f"{k}.md").unlink()
        (PROMPTS_DIR / f"{k}.txt").unlink(missing_ok=True)
    return _apply(args, rm, "deleted")


def cmd_record_prompts(args) -> int:
    """Backfill prompts/<model>.txt for descriptions written before prompts
    were recorded. Only where the description's sources hash still matches
    the current docs + code, so the rebuilt prompt is the one that was sent
    (the template and settings are taken as unchanged — the file says so)."""
    es, profs, cfg = entries(), profiles(), config()
    done, skipped = [], []
    for key in _details(args.models, unreviewed_only=False):
        if (PROMPTS_DIR / f"{key}.txt").is_file() and not args.models:
            continue
        info, e = es[key]
        meta = _meta(key) or {}
        prompt, srcs = build_prompt(key, info, e, profs.get(key, {}))
        if meta.get("sources_sha") != sources_digest(srcs):
            skipped.append(key)
            continue
        llm_cfg = {**cfg, "model": meta.get("llm") or (meta.get("generated_by") or "").split(" via ")[0] or cfg["model"]}
        rec = prompt_record(key, llm_cfg, prompt, f"{meta.get('generated', '?')} (reconstructed "
                            f"{dt.date.today().isoformat()} from the same docs + code; settings as now)")
        PROMPTS_DIR.mkdir(parents=True, exist_ok=True)
        (PROMPTS_DIR / f"{key}.txt").write_text(rec, encoding="utf-8")
        done.append(key)
    print(f"recorded {len(done)} prompt(s) in {_rel(PROMPTS_DIR)}/"
          + (f"; skipped {len(skipped)} whose docs/code changed since (regenerate them): "
             f"{', '.join(skipped)}" if skipped else ""))
    return 0


def cmd_prompt(args) -> int:
    es = entries()
    info, e = es[args.model]
    prompt, _ = build_prompt(args.model, info, e, profiles().get(args.model, {}))
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, dir="/tmp", encoding="utf-8") as f:
        f.write(prompt_record(args.model, config(), prompt, "(not sent — preview)"))
    print(f"{len(prompt):,} chars → {f.name}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("status", help="which models have a description, reviewed or not, stale")
    p.add_argument("--all", action="store_true", help="list every model")
    p.set_defaults(fn=cmd_status)
    p = sub.add_parser("generate", help="write descriptions with the LLM (shown as not reviewed)")
    p.add_argument("models", nargs="*")
    p.add_argument("--all", action="store_true",
                   help="regenerate every model (default: only missing or changed ones)")
    p.add_argument("--model", help="OpenRouter model id (overrides secrets.toml)")
    p.add_argument("--dry-run", action="store_true", help="show prompt sizes, call nothing")
    p.set_defaults(fn=cmd_generate)
    p = sub.add_parser("review", help="read unreviewed descriptions: mark reviewed / edit / delete (optional)")
    p.add_argument("models", nargs="*")
    p.set_defaults(fn=cmd_review)
    p = sub.add_parser("mark-reviewed", help="stamp descriptions you have read as reviewed")
    p.add_argument("models", nargs="+")
    p.set_defaults(fn=cmd_mark_reviewed)
    p = sub.add_parser("unreview", help="remove the reviewed stamp")
    p.add_argument("models", nargs="+")
    p.set_defaults(fn=cmd_unreview)
    p = sub.add_parser("delete", help="delete descriptions (the page shows the placeholder)")
    p.add_argument("models", nargs="+")
    p.set_defaults(fn=cmd_delete)
    p = sub.add_parser("record-prompts",
                       help="backfill the recorded prompt for descriptions written before prompts were saved")
    p.add_argument("models", nargs="*")
    p.set_defaults(fn=cmd_record_prompts)
    p = sub.add_parser("prompt", help="write one model's full prompt to a file (to inspect it)")
    p.add_argument("model")
    p.set_defaults(fn=cmd_prompt)
    args = ap.parse_args()
    return args.fn(args)


if __name__ == "__main__":
    raise SystemExit(main())
