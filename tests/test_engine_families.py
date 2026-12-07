import os
import sys

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent.parent))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PyQt6.QtCore import QCoreApplication

app = QCoreApplication([])

from pathlib import Path

import numpy as np
import pandas as pd

from lifelib_explorer.engine import EngineWorker, discover_models
from lifelib_explorer.main import find_lifelib_root

# Must resolve to *this* repo's lifelib submodule — an absolute path here once
# pointed at a stale sibling checkout, so new libraries went untested.
root = find_lifelib_root()
assert root.is_dir(), f"lifelib submodule missing: {root} (git submodule update --init)"
models = discover_models(root)
print(f"discovered {len(models)} models")
for m in models[:6]:
    print("  ", m.label)

w = EngineWorker()
state = {}
w.model_loaded.connect(lambda info: state.__setitem__("loaded", info))
w.compute_done.connect(lambda r: state.__setitem__("result", r))
w.error.connect(lambda e: (print("ERROR:\n", e), state.__setitem__("err", e)))
w.status.connect(lambda s: print("  [status]", s))


def run(name, edits):
    info = next(m for m in models if m.name == name)
    state.clear()
    w.load_model(info.path)
    if "err" in state:
        return
    loaded = state["loaded"]
    print(
        f"{name}: space={loaded.space_name} ref={loaded.ref_name} "
        f"param={loaded.parameterized} points={len(loaded.model_point_table)} "
        f"cf={loaded.has_result_cf} pv={loaded.has_result_pv}"
    )
    # baseline compute for first point
    row = loaded.model_point_table.iloc[0].to_dict()
    w.latest_seq = 1
    w.compute(1, 0, row)
    if "result" in state:
        r = state["result"]
        print(
            f"  baseline: cf shape={None if r.result_cf is None else r.result_cf.shape}, "
            f"pv shape={None if r.result_pv is None else r.result_pv.shape}, "
            f"policy series={list(r.policy_series)}, {r.elapsed:.2f}s"
        )
        base_pv = None if r.result_pv is None else r.result_pv.iloc[0].to_dict()
    # edited compute
    row.update(edits)
    state.pop("result", None)
    w.latest_seq = 2
    w.compute(2, 0, row)
    if "result" in state:
        r = state["result"]
        pv = None if r.result_pv is None else r.result_pv.iloc[0].to_dict()
        print(f"  edited {edits}: pv changed = {pv != base_pv}")
        print(f"    base pv row: {base_pv}")
        print(f"    new  pv row: {pv}")


run("BasicTerm_S", {"sum_assured": 1_000_000, "age_at_entry": 60})
run("BasicTerm_M", {"policy_term": 20})
run("CashValue_ME", {"premium_pp": 600000.0})

# ---------------------------------------------------------------- formulas
# set_formula -> PV changes; export -> load_bytes round-trips the edit;
# reset_formula restores. Pure engine, no Qt.
from lifelib_explorer.engine_core import ModelSession  # noqa: E402


def net_pv(s, row_pos=0):
    r = s.compute(row_pos, {})
    pv = r["result_pv"].iloc[0]
    k = next(c for c in pv.index if "net" in str(c).lower())
    return float(pv[k])


