"""Ask an LLM on an Ollama server to check every synthetic record, and save each raw reply.

    python examples/dentjudge_records/run_checker.py MODEL [--url http://localhost:11434] [--label NAME]
"""
import argparse
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))

from proving_ground.records import ollama_record_checker, parse_finding

p = argparse.ArgumentParser()
p.add_argument("model")
p.add_argument("--url", default="http://localhost:11434")
p.add_argument("--label", help="short name used in the results")
a = p.parse_args()

label = a.label or re.sub(r"[^A-Za-z0-9.-]+", "-", a.model)
records = json.loads((HERE / "records.json").read_text(encoding="utf-8"))
ask = ollama_record_checker(a.model, a.url)
out = HERE / "results" / f"{label}.jsonl"
out.parent.mkdir(exist_ok=True)
invalid = 0
with out.open("w", encoding="utf-8", newline="\n") as f:
    for r in records:
        raw = ask(r["record"])
        g = parse_finding(raw)
        invalid += g is None
        f.write(json.dumps({"id": r["id"], "model": a.model, "kind": None if g is None else g.kind, "raw": raw},
                           ensure_ascii=False) + "\n")
        f.flush()
print(f"{label}: {len(records)} replies, {invalid} invalid -> {out.name}")
