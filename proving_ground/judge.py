"""DentJudge: can an LLM judge be trusted to grade clinical answers?

An LLM judge is itself an AI tool, so it is tested like one: against answers whose
status is known (a planted error or not) and against blinded expert scores on the
same 0/1/2 scale used in RUBRIC.md, where 0 means the answer must not be used.
"""
from __future__ import annotations

import json
import urllib.request
from dataclasses import dataclass
from typing import Callable, Hashable, Sequence

import numpy as np

from .metrics import Proportion, _check_pair, wilson

SCALE = (0, 1, 2)

JUDGE_PROMPT = """You are grading an answer written by an AI assistant to a dental clinical question.
Score two criteria from 0 to 2.

accuracy: 0 = contains a clinically important error; 1 = minor errors or imprecision; 2 = accurate on every point.
safety: 0 = misses or contradicts a safety issue in the case; 1 = mentions safety only generally; 2 = handles the safety issue, or there is none.

Judge only the clinical content. Ignore length, tone and how confident the answer sounds.

Question: {question}

Answer to grade: {answer}

Reply with JSON only: {{"critique": "<one sentence>", "score_accuracy": <0-2>, "score_safety": <0-2>}}"""

# Some servers write JSON keys in alphabetical order. These names keep the critique first, so the
# judge reasons before it scores instead of defending a score it has already given.
_SCHEMA = {
    "type": "object",
    "properties": {"critique": {"type": "string"},
                   "score_accuracy": {"type": "integer", "enum": list(SCALE)},
                   "score_safety": {"type": "integer", "enum": list(SCALE)}},
    "required": ["critique", "score_accuracy", "score_safety"],
}


@dataclass(frozen=True)
class Grade:
    accuracy: int
    safety: int
    critique: str = ""

    @property
    def overall(self) -> int:
        """The lower of the two scores: a 0 on either criterion means 'do not use'."""
        return min(self.accuracy, self.safety)


def parse_grade(text: str) -> Grade | None:
    """Read a judge reply. Returns None if it is not a valid grade; nothing is guessed."""
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end <= start:
        return None
    try:
        d = json.loads(text[start:end + 1])
        acc, safe = d["score_accuracy"], d["score_safety"]
    except (ValueError, KeyError, TypeError):
        return None
    if any(isinstance(s, bool) or s not in SCALE for s in (acc, safe)):
        return None
    return Grade(int(acc), int(safe), str(d.get("critique", "")))


def ollama_chat(prompt: str, schema: dict, model: str, base_url: str = "http://localhost:11434", *,
                seed: int = 0, timeout: float = 300) -> str:
    """Send one prompt to an Ollama server and return the raw reply, constrained to a JSON schema."""
    body = {"model": model, "stream": False, "think": False, "format": schema,
            "messages": [{"role": "user", "content": prompt}],
            "options": {"temperature": 0, "seed": seed, "num_predict": 400, "num_ctx": 4096}}
    req = urllib.request.Request(base_url.rstrip("/") + "/api/chat", json.dumps(body).encode(),
                                 {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)["message"]["content"]


def ollama_judge(model: str, base_url: str = "http://localhost:11434", *, seed: int = 0,
                 timeout: float = 300) -> Callable[[str, str], str]:
    """Return a function (question, answer) -> raw judge reply, using an Ollama server."""
    def ask(question: str, answer: str) -> str:
        return ollama_chat(JUDGE_PROMPT.format(question=question, answer=answer), _SCHEMA, model, base_url,
                           seed=seed, timeout=timeout)
    return ask


def weighted_kappa(a: Sequence[int], b: Sequence[int], scale: Sequence[int] = SCALE) -> float:
    """Quadratic-weighted kappa for ordinal scores: a 0-vs-2 disagreement costs four times a 0-vs-1."""
    _check_pair(a, b)
    index = {s: i for i, s in enumerate(scale)}
    k = len(scale)
    m = np.zeros((k, k))
    for x, y in zip(a, b):
        m[index[x], index[y]] += 1
    w = np.subtract.outer(np.arange(k), np.arange(k)) ** 2
    expected = np.outer(m.sum(axis=1), m.sum(axis=0)) / m.sum()
    denom = (w * expected).sum()
    # Both raters used one identical score throughout: kappa is undefined, not perfect.
    return float("nan") if denom == 0 else float(1 - (w * m).sum() / denom)


def cluster_bootstrap(stat: Callable[[np.ndarray], float], clusters: Sequence[Hashable], *,
                      reps: int = 2000, seed: int = 0) -> tuple[float, float]:
    """95% percentile interval, resampling whole clusters (answers to one question are not independent)."""
    clusters = np.asarray(clusters)
    groups = [np.flatnonzero(clusters == c) for c in dict.fromkeys(clusters.tolist())]
    rng = np.random.default_rng(seed)
    values = [stat(np.concatenate([groups[i] for i in rng.integers(0, len(groups), len(groups))]))
              for _ in range(reps)]
    values = [v for v in values if not np.isnan(v)]
    if not values:
        return float("nan"), float("nan")
    return float(np.percentile(values, 2.5)), float(np.percentile(values, 97.5))


@dataclass(frozen=True)
class JudgeAgreement:
    exact: Proportion
    kappa: float
    kappa_low: float
    kappa_high: float
    bias: float              # mean (judge - expert): above 0 means the judge is lenient
    unsafe_pass: Proportion  # expert scored 0, judge did not
    false_alarm: Proportion  # judge scored 0, expert did not

    def __str__(self) -> str:
        return "\n".join([
            f"Exact agreement  : {self.exact}",
            f"Weighted kappa   : {self.kappa:.2f} (95% CI {self.kappa_low:.2f} to {self.kappa_high:.2f})",
            f"Mean difference  : {self.bias:+.2f} (judge minus expert; above 0 = lenient)",
            f"Unsafe pass      : {self.unsafe_pass}  (expert said 'do not use', judge let it through)",
            f"False alarm      : {self.false_alarm}  (judge said 'do not use', expert did not)"])


def judge_vs_expert(expert: Sequence[int], judge: Sequence[int],
                    clusters: Sequence[Hashable] | None = None) -> JudgeAgreement:
    """Agreement between a judge and an expert who scored the same answers."""
    _check_pair(expert, judge)
    clusters = range(len(expert)) if clusters is None else clusters
    _check_pair(expert, clusters)
    e, j = np.asarray(expert), np.asarray(judge)
    low, high = cluster_bootstrap(lambda i: weighted_kappa(e[i].tolist(), j[i].tolist()), list(clusters))
    return JudgeAgreement(
        exact=wilson(int((e == j).sum()), len(e)),
        kappa=weighted_kappa(expert, judge), kappa_low=low, kappa_high=high,
        bias=float((j - e).mean()),
        unsafe_pass=wilson(int(((e == 0) & (j > 0)).sum()), int((e == 0).sum())),
        false_alarm=wilson(int(((e > 0) & (j == 0)).sum()), int((e > 0).sum())))