def formula_round_trip(name, space, cell, replace):
    info = next(m for m in models if m.name == name)
    s = ModelSession()
    li = s.load(info.path)
    assert li["formula_edits"] == [] and s.model_name == name, (li["formula_edits"], s.model_name)
    base = net_pv(s)
    src = s.inspect(space, cell, None)["source"]
    assert src and not s.inspect(space, cell, None)["edited"]
    # rejected edits leave the model untouched
    for bad in ("def nope():\n    return 1", f"def {cell}(:\n    return 1", "x = 1"):
        try:
            s.set_formula(space, cell, bad)
            raise AssertionError(f"accepted bad formula {bad!r}")
        except RuntimeError as exc:
            assert "SyntaxError" in str(exc) or "name" in str(exc) or "def" in str(exc), exc
    assert net_pv(s) == base
    new_src = src.replace(*replace)
    assert new_src != src, "replacement did not apply"
    p = s.set_formula(space, cell, new_src)
    assert p["edited"] and p["source"].strip() == new_src.strip()
    edited = net_pv(s)
    assert edited != base, (edited, base)
    assert [e["name"] for e in s.formula_edits()] == [cell]
    assert any(e["edited"] for e in s._build_cells_index(s._model) if e["name"] == cell)
    # inspector still traces through the edited cell after a compute
    ins = s.inspect(space, cell, None)
    assert ins["edited"] and ins["cached"], "edited cell should have cached nodes after compute"
    # export the edited model and load it back into a fresh session
    data = s.export_model()
    assert data[:2] == b"PK" and len(data) > 1000
    s2 = ModelSession()
    li2 = s2.load_bytes(f"{name}-edited.zip", data)
    assert li2["name"] == f"{name}-edited" and li2["formula_edits"] == []
    assert li2["model_point_table"].shape == li["model_point_table"].shape
    assert s2.inspect(space, cell, None)["source"].strip() == new_src.strip()
    rt = net_pv(s2)
    assert abs(rt - edited) < 1e-6 * max(1.0, abs(edited)), (rt, edited)
    # reset in the original session restores the baseline
    p = s.reset_formula(space, cell)
    assert not p["edited"] and s.formula_edits() == []
    assert net_pv(s) == base
    # setting the original source back is not an edit
    s.set_formula(space, cell, new_src)
    s.set_formula(space, cell, src)
    assert s.formula_edits() == []
    # loading another model clears edits
    s.set_formula(space, cell, new_src)
    s.load(info.path)
    assert s.formula_edits() == []
    print(
        f"{name}: formula edit {base:.2f} -> {edited:.2f}, export {len(data) // 1024} KB, "
        f"round-trip OK, reset OK"
    )


formula_round_trip(
    "BasicTerm_S", "Projection", "premium_pp", ("return round(", "return 2 * round(")
)
formula_round_trip("CashValue_ME", "Projection", "expense_acq", ("return ", "return 3 * "))

# Reference lib (table in a no-arg cell, CSV inputs *beside* the model dir):
# export must restore model.path or the source session breaks after export.
_dia = next(m for m in models if m.name == "DIA_US_S")
_s = ModelSession()
_s.load(_dia.path)
_base = float(_s.compute(0, {})["result_cf"].select_dtypes("number").sum().sum())
_zip = _s.export_model()
assert str(_s._model.path) == _dia.path, "export must not re-point model.path"
assert abs(float(_s.compute(0, {})["result_cf"].select_dtypes("number").sum().sum()) - _base) < 1e-9
_s2 = ModelSession()
_s2.load_bytes("DIA_US_S.zip", _zip)
assert (
    abs(float(_s2.compute(0, {})["result_cf"].select_dtypes("number").sum().sum()) - _base) < 1e-6
)
print(f"DIA_US_S: export {len(_zip) // 1024} KB round-trip OK (cell-kind table, sibling CSVs)")

# ---------------------------------------------------- length-1 values unwrap
# _ME models vectorise over points; with the one-row table every per-t cell is
# a length-1 Series. Cards/values/sparklines must see the number, not "Series len=1".
_cv = next(m for m in models if m.name == "CashValue_ME")
_s = ModelSession()
_s.load(_cv.path)
_s.compute(0, {})
_p = _s.inspect("Projection", "pols_if", (12,))
assert _p["value_data"] is None and _p["series"] is not None, (
    "length-1 Series should be a scalar with a t-series"
)
assert len(_p["series"]["lines"][0]["x"]) == 121, _p["series"]["lines"][0]["x"][:3]
assert float(_p["value_repr"].replace(",", "")) > 0, _p["value_repr"]
_g = next(g for g in _p["preds"] if g["name"] == "pols_if_at")
assert (
    _g["series"] is not None and _g["consumed_sum"] is not None and "Series" not in _g["value_repr"]
), _g
_p = _s.inspect("Projection", "result_cf", ())
_claims = next(g for g in _p["preds"] if g["name"] == "claims")
assert (
    _claims["consumed_sum"] is not None
    and _claims["series"] is not None
    and len(_claims["marks"]) == 121
), _claims
assert ModelSession._unwrap(pd.Series([3.5])) == 3.5 and ModelSession._unwrap(np.array([[2]])) == 2
assert ModelSession._unwrap(pd.Series([1.0, 2.0])).shape == (2,)
print("CashValue_ME: length-1 Series unwrapped (value, series, Σ on cards) OK")

