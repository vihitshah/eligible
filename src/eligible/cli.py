from __future__ import annotations

import argparse
import json
from pathlib import Path

from .catalog import filter_catalog, load_catalog
from .deadlines import upcoming_deadlines
from .models import StudentProfile
from .extraction import FIELDS, extract_baseline, extract_with_llm
from .rules import evaluate


def _print_opportunity(o) -> None:
    print(f"- {o.organization} — {o.program} [{o.type}/{o.status}]")
    print(f"  deadline: {o.deadline or 'not stated'} | auth: {o.authorization}"
          f" | verified: {o.last_verified}")
    if o.official_url:
        print(f"  {o.official_url}")


def main() -> None:
    parser = argparse.ArgumentParser(prog="eligible")
    sub = parser.add_subparsers(dest="command", required=True)

    p_list = sub.add_parser("list", help="List catalog entries")
    p_list.add_argument("--type")
    p_list.add_argument("--status")
    p_list.add_argument("--authorization")
    p_list.add_argument("--query")

    sub.add_parser("deadlines", help="Upcoming deadlines, soonest first")

    p_extract = sub.add_parser("extract", help="Baseline-extract a posting text file")
    p_extract.add_argument("posting", help="Path to posting .txt")
    p_extract.add_argument("--llm", choices=["anthropic"], default=None,
                           help="Use an LLM instead of the regex baseline")

    p_eval = sub.add_parser(
        "eval", help="Score authorization extraction on golden evidence")
    p_eval.add_argument("--llm", choices=["anthropic"], default=None,
                        help="Use an LLM instead of the regex baseline")

    p_check = sub.add_parser("check", help="Evaluate catalog vs a profile")
    p_check.add_argument("profile", help="Path to profile JSON")

    args = parser.parse_args()
    catalog = load_catalog()

    if args.command == "list":
        for opp in filter_catalog(catalog, type=args.type,
                                  status=args.status,
                                  authorization=args.authorization,
                                  query=args.query):
            _print_opportunity(opp)
    elif args.command == "deadlines":
        for d, opp in upcoming_deadlines(catalog):
            print(f"{d.isoformat()}  {opp.organization} — {opp.program}")
    elif args.command == "extract":
        text = Path(args.posting).read_text()
        if args.llm == "anthropic":
            from .providers import anthropic_llm
            result = extract_with_llm(text, anthropic_llm())
        else:
            result = extract_baseline(text)
        for name in FIELDS:
            f = getattr(result, name)
            print(f"{name}: {f.value!r} (confidence {f.confidence})")
            if f.evidence:
                print(f"  evidence: {f.evidence!r}")
    elif args.command == "eval":
        from .eval import load_golden, score_authorization_extraction
        if args.llm == "anthropic":
            from .providers import anthropic_llm
            llm = anthropic_llm()
            extractor = lambda text: extract_with_llm(text, llm)
            label = "anthropic"
        else:
            extractor = extract_baseline
            label = "baseline"
        result = score_authorization_extraction(load_golden(), extractor)
        print(f"{label}: {result['accuracy']:.1%} authorization accuracy "
              f"({sum(r['correct'] for r in result['rows'])}/"
              f"{result['n']}), false_cpt={result['false_cpt']}")
        for row in result["rows"]:
            if not row["correct"]:
                print(f"  MISS {row['id']}: expected {row['expected']}, "
                      f"got {row['predicted']} from {row['language']!r}")
    elif args.command == "check":
        data = json.loads(Path(args.profile).read_text())
        profile = StudentProfile(**data)
        for opp in catalog:
            verdict = evaluate(profile, opp)
            print(f"[{verdict.status.value:10}] {opp.organization} — "
                  f"{opp.program}")
            for reason in verdict.reasons:
                print(f"             {reason}")
            for q in verdict.questions_to_ask:
                print(f"             ? {q}")


if __name__ == "__main__":
    main()
