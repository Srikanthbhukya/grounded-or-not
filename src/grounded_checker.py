"""A transparent lexical baseline for checking answer claims against a reference."""
from __future__ import annotations

import argparse
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

_STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "been", "by", "can", "for", "from",
    "has", "have", "in", "is", "it", "its", "of", "on", "or", "that", "the", "their",
    "this", "to", "was", "were", "will", "with", "would",
}


def _tokens(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+(?:'[a-z]+)?", text.lower())


def _terms(text: str) -> set[str]:
    return {token for token in _tokens(text) if token not in _STOPWORDS and len(token) > 1}


def split_claims(answer: str) -> list[str]:
    """Split prose into sentence-like claims, ignoring empty fragments."""
    return [part.strip() for part in re.split(r"(?<=[.!?])\s+|\n+", answer.strip()) if part.strip()]


@dataclass(frozen=True)
class ClaimVerdict:
    claim: str
    verdict: str
    overlap: float
    evidence: str
    reason: str


def check_claim(reference: str, claim: str) -> ClaimVerdict:
    """Classify a claim using lexical coverage against the closest reference sentence.

    This is intentionally a baseline, not semantic entailment. High overlap means
    high overlap means supported, low overlap means unsupported, and the middle is uncertain.
    """
    claim_terms = _terms(claim)
    if not claim_terms:
        return ClaimVerdict(claim, "uncertain", 0.0, "", "Claim has no checkable content words.")

    reference_sentences = split_claims(reference)
    best_sentence = ""
    best_matched: set[str] = set()
    for sentence in reference_sentences:
        matched = claim_terms & _terms(sentence)
        if len(matched) > len(best_matched):
            best_sentence = sentence
            best_matched = matched

    score = len(best_matched) / len(claim_terms)
    if score >= 0.6:
        verdict = "supported"
        reason = "Most claim terms appear in one reference sentence."
    elif score < 0.25:
        verdict = "unsupported"
        reason = "Little claim wording appears in any one reference sentence."
    else:
        verdict = "uncertain"
        reason = "Some claim wording appears in one reference sentence, but coverage is incomplete."

    return ClaimVerdict(claim, verdict, round(score, 2), best_sentence, reason)


def check_answer(reference: str, answer: str) -> list[ClaimVerdict]:
    return [check_claim(reference, claim) for claim in split_claims(answer)]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check answer claims against a reference text.")
    parser.add_argument("--reference-file", type=Path, required=True, help="Path to policy/reference text")
    parser.add_argument("--answer-file", type=Path, required=True, help="Path to generated answer text")
    args = parser.parse_args(argv)
    try:
        reference = args.reference_file.read_text(encoding="utf-8")
        answer = args.answer_file.read_text(encoding="utf-8")
    except OSError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    import json
    print(json.dumps([asdict(item) for item in check_answer(reference, answer)], indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
