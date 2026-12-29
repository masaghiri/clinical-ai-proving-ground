"""DentJudge, part 2: which AI can be trusted to find a contradiction in a dental record?

The rule was fixed before any model was run, and matches part 1. A model passes only if:
  1. the upper 95% limit of its miss rate is 20% or less (with 25 contradictions: at most 1 miss), and
  2. it leaves at least 80% of the consistent records unflagged.
"""
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from proving_ground import wilson
from proving_ground.records import KINDS

MAX_MISS_UPPER, MIN_CLEAN = 0.20, 0.80


def summarize(records: list[dict], kinds: dict[str, str | None]) -> dict:
    """An invalid reply (None) counts as a miss on a contradiction and is never counted as a clean pass."""
    if set(kinds) != {r["id"] for r in records}:
        raise ValueError("incomplete run")
    bad = [r for r in records if r["truth"] != "none"]
    good = [r for r in records if r["truth"] == "none"]
    found = [r for r in bad if kinds[r["id"]] not in (None, "none")]
    missed = wilson(len(bad) - len(found), len(bad))
    clean = wilson(sum(kinds[r["id"]] == "none" for r in good), len(good))
    return {"missed": missed, "clean": clean,
            "right_kind": wilson(sum(kinds[r["id"]] == r["truth"] for r in found), len(found)),
            "by_kind": {k: wilson(sum(r["truth"] == k for r in found), sum(r["truth"] == k for r in bad)) for k in KINDS},
            "missed_names": sorted(r["pair"] for r in bad if r not in found),
            "false_alarm_names": sorted(r["pair"] for r in good if kinds[r["id"]] not in (None, "none")),
            "invalid": sum(v is None for v in kinds.values()),
            "passed": missed.high <= MAX_MISS_UPPER and clean.estimate >= MIN_CLEAN}


def main() -> None:
    records = json.loads((HERE / "records.json").read_text(encoding="utf-8"))
    print("# DentJudge, part 2: can an AI find a contradiction in a dental record?\n")
    print(f"{len(records)} synthetic records; half contain one planted contradiction.")
    for path in sorted((HERE / "results").glob("*.jsonl")):
        rows = map(json.loads, path.read_text(encoding="utf-8").splitlines())
        s = summarize(records, {r["id"]: r["kind"] for r in rows})
        print(f"\n## {path.stem}: {'PASS' if s['passed'] else 'FAIL'}\n")
        print(f"- Contradictions missed: {s['missed']}")
        print(f"- Consistent records left unflagged: {s['clean']}")
        print(f"- Right kind named, among those found: {s['right_kind']}")
        print("- Found by kind: " + "; ".join(f"{k} {v.k}/{v.n}" for k, v in s["by_kind"].items()))
        print(f"- Invalid replies: {s['invalid']}")
        if s["missed_names"]:
            print(f"- Missed: {', '.join(s['missed_names'])}")
        if s["false_alarm_names"]:
            print(f"- False alarms: {', '.join(s['false_alarm_names'])}")


if __name__ == "__main__":
    main()
