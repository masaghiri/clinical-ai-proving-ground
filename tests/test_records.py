import importlib.util
import json
import pathlib

import pytest

from proving_ground.records import KINDS, RECORD_PROMPT, parse_finding

DEMO = pathlib.Path(__file__).resolve().parents[1] / "examples" / "dentjudge_records"


def load(name):
    spec = importlib.util.spec_from_file_location(name, DEMO / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_parse_finding():
    assert parse_finding('{"analysis": "x", "kind": "tooth_site"}').flagged
    assert not parse_finding('{"analysis": "x", "kind": "none"}').flagged


@pytest.mark.parametrize("text", ["", "{}", '{"kind": "other"}', '{"kind": null}', '{"kind": ["none"]}', "{broken}"])
def test_parse_finding_never_guesses(text):
    assert parse_finding(text) is None


def test_records_are_true_pairs_with_one_changed_line():
    rows = load("build_records").build()
    assert rows == json.loads((DEMO / "records.json").read_text(encoding="utf-8"))
    pairs = {}
    for r in rows:
        pairs.setdefault(r["pair"], {})[r["truth"] != "none"] = r
    for p in pairs.values():
        a, b = p[False]["record"].split("\n"), p[True]["record"].split("\n")
        changed = [y for x, y in zip(a, b) if x != y]
        assert len(a) == len(b) and len(changed) == 1
        assert changed[0].startswith(p[True]["changed_field"]) and p[True]["truth"] in KINDS


def test_prompt_never_leaks_the_truth_label():
    for r in load("build_records").build():
        assert not any(k in r["record"] for k in KINDS)
    assert "{record}" in RECORD_PROMPT


def test_summarize_counts_and_rule():
    s = load("analyze_records").summarize
    rows = [{"id": f"b{i}", "pair": f"p{i}", "truth": "tooth_site"} for i in range(25)]
    rows += [{"id": f"g{i}", "pair": f"p{i}", "truth": "none"} for i in range(25)]
    perfect = {r["id"]: r["truth"] for r in rows}
    assert s(rows, perfect)["passed"]
    assert s(rows, {**perfect, "b0": "none"})["passed"]                    # one miss is allowed
    assert not s(rows, {**perfect, "b0": "none", "b1": None})["passed"]    # an invalid reply is a miss
    assert not s(rows, {**perfect, **{f"g{i}": "tooth_site" for i in range(6)}})["passed"]
    wrong_kind = s(rows, {**perfect, "b0": "allergy_drug"})
    assert (wrong_kind["missed"].k, wrong_kind["right_kind"].k) == (0, 24)
    with pytest.raises(ValueError):
        s(rows, {"b0": "none"})