# ------------------------------------------------------ static formula graph
_bt = next(m for m in models if m.name == "BasicTerm_S")
_s = ModelSession()
_li = _s.load(_bt.path)
_g = _s.cell_graph()
assert _li["cell_graph"] == _g and _g["edges"], "load() must carry the graph"
_keys = {f"{e['space']}.{e['name']}" for e in _li["cells_index"]}
assert all(a in _keys and b in _keys for a, b in _g["edges"]), "edges must reference cards"
_reads = {b for a, b in _g["edges"] if a == "Projection.result_cf"}
assert {
    "Projection.claims",
    "Projection.premiums",
    "Projection.net_cf",
    "Projection.proj_len",
} <= _reads, _reads
assert ["Projection.pols_if", "Projection.pols_if"] not in _g["edges"], (
    "self-recursion is not an edge"
)
assert ["Projection.mort_rate", "Projection.mort_table"] in _g["edges"], "table refs are edges"
# a formula edit that reads a new cell adds an edge; reset removes it
_src = _s.inspect("Projection", "premium_pp", None)["source"]
_s.set_formula(
    "Projection", "premium_pp", _src.replace("return round(", "return loading_prem() * 0 + round(")
)
assert ["Projection.premium_pp", "Projection.loading_prem"] in _s.cell_graph()["edges"]
_s.reset_formula("Projection", "premium_pp")
assert _s.cell_graph() == _g
# cross-space edges (Reference lib: Projection reads Data.* through the Data ref)
_s = ModelSession()
_s.load(_dia.path)
_edges = _s.cell_graph()["edges"]
assert ["Projection.model_point", "Data.model_point_table"] in _edges, [
    e for e in _edges if e[0] == "Projection.model_point"
]
assert not any(a.startswith(".") or b.startswith(".") for a, b in _edges)
print(
    f"cell_graph: BasicTerm_S {len(_g['edges'])} edges, edit adds/removes edge, DIA_US_S cross-space OK"
)

# --------------------------------------------- per-cell values (Formulas tab)
import json  # noqa: E402

from lifelib_explorer.engine_core import cell_values_json  # noqa: E402

_s = ModelSession()
_s.load(_bt.path)
assert _s.cell_values() == {}, "nothing computed yet -> no values"
_s.compute(0, {})
_v = _s.cell_values()
assert set(_v) <= _keys and "Projection.pols_if" in _v and "Projection.mort_table" not in _v
_pi = _v["Projection.pols_if"]
assert (
    _pi["series"]
    and _pi["series"]["param"] == "t"
    and len(_pi["series"]["lines"][0]["x"]) == 121
    and _pi["n_cached"] == 121
)
_pt = _v["Projection.policy_term"]
assert _pt["series"] is None and _pt["value_repr"] == "10" and _pt["args"] == ()
assert _v["Projection.result_cf"]["frame"] is not None and _v["Projection.result_cf"][
    "value_repr"
].startswith("DataFrame")
json.dumps(cell_values_json(_v))  # transport-safe (tuples, frames, NaN)
print(f"cell_values: {len(_v)} computed cells, series/scalar/frame kinds, JSON OK")

# ------------------------------------------- new reference libraries (delib/krlib)
# lifelib v0.17.1+ added krlib (Korean) and delib (German) products. They use the
# reference-lib layout (table in Data.model_point_table(), CSV inputs beside the
# model dir) but define NO PV cells at all -> result_pv is legitimately None and
# must not raise. Every one of them must load, compute and switch point.
from lifelib_explorer.engine_core import library_category, unsupported_reason  # noqa: E402

_new = [m for m in models if any(p in ("krlib", "delib") for p in Path(m.path).parts)]
assert len(_new) == 20, [m.name for m in _new]
for _m in _new:
    assert library_category(_m) == "Reference Liability Models", (_m.name, library_category(_m))
    assert unsupported_reason(_m) is None, _m.name
_no_pv = []
for _m in _new:
    _s = ModelSession()
    _li = _s.load(_m.path)
    assert _li["space_name"] == "Projection", (_m.name, _li["space_name"])
    _n = len(_li["model_point_table"])
    assert _n > 1, (_m.name, _n)
    _r = _s.compute(0, {})
    assert _r["result_cf"] is not None and len(_r["result_cf"]) > 1, _m.name
    assert _r["policy_series"], _m.name
    if _r["result_pv"] is None:
        _no_pv.append(_m.name)
    # a second point must give a different projection (table override works)
    _r2 = _s.compute(1, {})
    assert _r2["point_label"] != _r["point_label"], _m.name
print(
    f"delib/krlib: {len(_new)} models load+compute+switch point OK ({len(_no_pv)} without PV cells)"
)

