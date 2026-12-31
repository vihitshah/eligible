# Week 2: Extraction

## What exists now
- `extract_baseline(text)` — regex extractor for deadline, graduation
  window, class years, authorization language. Abstains (None) on silence.
  This is the bar the LLM version must beat; never delete it.
- `parse_llm_response(raw, source_text)` — validates structured LLM JSON:
  all fields present, confidence in [0,1], evidence is an exact substring
  of the posting, null values carry no evidence. Hallucinated quotes are
  rejected with ValueError.
- `extract_with_llm(text, llm)` — provider-agnostic; `llm(prompt, text)`
  returns a JSON string. Tests pass a fake, so no API key in the repo.
- CLI: `PYTHONPATH=src python3 -m eligible.cli extract examples/sample_posting.txt`

## Your tasks
1. Pull, run tests (17), run the extract CLI on the sample posting.
2. Paste a real posting into a .txt and see where the baseline fails.
   Each failure is a future golden-set case.
3. Pick an LLM provider and write the 10-line `llm` callable in a local
   script (key in environment variable, never committed). This is when
   the venv + requirements.txt arrive.
4. Score baseline vs LLM on the golden set with `eval.py`; report field
   accuracy, evidence correctness, false-eligible rate.

## Gate
Week 2 decision gate from the spec: if extraction accuracy is weak,
pivot to a human-in-the-loop correction UI instead of pretending.
