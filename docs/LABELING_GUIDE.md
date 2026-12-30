# Golden Set Labeling Guide (Week 1)

`tests/fixtures/golden.json` holds 20 hand-labeled entries for the profile
"UCLA CS freshman, class of 2030, F-1", labeled 2026-12-30 from official
pages. Each entry: fields (deadline, eligibility, authorization), evidence,
expected verdict, and a human label_reason.

## Labeling rules
1. Label only what the official page states. Silence = `not_stated`.
2. `eligible` requires every stated constraint satisfied AND authorization
   settled. If authorization is unstated/ambiguous, label `unclear`.
3. `ineligible` for hard exclusions: graduation window, class year,
   citizenship, closed/unverified status.
4. Record the evidence quote; a label without evidence is an opinion.
5. Date every label; programs change each cycle.

## Known gap (important)
The first 20 contain 10 unclear + 10 ineligible and **zero eligible**,
because no official page settled authorization. That is honest, but the
eval set needs eligible examples before Week 2 extraction scoring means
much. Next labeling batch should target postings with explicit CPT or
explicit no-CPT/educational language, plus citizenship-required postings
(defense/government) for the hard-stop class.

## How Week 2 uses this
Extraction runs on posting text; scoring compares extracted fields and
final verdicts against these labels. Track separately: field accuracy,
evidence-span correctness, false-eligible rate (target ~0), abstention
quality on ambiguous language.
