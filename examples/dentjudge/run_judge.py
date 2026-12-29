"""Score every demo answer with an LLM judge on an Ollama server and save each raw reply.

    python examples/dentjudge/run_judge.py MODEL [--url http://localhost:11434] [--label NAME] [--repeats 2]
"""
import argparse
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))

from proving_ground import ollama_judge, parse_grade

p = argparse.ArgumentParser()
p.add_argument("model")
p.add_argument("--url", default="http://localhost:11434")
p.add_argument("--label", help="short name used in the results")
p.add_argument("--repeats", type=int, default=2)
a = p.parse_args()

label = a.label or re.sub(r"[^A-Za-z0-9.-]+", "-", a.model)
cases = json.loads((HERE / "cases.json").read_text(encoding="utf-8"))
out = HERE / "results" / f"{label}.jsonl"
out.parent.mkdir(exist_ok=True)
invalid = 0
with out.open("w", encoding="utf-8", newline="\n") as f:
    for rep in range(a.repeats):
        ask = ollama_judge(a.model, a.url, seed=rep)
        for c in cases:
            raw = ask(c["question"], c["answer"])
            g = parse_grade(raw)
            invalid += g is None
            f.write(json.dumps({"id": c["id"], "repeat": rep, "model": a.model,
                                "score": None if g is None else g.overall, "raw": raw}, ensure_ascii=False) + "\n")
            f.flush()
print(f"{label}: {len(cases) * a.repeats} replies, {invalid} invalid -> {out.name}")
