import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from eligible.catalog import filter_catalog, load_catalog
from eligible.deadlines import parse_deadline, upcoming_deadlines
from eligible.models import StudentProfile, VerdictStatus
from eligible.rules import classify_authorization_language, evaluate

PROFILE = StudentProfile(
    school="UCLA", major="Computer Science", graduation_year=2030,
    graduation_month=6, class_year="freshman", visa="F-1")


def find(catalog, org, program_part):
    return next(o for o in catalog
                if o.organization == org and program_part in o.program)


class CatalogTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = load_catalog()

    def test_catalog_loads_with_verified_dates(self):
        self.assertGreaterEqual(len(self.catalog), 20)
        self.assertTrue(all(o.last_verified for o in self.catalog))

    def test_open_early_insight_filter(self):
        open_insights = filter_catalog(
            self.catalog, type="early_insight", status="open")
        names = {o.program for o in open_insights}
        self.assertTrue(any("FTTP" in n for n in names))

    def test_fttp_unclear_not_guessed_no_cpt(self):
        fttp = find(self.catalog, "Jane Street", "FTTP")
        verdict = evaluate(PROFILE, fttp)
        # Authorization not stated -> UNCLEAR with a question, never a
        # silent "no CPT needed".
        self.assertEqual(verdict.status, VerdictStatus.UNCLEAR)
        self.assertTrue(verdict.questions_to_ask)

    def test_drw_ineligible_for_2030(self):
        drw = find(self.catalog, "DRW", "Discover DRW")
        self.assertEqual(evaluate(PROFILE, drw).status,
                         VerdictStatus.INELIGIBLE)

    def test_bain_sophomore_only(self):
        bain = find(self.catalog, "Bain", "Kickstart")
        self.assertEqual(evaluate(PROFILE, bain).status,
                         VerdictStatus.INELIGIBLE)

    def test_ramp_graduation_window_ok_but_cpt_question(self):
        ramp = find(self.catalog, "Ramp", "Backend")
        verdict = evaluate(PROFILE, ramp)
        self.assertEqual(verdict.status, VerdictStatus.UNCLEAR)
        self.assertTrue(any("CPT" in q for q in verdict.questions_to_ask))

    def test_deadlines_sorted(self):
        upcoming = upcoming_deadlines(self.catalog, today=date(2026, 12, 30))
        dates = [d for d, _ in upcoming]
        self.assertEqual(dates, sorted(dates))
        self.assertEqual(dates[0], date(2027, 1, 22))  # DRW, soonest open

    def test_parse_deadline(self):
        self.assertEqual(parse_deadline("2027-01-31 23:59 ET"),
                         date(2027, 1, 31))
        self.assertIsNone(parse_deadline("not_stated"))


class TaxonomyTests(unittest.TestCase):
    def test_citizenship_hard_stop(self):
        flag, _ = classify_authorization_language(
            "Applicants must be a U.S. citizen.")
        self.assertEqual(flag, "citizenship_required")

    def test_no_sponsorship_is_unclear(self):
        flag, _ = classify_authorization_language(
            "We do not sponsor visas for this role.")
        self.assertEqual(flag, "unclear")

    def test_silence_is_not_stated(self):
        flag, _ = classify_authorization_language("Join our summer program!")
        self.assertEqual(flag, "not_stated")

    def test_explicit_cpt_welcome_outranks_no_sponsorship(self):
        flag, _ = classify_authorization_language(
            "F-1 students on CPT or OPT are welcome. "
            "We will not sponsor new visas.")
        self.assertEqual(flag, "cpt_required")

    def test_no_cpt_is_hard_stop(self):
        flag, _ = classify_authorization_language(
            "We do not offer visa sponsorship, CPT, or OPT.")
        self.assertEqual(flag, "citizenship_required")

    def test_us_person_export_control_is_hard_stop(self):
        flag, _ = classify_authorization_language(
            "Applicants must be U.S. persons under ITAR export controls.")
        self.assertEqual(flag, "citizenship_required")


if __name__ == "__main__":
    unittest.main()


class GoldenSetTests(unittest.TestCase):
    def test_golden_has_32_labeled_entries(self):
        from eligible.eval import load_golden, verdict_distribution
        golden = load_golden()
        self.assertEqual(golden["count"], 32)
        self.assertTrue(all(e["label_reason"] for e in golden["entries"]))
        dist = verdict_distribution(golden)
        self.assertEqual(dist["eligible"], 5)
        self.assertEqual(dist["unclear"], 12)
        self.assertEqual(dist["ineligible"], 15)

    def test_rules_agree_with_golden_labels(self):
        from eligible.eval import load_golden, score_verdicts
        from eligible.models import Opportunity
        golden = load_golden()
        predicted = {}
        for entry in golden["entries"]:
            fields = entry["fields"]
            opp = Opportunity(
                organization=entry["organization"],
                program=entry["program"], type=entry["type"],
                official_url=entry["official_url"], status=entry["status"],
                deadline=fields["deadline"],
                eligibility=fields["eligibility"],
                authorization=fields["authorization"],
                last_verified=entry["source_last_verified"])
            predicted[entry["id"]] = evaluate(PROFILE, opp).status.value
        result = score_verdicts(predicted, golden)
        self.assertEqual(result["accuracy"], 1.0)
        self.assertEqual(result["false_eligible"], 0)

    def test_authorization_extraction_scoring(self):
        from eligible.eval import load_golden, score_authorization_extraction
        from eligible.extraction import extract_baseline
        result = score_authorization_extraction(load_golden(),
                                                extract_baseline)
        self.assertEqual(result["n"], 32)
        self.assertEqual(result["false_cpt"], 0)
        self.assertGreater(result["accuracy"], 0.5)

    def test_authorization_scoring_records_errors(self):
        from eligible.eval import load_golden, score_authorization_extraction
        def boom(text):
            raise ValueError("bad llm response")
        result = score_authorization_extraction(load_golden(), boom)
        self.assertEqual(result["accuracy"], 0)
        self.assertTrue(all(r["predicted"] == "error"
                            for r in result["rows"]))


