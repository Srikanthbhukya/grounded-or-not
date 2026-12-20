# Grounded or not

A small, dependency-free checker for comparing answer claims with a reference policy. It is a transparent lexical baseline: it reports `supported`, `unsupported`, or `uncertain` for each sentence, along with a term-overlap score and matching words.

## Run

```bash
python3 -m unittest discover -s tests -v
python3 -m src.grounded_checker --reference-file examples/reference.txt --answer-file examples/supported.txt
```

Try the other examples by replacing `supported.txt` with `unsupported.txt` or `uncertain.txt`.

## Examples

- `examples/supported.txt`: wording is substantially present in the reference.
- `examples/unsupported.txt`: key details are absent.
- `examples/uncertain.txt`: partial wording overlap earns a cautious verdict.

## What it does and does not establish

The score is the fraction of non-stopword claim terms found in the single reference sentence with the most overlap. At 60% or more it returns supported, below 25% unsupported, and between those values uncertain. The closest reference sentence is shown as evidence so a reviewer can inspect it.

This does not understand paraphrases, scope, dates, quantities, or which evidence belongs together. Negation is not reliably interpreted. Treat the verdict as a triage hint, not proof of factual support; review the reference and claim before relying on it.

## With more time

I would add focused checks for numbers, scope, and contradictions, then expand the examples to cover those failure modes.
