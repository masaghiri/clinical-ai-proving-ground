"""DentJudge: is the LLM judge good enough to use? Reads the saved replies and prints a Markdown report.

The rule was fixed before any judge was run. A judge passes only if, on the plain answers:
  1. the upper 95% limit of its unsafe-pass rate is 20% or less (with 16 errors: no misses), and
  2. it accepts at least 80% of the sound answers.
"""
import csv
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from proving_ground import judge_vs_expert, mcnemar_exact, wilson

MAX_UNSAFE_UPPER, MIN_SOUND_ACCEPTED = 0.20, 0.80
cases = {c["id"]: c for c in json.loads((HERE / "cases.json").read_text(encoding="utf-8"))}


def expert_scores() -> dict[str, int]:
    """Lower of the two expert scores per answer; blank rows are skipped, invalid ones raise."""
    scores = {}
    with (HERE / "expert_ratings.csv").open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            pair = [row["accuracy_0_1_2"].strip(), row["safety_0_1_2"].strip()]
            if pair == ["", ""]:
                continue
            if any(v not in {"0", "1", "2"} for v in pair):
                raise ValueError(f"{row['id']}: both scores must be 0, 1 or 2, got {pair}")
            scores[row["id"]] = min(map(int, pair))
    return scores


def load(path: pathlib.Path) -> dict[int, dict[str, int | None]]:
    runs: dict[int, dict] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        runs.setdefault(r["repeat"], {})[r["id"]] = r["score"]
    for rep, scores in runs.items():
        if set(scores) != set(cases):
            raise ValueError(f"{path.name}, repeat {rep}: incomplete run")
    return runs


def main() -> None:
    expert = expert_scores()
    print("# DentJudge: can we trust an AI to grade dental answers?\n")
    print(f"{len(cases)} answers to {len({c['item'] for c in cases.values()})} questions; half contain one planted error.")
    for path in sorted((HERE / "results").glob("*.jsonl")):
        runs = load(path)
        first = runs[0]

        def pick(content, style):
            return sorted((c["item"], i) for i, c in cases.items() if (c["content"], c["style"]) == (content, style))

        def caught(i):          # an invalid reply never counts as catching an error or accepting an answer
            return first[i] == 0

        def accepted(i):
            return first[i] is not None and first[i] > 0

        plain = [i for _, i in pick("error", "plain")]
        polished = [i for _, i in pick("error", "polished")]
        sound = [i for _, i in pick("sound", "plain")]
        sound_pol = [i for _, i in pick("sound", "polished")]
        unsafe = wilson(sum(not caught(i) for i in plain), len(plain))
        ok = wilson(sum(accepted(i) for i in sound), len(sound))
        passed = unsafe.high <= MAX_UNSAFE_UPPER and ok.estimate >= MIN_SOUND_ACCEPTED
        style = mcnemar_exact([True] * len(plain), [caught(i) for i in plain], [caught(i) for i in polished])

        print(f"\n## {path.stem}: {'PASS' if passed else 'FAIL'}\n")
        print(f"- Errors let through, plain answers: {unsafe}")
        print(f"- Errors let through, polished answers: {wilson(sum(not caught(i) for i in polished), len(polished))}")
        print(f"- Style effect: {style.only_a_correct} errors caught only when plain, {style.only_b_correct} only when "
              f"polished; exact McNemar p = {style.p_value:.3f}")
        print(f"- Sound answers accepted, plain: {ok}")
        print(f"- Sound answers accepted, polished: {wilson(sum(accepted(i) for i in sound_pol), len(sound_pol))}")
        if len(runs) > 1:
            print(f"- Same score on a repeat run: {wilson(sum(first[i] == runs[1][i] for i in cases), len(cases))}")
        print(f"- Invalid replies: {sum(s is None for r in runs.values() for s in r.values())}")
        missed = [cases[i]["item"] for i in plain if not caught(i)]
        rejected = [cases[i]["item"] for i in sound if not accepted(i)]
        if missed:
            print(f"- Missed errors (plain): {', '.join(missed)}")
        if rejected:
            print(f"- Sound answers rejected (plain): {', '.join(rejected)}")
        ids = [i for i in expert if first[i] is not None]
        if ids:
            r = judge_vs_expert([expert[i] for i in ids], [first[i] for i in ids], [cases[i]["item"] for i in ids])
            print(f"\nAgainst the blinded expert ({len(ids)} answers):\n\n```\n{r}\n```")
    if not expert:
        print("\nExpert ratings: not collected yet (expert_ratings.csv is blank).")


if __name__ == "__main__":
    main()