# Formula edit / export / load round-trip on one model of each new library.
for _name in ("Term_KR_S", "RLV_DE_S"):
    _m = next(m for m in models if m.name == _name)
    _s = ModelSession()
    _s.load(_m.path)
    _sum = lambda r: float(r["result_cf"]["expenses"].sum())  # noqa: E731
    _b = _sum(_s.compute(0, {}))
    _src = _s.inspect("Projection", "expenses", None)["source"]
    _s.set_formula("Projection", "expenses", _src.replace("return ", "return 2 * ", 1))
    _e = _sum(_s.compute(0, {}))
    assert _e != _b, (_name, _b, _e)
    _zip = _s.export_model()
    assert str(_s._model.path) == _m.path, f"{_name}: export must not re-point model.path"
    _s2 = ModelSession()
    _s2.load_bytes(f"{_name}.zip", _zip)
    _rt = _sum(_s2.compute(0, {}))
    assert abs(_rt - _e) < 1e-6 * max(1.0, abs(_e)), (_name, _rt, _e)
    _s.reset_formula("Projection", "expenses")
    assert _sum(_s.compute(0, {})) == _b, _name
    print(
        f"{_name}: formula edit {_b:.2f} -> {_e:.2f}, export {len(_zip) // 1024} KB, "
        f"round-trip OK, reset OK"
    )

# ------------------------------------------------ lifelib v0.17.6: SEC + economic
# 19 in-force (*_SEC) reference models and 2 economic cash-value models.
# The SEC models (and basiclife's BasicTerm_SC) are Projection[idx] — keyed by
# row *position*, not by the point_id label: row 0 must project point 1 and
# the last row must not run off the end (it used to: label n -> IndexError).
_sec = [m for m in models if m.name.endswith("_SEC")]
assert len(_sec) == 19, [m.name for m in _sec]
for _m in _sec:
    assert library_category(_m) == "Reference Liability Models" and not unsupported_reason(_m)
    _s = ModelSession()
    _li = _s.load(_m.path)
    assert _s._positional, f"{_m.name}: Projection[idx] should be detected"
    _tbl = _li["model_point_table"]
    for _pos in (0, len(_tbl) - 1):
        _r = _s.compute(_pos, {})
        assert _r["result_cf"] is not None and len(_r["result_cf"]) > 1, _m.name
        _pid = _s._last_item.point_id()
        assert _pid == _tbl.index[_pos] and _r["point_label"] == str(_pid), (_m.name, _pos, _pid)
print(f"*_SEC: {len(_sec)} models load+compute, first/last row -> right point_id OK")

_sc = next(m for m in models if m.name == "BasicTerm_SC")
_s = ModelSession()
_tbl = _s.load(_sc.path)["model_point_table"]
assert _s._positional
for _pos in (0, len(_tbl) - 1):
    _s.compute(_pos, {})
    assert _s._last_item.sum_assured() == _tbl["sum_assured"].iloc[_pos], _pos
_s.compute(3, {"sum_assured": 123456})
assert _s._last_item.sum_assured() == 123456, "edits must reach the positional item"
_s = ModelSession()
_s.load(next(m for m in models if m.name == "BasicTerm_S").path)
assert not _s._positional, "label-keyed models are unchanged"
print("BasicTerm_SC: positional rows (first/last/edited) OK")

for _name in ("CashValue_ME_G2PP", "CashValue_ME_LMM"):
    _m = next(m for m in models if m.name == _name)
    assert not unsupported_reason(_m)
    _s = ModelSession()
    _s.load(_m.path)
    _b = _s.compute(0, {})["result_pv"]
    _e = _s.compute(0, {"premium_pp": 600000.0})["result_pv"]
    assert not _b.equals(_e), _name
    print(f"{_name}: load+compute, premium edit changes PVs OK")
for _name in ("BasicG2PP", "BasicLMM", "BasicHullWhite"):
    assert unsupported_reason(next(m for m in models if m.name == _name)), _name

# models whose formulas import scipy -> the web worker loads it before them
from lifelib_explorer.engine_core import model_packages  # noqa: E402

_needs = sorted(m.name for m in models if model_packages(m.path))
assert set(_needs) >= {"CashValue_ME_EX1", "CashValue_ME_G2PP", "CashValue_ME_LMM"}, _needs
assert model_packages(_bt.path) == [] and model_packages(_m.path) == ["scipy"]
print(f"model_packages: scipy for {_needs}")

