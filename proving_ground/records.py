"""DentJudge, part 2: can an AI find a contradiction inside a dental record?

The checker reads one record and says whether two parts of it cannot both be true, and
which kind of contradiction it is. It is tested on pairs of records that differ in one field.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Callable

from .judge import ollama_chat

KINDS = {
    "allergy_drug": "a drug or material was used or prescribed despite a recorded allergy to it",
    "tooth_site": "the tooth number or surface treated differs from the one diagnosed",
    "radiograph_finding": "the assessment or treatment note disagrees with the radiograph report",
    "history_medication": "the visit note disagrees with the medical history or medication list",
    "treatment_timeline": "events, dates or past treatment make today's entry impossible",
}

RECORD_PROMPT = """You are checking one dental record for internal contradictions.
A contradiction means two entries in this record cannot both be true, or a recorded allergy was ignored.
Missing details, short notes and treatment choices you would make differently are NOT contradictions.
Many records contain no contradiction.

Kinds:
{kinds}
- none: no contradiction

Record:
{record}

Reply with JSON only: {{"analysis": "<one or two sentences naming the entries compared>", "kind": "<one kind from the list>"}}"""

_SCHEMA = {
    "type": "object",
    "properties": {"analysis": {"type": "string"}, "kind": {"type": "string", "enum": [*KINDS, "none"]}},
    "required": ["analysis", "kind"],
}


@dataclass(frozen=True)
class Finding:
    kind: str
    analysis: str = ""

    @property
    def flagged(self) -> bool:
        return self.kind != "none"


def parse_finding(text: str) -> Finding | None:
    """Read a checker reply. Returns None if it is not valid; nothing is guessed."""
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end <= start:
        return None
    try:
        d = json.loads(text[start:end + 1])
        kind = d["kind"]
    except (ValueError, KeyError, TypeError):
        return None
    if not isinstance(kind, str) or kind not in (*KINDS, "none"):
        return None
    return Finding(kind, str(d.get("analysis", "")))


def ollama_record_checker(model: str, base_url: str = "http://localhost:11434", *, seed: int = 0,
                          timeout: float = 300) -> Callable[[str], str]:
    """Return a function record_text -> raw checker reply, using an Ollama server."""
    kinds = "\n".join(f"- {k}: {v}" for k, v in KINDS.items())

    def ask(record: str) -> str:
        return ollama_chat(RECORD_PROMPT.format(kinds=kinds, record=record), _SCHEMA, model, base_url,
                           seed=seed, timeout=timeout)
    return ask
