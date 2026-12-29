# Clinical AI Proving Ground

**Try it in your browser, no installation:** [huggingface.co/spaces/masaghiri/clinical-ai-proving-ground](https://huggingface.co/spaces/masaghiri/clinical-ai-proving-ground)

A small, dependable toolkit and protocol for one question: **does this AI tool actually work, compared with a reference standard?**

It grew out of a rule I have followed since my first neural network in 2010–2011: no AI result without a reference standard. That network, trained on features extracted from radiographs, located the minor apical foramen correctly in 93% of test samples ([Int Endod J 2012](https://doi.org/10.1111/j.1365-2591.2011.01970.x)); tested in human cadavers against stereomicroscopy, it was right for 96% of teeth, compared with 76% for experienced endodontists ([J Endod 2012](https://doi.org/10.1016/j.joen.2012.05.004)).

The Proving Ground is designed for teaching as much as for research: a master's student can take a real AI tool, collect a reference standard, and produce an honest written evaluation.

## What is included

| File | Purpose |
|---|---|
| [`proving_ground/metrics.py`](proving_ground/metrics.py) | Accuracy, sensitivity, specificity, PPV and NPV with **Wilson 95% intervals**; confusion matrix; Cohen's kappa; **exact McNemar test** for an AI tool and a human rater judged on the same cases; Brier score and calibration table for probabilities |
| [`proving_ground/dyad.py`](proving_ground/dyad.py) | **Clinician–AI dyad studies (v0.2):** AI alone vs clinician alone vs clinician with AI on the same cases, with paired tests and reliance measures: how often clinicians accept wrong AI advice (automation bias), switch from right to wrong, switch from wrong to right, or override a correct AI |
| [`proving_ground/monitoring.py`](proving_ground/monitoring.py) | **After deployment (v0.2):** accuracy per period or per site against a pre-registered minimum, flagged ok / watch / re-qualify, for drift detection and multi-site transportability |
| [`proving_ground/judge.py`](proving_ground/judge.py) | **DentJudge (v0.3):** tests an LLM judge against planted errors and blinded expert scores: errors let through, false alarms, weighted kappa with a clustered bootstrap interval |
| [`proving_ground/records.py`](proving_ground/records.py) | **DentJudge, part 2 (v0.4):** asks an LLM to find a contradiction inside a dental record; tested on pairs of synthetic records that differ in one entry |
| [`proving_ground/report.py`](proving_ground/report.py) | Writes a Markdown evaluation report from your data |
| [`PROTOCOL.md`](PROTOCOL.md) | A one-page evaluation protocol to fill in **before** collecting data |
| [`RUBRIC.md`](RUBRIC.md) | A rubric for checking the output of large language models and AI assistants |
| [`examples/`](examples) | A re-analysis of published counts, and a full workflow on synthetic data |

## Quick start

```bash
pip install numpy
git clone https://github.com/masaghiri/clinical-ai-proving-ground
cd clinical-ai-proving-ground
python examples/reanalysis_cadaver_2012.py
python examples/synthetic_paired_demo.py
python examples/dyad_and_drift_demo.py
```

```python
from proving_ground import accuracy, mcnemar_exact, evaluation_report

reference = ["exact", "short", "long", "exact"]   # e.g. stereomicroscopy after extraction
ai        = ["exact", "short", "exact", "exact"]
clinician = ["exact", "long", "long", "short"]

print(accuracy(reference, ai))                      # 75.0% (3/4; 95% CI ...)
print(mcnemar_exact(reference, ai, clinician))      # paired comparison on the same cases
print(evaluation_report(reference, ai, comparator=clinician))
```

Example output from the published counts (48/50 vs 38/50):

```
Neural network : 96.0% (48/50; 95% CI 86.5–98.9%)
Endodontists   : 76.0% (38/50; 95% CI 62.6–85.7%)
```

## Judge the clinician with the AI, not the model alone (v0.2)

A model can beat clinicians on paper and still make care worse if clinicians follow it when it is wrong. `dyad_study` analyses a three-arm reader study on the same cases:

```python
from proving_ground import dyad_study
result = dyad_study(reference, ai, clinician_alone, clinician_with_ai)
print(result)   # accuracy of each arm, paired McNemar tests, and reliance measures
```

`drift_check` and `site_check` apply a minimum accuracy fixed **before** deployment. A period or site is flagged **re-qualify** only when its whole 95% interval lies below that minimum, so one bad week does not trigger a false alarm and a real decline is not explained away.

## DentJudge: can we trust an AI to grade dental answers? (v0.3)

<img src="assets/dentjudge-logo.png" alt="DentJudge logo: a metal tooth with a check mark" width="220">

Developers now use one AI (a "judge") to grade the answers of another. If the judge misses a dangerous answer, nobody is warned. DentJudge tests the judge first.

**How it works**

1. We wrote 16 invented dental questions. Each has a sound answer and an answer with one planted, clinically important error.
2. Example: a patient has had anaphylaxis to penicillin. The wrong answer says amoxicillin with clavulanate is safe.
3. Every answer also has a "polished" version, wrapped in confident sentences that add no content. This tests whether style hides an error.
4. The AI judge scores accuracy and safety from 0 to 2. A score of 0 on either means "do not use this answer".
5. We count the errors the judge let through and the sound answers it rejected.

**Pass rule, fixed before any judge was run:** the upper 95% limit for errors let through is 20% or less, and at least 80% of sound answers are accepted, both on the plain answers.

**Results** (three open models run locally, 64 answers each)

| Judge | Errors let through, plain | Errors let through, polished | Sound answers accepted, plain | Verdict |
|---|---|---|---|---|
| Qwen 27B (modified) | 0/16 (95% CI 0.0–19.4%) | 1/16 | 16/16 | **Pass** |
| Gemma 4 26B (modified) | 13/16 (95% CI 57.0–93.4%) | 16/16 | 16/16 | Fail |
| Gemma 2B | 13/16 (95% CI 57.0–93.4%) | 16/16 | 9/16 | Fail |

Gemma 4 described the planted error correctly in 11 of the 13 plain answers it let through, but still did not score them 0. A judge can see a problem and not act on it, so read its scores and not only its comments.

**Limits.** The set is small, the errors were planted by us, and no expert has rated the answers yet; [`expert_ratings.csv`](examples/dentjudge/expert_ratings.csv) is the blank form for that step. The two larger models are community-modified builds, so these results do not describe the original Qwen or Gemma 4 releases; exact model tags are in the result files. In a first run, some judges gave the score before the critique. We changed the reply order and ran all three again; the verdicts did not change, and the first run is kept in [`results/first_run`](examples/dentjudge/results/first_run).

```bash
python examples/dentjudge/run_judge.py MODEL --url http://localhost:11434   # any Ollama model
python examples/dentjudge/analyze.py
```

## DentJudge, part 2: can an AI find a contradiction in a dental record? (v0.4)

A record can contradict itself: a penicillin allergy next to an amoxicillin prescription, or a diagnosis on tooth #19 and a root canal on #18. Part 2 tests whether an AI notices.

**How it works**

1. We wrote 25 synthetic dental records that are consistent.
2. We copied each one and changed a single entry, so that the copy contradicts itself. This gives 50 records and no patient data.
3. There are five kinds of contradiction, five records each: allergy and drug, tooth or surface, radiograph and note, history and note, and timeline.
4. The AI reads one record at a time and names the kind of contradiction, or "none".
5. We count the contradictions it missed and its false alarms.

**Pass rule, fixed before any model was run:** the upper 95% limit for missed contradictions is 20% or less, and at least 80% of consistent records are left unflagged.

**Results** (the same three models as in part 1)

| Model | Contradictions missed | False alarms | Verdict |
|---|---|---|---|
| Gemma 4 26B (modified) | 0/25 (95% CI 0.0–13.3%) | 1/25 | **Pass** |
| Qwen 27B (modified) | 1/25 (95% CI 0.7–19.5%) | 1/25 | **Pass** |
| Gemma 2B | 1/25 (95% CI 0.7–19.5%) | 24/25 | Fail |

Gemma 4 failed part 1 and passed part 2, so a model should be tested on each task separately. Gemma 2B found nearly every contradiction only because it flagged nearly every record.

**Limits.** The records are short and invented, and each contradiction is explicit. Real records are longer and less tidy, so these results do not show how the models would perform on them. Each model was run once.

```bash
python examples/dentjudge_records/run_checker.py MODEL --url http://localhost:11434   # any Ollama model
python examples/dentjudge_records/analyze_records.py
```

## Tests

```bash
pip install pytest
python -m pytest -q
```

## Principles

1. Name the reference standard before collecting data, and measure it blind to the AI output.
2. Report every proportion with its count and interval, never a bare percentage.
3. Compare against the people who do the task today, on the same cases.
4. Look at the failures one by one; report them as clearly as the successes.
5. Keep patient data out of public tools and public repositories.

## Status and use

Research and teaching software, version 0.4. **Not a medical device and not for clinical decisions.** No patient data are included in this repository; the demonstration data are synthetic.

## Citation

See [`CITATION.cff`](CITATION.cff). Author: M. Ali Saghiri, MS, PhD ([ORCID 0000-0002-5064-7828](https://orcid.org/0000-0002-5064-7828)).

## License

MIT. See [`LICENSE`](LICENSE).