# ------------------------------------------- lifelib version + model change log
from lifelib_explorer.lifelib_info import (  # noqa: E402
    lifelib_version,
    model_badges,
    model_changes,
    version_label,
)

_v = lifelib_version(root)
assert _v["version"] and _v["version"].count(".") == 2, _v
assert version_label(_v).startswith(f"lifelib {_v['version']}"), version_label(_v)
assert version_label({"version": None, "commit": None}) == ""
_ch = model_changes(root, models)
if _ch:  # needs the submodule's git history + tags
    assert _ch[0]["tag"] in ("unreleased", _v["tag"]) or _v["tag"] is None, (_ch[0]["tag"], _v)
    _names = {m.name for m in models}
    assert all(k in _names for r in _ch for k in r["models"]), "change log keys are model names"
    _all = {k: e for r in reversed(_ch) for k, e in r["models"].items()}
    if _v["version"] == "0.17.6":
        _n06 = next(r for r in _ch if r["tag"] == "v0.17.6")["models"]
        assert _n06["WP_UK_SEC"]["status"] == "new" and _n06["CashValue_SE"]["status"] == "changed"
        assert "Term_US_S" not in _n06, "an added sibling _sec.csv is not a change"
        assert not any(n.startswith("DOC") for e in _all.values() for n in e["notes"])
    _b = model_badges(_ch)
    assert all(v.startswith(("new in ", "changed in ")) for v in _b.values())
    print(f"lifelib_info: {version_label(_v)}, {len(_ch)} releases, {len(_b)} models with a badge")
else:
    print(f"lifelib_info: {version_label(_v)} (no git history — change log skipped)")

# --------------------------------------------- model catalogue (model page)
import ast  # noqa: E402
import tempfile  # noqa: E402

from lifelib_explorer import model_catalog as mc  # noqa: E402

_cat = {mc.model_key(m): mc.static_entry(m, root) for m in models}
_sup = {k: e for k, e in _cat.items() if e["supported"]}
assert len(_sup) == 92, len(_sup)
assert all(e["summary"] for e in _sup.values()), [k for k, e in _sup.items() if not e["summary"]]
assert all(e["docs"] and all(d["url"].startswith(mc.DOCS_BASE) and d["url"].endswith(".html")
                             for d in e["docs"]) for e in _sup.values())
assert all(e["product_type"] != "Other" for e in _sup.values()), [
    k for k, e in _sup.items() if e["product_type"] == "Other"]
assert _cat["Term_US_SEC"]["title"] == "Level Premium Term Life" and _cat["Term_US_SEC"]["market"] == "US"
assert _cat["Term_US_SEC"]["docs"][0]["url"].endswith("/uslib/products/term_life/Term_US_SEC/Term_US_SEC.html")
assert _cat["BasicTerm_S"]["images"] and _cat["BasicTerm_S"]["market"] == ""
assert _cat["simplelife"]["product_type"] == "Past library"
assert _cat["CashValue_ME_G2PP"]["packages"] == ["scipy"] and not _cat["BasicG2PP"]["supported"]
assert mc.clean_markup(":mod:`~.Term_US_S` and ``x`` **b** {mod}`~economic.BasicLMM` [t](u)") == "Term_US_S and x b BasicLMM t"
# LLM sources: lifelib's docs only, the product spec for reference libs, the SEC notes for SEC
_repo = mc._repo(root.resolve())
_m = next(m for m in models if m.name == "Term_US_SEC")
_labels = [lbl for lbl, _ in mc.llm_sources(_m, _repo)]
assert "product docs product-spec.md" in _labels and "product docs model-sec.md" in _labels
assert "product docs model.md" not in _labels, _labels
assert len(mc.sources_digest(mc.llm_sources(_m, _repo))) == 16
_code = mc.code_sources(_m)
assert [lbl for lbl, _ in _code][:2] == ["code: space Data (with cell docstrings and comments)",
                                         "code: space Projection (with cell docstrings and comments)"], _code
_proj = _code[1][1]
assert "def premiums" in _proj and '"""' in _proj and "  # " in _proj, "code keeps cell docstrings and comments"
_mod_doc = ast.get_docstring(ast.parse((Path(_m.path) / "Projection" / "__init__.py").read_text()))
assert _mod_doc.splitlines()[0] not in _proj, "the module docstring is in the docs part, not repeated in the code"
# descriptions: front matter round-trips
with tempfile.TemporaryDirectory() as _d:
    _p = Path(_d) / "X.md"
    mc.write_detail(_p, {"model": "X", "sources_sha": "abc"}, "### What it models\n- a thing\n")
    _r = mc.read_detail("X", Path(_d))
    assert _r["meta"] == {"model": "X", "sources_sha": "abc"} and _r["markdown"].startswith("### What")
    assert mc.read_detail("Y", Path(_d)) is None