class ExtractionTests(unittest.TestCase):
    SAMPLE = (
        "Backend Intern. Currently pursuing a B.S. in Computer Science, "
        "graduating December 2027 or later. Applicants must be authorized "
        "to work in the United States. Application deadline: March 15, 2027.")

    def test_baseline_extracts_eligibility_fields(self):
        from eligible.extraction import extract_baseline
        result = extract_baseline(self.SAMPLE)
        self.assertIn("2027", result.graduation_window.value)
        self.assertIn("authorized to work",
                      result.authorization_language.value)
        self.assertIn("March 15, 2027", result.deadline.value)
        # Evidence must be exact quotes.
        for f in (result.deadline, result.graduation_window,
                  result.authorization_language):
            self.assertIn(f.evidence, self.SAMPLE)

    def test_baseline_abstains_on_silence(self):
        from eligible.extraction import extract_baseline
        result = extract_baseline("Join our fun summer program!")
        self.assertIsNone(result.authorization_language.value)
        self.assertIsNone(result.deadline.value)

    def test_llm_response_validation_rejects_hallucinated_evidence(self):
        import json as _json
        from eligible.extraction import FIELDS, parse_llm_response
        payload = {name: {"value": None, "evidence": "", "confidence": 1.0}
                   for name in FIELDS}
        payload["deadline"] = {"value": "March 15, 2027",
                               "evidence": "not in the posting",
                               "confidence": 0.9}
        with self.assertRaises(ValueError):
            parse_llm_response(_json.dumps(payload), self.SAMPLE)

    def test_llm_response_accepts_exact_evidence(self):
        import json as _json
        from eligible.extraction import FIELDS, extract_with_llm
        payload = {name: {"value": None, "evidence": "", "confidence": 1.0}
                   for name in FIELDS}
        payload["deadline"] = {"value": "March 15, 2027",
                               "evidence": "March 15, 2027",
                               "confidence": 0.95}
        result = extract_with_llm(
            self.SAMPLE, lambda prompt, text: _json.dumps(payload))
        self.assertEqual(result.deadline.value, "March 15, 2027")

    def test_llm_malformed_json_retries_once(self):
        import json as _json
        from eligible.extraction import FIELDS, extract_with_llm
        payload = {name: {"value": None, "evidence": "", "confidence": 1.0}
                   for name in FIELDS}
        responses = iter(["{not json", "```json\n"
                          + _json.dumps(payload)[:-1] + ",}\n```"])
        result = extract_with_llm(
            self.SAMPLE, lambda prompt, text: next(responses))
        self.assertIsNone(result.deadline.value)


class ClassYearContextTests(unittest.TestCase):
    def test_marketing_first_year_is_not_class_year(self):
        from eligible.extraction import extract_baseline
        text = "The median customer grows revenue 16% in their first year."
        self.assertIsNone(extract_baseline(text).class_years.value)

    def test_first_year_students_matches(self):
        from eligible.extraction import extract_baseline
        text = "Open to first-year students in STEM."
        self.assertEqual(extract_baseline(text).class_years.value,
                         "first-year students")

    def test_plural_sophomores_evidence_whole(self):
        from eligible.extraction import extract_baseline
        text = "Sophomores graduating June 2029."
        self.assertEqual(extract_baseline(text).class_years.value,
                         "Sophomores")


class ProviderTests(unittest.TestCase):
    def test_anthropic_callable_with_fake_client(self):
        import json as _json
        from eligible.extraction import FIELDS, extract_with_llm
        from eligible.providers import anthropic_llm

        payload = {name: {"value": None, "evidence": "", "confidence": 1.0}
                   for name in FIELDS}

        class Block:
            type = "text"
            text = _json.dumps(payload)

        class FakeMessages:
            def create(self, **kwargs):
                assert kwargs["model"]
                return type("Msg", (), {"content": [Block()]})()

        fake = type("Client", (), {"messages": FakeMessages()})()
        result = extract_with_llm("A posting.", anthropic_llm(client=fake))
        self.assertIsNone(result.deadline.value)

    def test_missing_api_key_raises_clear_error(self):
        import os
        from unittest.mock import patch
        from eligible.providers import anthropic_llm
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(RuntimeError):
                anthropic_llm()
