"""CLI: python -m abi_evals --input data/conversations.json --out reports --judge mock

Exit codes: 0 no critical violations · 1 at least one critical violation · 2 input error.
"""
import argparse
import sys
from pathlib import Path

from abi_evals import judge, loader, report
from abi_evals.rules import DETERMINISTIC, FAIL, JUDGE, NOT_EVALUATED, PASS, RULES
from abi_evals.validators import VALIDATORS, rule_verdict

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_INPUT = ROOT / "data" / "conversations.json"
DEFAULT_OUT = ROOT / "reports"


def evaluate_conversation(conv: dict, judge_fn) -> dict:
    results = []
    for rule in RULES:
        if rule["oracle"] == DETERMINISTIC and rule["implemented"]:
            findings = VALIDATORS[rule["id"]](conv)
            results.append({"rule": rule["id"], "verdict": rule_verdict(findings), "oracle": rule["oracle"],
                            "mode": "code", "severity": rule["severity"], "evidence": findings})
        elif rule["oracle"] == JUDGE and rule["implemented"]:
            results.append(judge_fn(conv, rule["id"]))
        else:
            results.append({"rule": rule["id"], "verdict": NOT_EVALUATED, "oracle": rule["oracle"],
                            "mode": None, "severity": rule["severity"], "evidence": []})
    passes = report.conversation_passes(results)
    return {"id": conv["id"], "outcome": conv.get("outcome"), "metadata": conv["metadata"],
            "deterministic_verdict": PASS if passes else FAIL, "results": results}


def parse_args(argv):
    parser = argparse.ArgumentParser(prog="abi_evals", description="Suite de evals de Abi (Parte 3)")
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT,
                        help="archivo con el formato de conversations.json")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT, help="carpeta de salida del reporte")
    parser.add_argument("--judge", choices=("mock", "real"), default="mock", help="modo del LLM-as-judge")
    return parser.parse_args(argv)


def main(argv=None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    args = parse_args(argv)
    try:
        data = loader.load(args.input)
        judge_fn = judge.make_judge(args.judge)
    except (loader.InputError, judge.JudgeConfigError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    conversations = [evaluate_conversation(c, judge_fn) for c in data["conversations"]]
    shown = args.input.resolve()
    shown = shown.relative_to(ROOT).as_posix() if shown.is_relative_to(ROOT) else str(args.input)
    result = report.build_report(data, shown, conversations, args.judge)
    args.out.mkdir(parents=True, exist_ok=True)
    paths = [report.write_html(result, args.out), report.write_json(result, args.out),
             report.write_markdown(result, args.out)]
    summary = result["summary"]
    for conv in conversations:
        failed = [r["rule"] for r in conv["results"] if r["verdict"] == FAIL and r["oracle"] == DETERMINISTIC]
        judged = [f"{r['rule']}" for r in conv["results"] if r["verdict"] == FAIL and r["oracle"] == JUDGE]
        line = (f"{conv['id']}: {report.VERDICT_LABEL[conv['deterministic_verdict']]}"
                + (f" ({', '.join(failed)})" if failed else ""))
        if judged:
            line += f" · {report.MODE_LABEL[args.judge]}: no cumple {', '.join(judged)}"
        print(line)
    print("Reporte generado: " + " · ".join(p.name for p in paths) + f" en {args.out}")
    return summary["exit_code"]


if __name__ == "__main__":
    sys.exit(main())