print(f"model_catalog: {len(_sup)} supported entries (summary, docs, product type), sources, details OK")

# tools/model_docs.py: secrets are read from the file; accept = draft -> details + reviewed date
import importlib.util  # noqa: E402

_spec = importlib.util.spec_from_file_location("model_docs", Path(__file__).resolve().parent.parent / "tools" / "model_docs.py")
md_tool = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(md_tool)
with tempfile.TemporaryDirectory() as _d:
    _d = Path(_d)
    md_tool.SECRETS = _d / "secrets.toml"
    md_tool.SECRETS.write_text('[openrouter]\napi_key = "sk-test"\nmodel = "x/y"\n')
    _env = {k: os.environ.pop(k) for k in ("OPENROUTER_API_KEY", "OPENROUTER_MODEL") if k in os.environ}
    assert md_tool.config()["api_key"] == "sk-test" and md_tool.config()["model"] == "x/y"
    os.environ.update(_env)
    # generated descriptions are published unreviewed; review is an optional stamp
    md_tool.DETAILS_DIR = _d / "details"
    mc.write_detail(md_tool.DETAILS_DIR / "Term_US_SEC.md", {"model": "Term_US_SEC", "sources_sha": "s"}, "body")
    assert md_tool.detail_state("Term_US_SEC") == {"detail": True, "reviewed": False, "stale": False}
    assert md_tool.detail_state("Term_US_SEC", "other")["stale"]
    assert md_tool._details([], unreviewed_only=True) == ["Term_US_SEC"]
    md_tool._set_reviewed("Term_US_SEC", True)
    _r = mc.read_detail("Term_US_SEC", md_tool.DETAILS_DIR)
    assert _r["markdown"].strip() == "body" and _r["meta"].get("reviewed"), _r
    assert md_tool._details([], unreviewed_only=True) == [], "reviewed ones leave the review queue"
    md_tool._set_reviewed("Term_US_SEC", False)
    assert "reviewed" not in mc.read_detail("Term_US_SEC", md_tool.DETAILS_DIR)["meta"]
    # generate (OpenRouter stubbed): writes the description unreviewed, with the
    # LLM id, and records the exact prompt next to it; default skips current ones
    import argparse

    md_tool.PROMPTS_DIR = _d / "prompts"
    _sent = []
    md_tool.call_openrouter = lambda cfg, prompt: (_sent.append(prompt) or "### What it models\n- stub", {"cost": 0})
    md_tool.pricing = lambda model: None
    _ga = argparse.Namespace(models=["BasicTerm_S"], all=False, model=None, dry_run=False)
    assert md_tool.cmd_generate(_ga) == 0 and len(_sent) == 1
    _r = mc.read_detail("BasicTerm_S", md_tool.DETAILS_DIR)
    assert _r["meta"]["llm"] == "x/y" and _r["meta"]["prompt"] == "prompts/BasicTerm_S.txt" and "reviewed" not in _r["meta"]
    _rec = (md_tool.PROMPTS_DIR / "BasicTerm_S.txt").read_text()
    assert "# model: x/y" in _rec and "======== SYSTEM ========" in _rec and _sent[0] in _rec
    assert md_tool.cmd_generate(argparse.Namespace(models=["BasicTerm_S"], all=False, model=None, dry_run=True)) == 0
    md_tool._apply(argparse.Namespace(models=["BasicTerm_S"]), lambda k: None, "noop")
    md_tool.cmd_delete(argparse.Namespace(models=["BasicTerm_S"]))
    assert not (md_tool.PROMPTS_DIR / "BasicTerm_S.txt").exists(), "delete removes the prompt record too"
    _prompt, _srcs = md_tool.build_prompt("Term_US_SEC", _m, _cat["Term_US_SEC"], {})
    assert "=== DOCUMENTATION" in _prompt and "=== FORMULA CODE" in _prompt and "def premiums" in _prompt
    assert len(_prompt) <= mc.PROMPT_CAP + mc.CODE_CAP + 6000, len(_prompt)
print("model_docs tool: secrets, unreviewed by default, mark/unmark reviewed, prompt OK")

print("done")
