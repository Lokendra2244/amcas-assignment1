"""Compare results/<part>/summary.json with the numbers printed in the report.

    python scripts/compare_to_report.py [partA partB ...]      (default: every part that has results)

Writes results/comparison.md and exits with status 1 if any number differs.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402


def lookup(data, path: str):
    for key in path.split("."):
        data = data[int(key)] if isinstance(data, list) else data[key]
    return data


def tolerance(printed: str) -> float:
    decimals = len(printed.split(".")[1]) if "." in printed else 0
    return 0.5 * 10 ** -decimals * 1.0001


def main():
    expected = json.loads((Path(__file__).with_name("report_values.json")).read_text())
    parts = sys.argv[1:] or [p for p in expected if not p.startswith("_")]
    lines, bad, checked = ["| Part | Quantity | Report | Rerun | |", "|---|---|---|---|---|"], 0, 0
    for part in parts:
        summary = common.RESULTS / part / "summary.json"
        if not summary.exists():
            print(f"{part}: no results ({summary}), skipped")
            continue
        data = json.loads(summary.read_text())
        for entry in expected[part]:
            label, path, want = entry[:3]
            got = lookup(data, path)
            if isinstance(want, bool):
                ok = got == want
            else:
                tol = entry[3] * 1.0001 if len(entry) > 3 else tolerance(want)
                ok = abs(float(got) - float(want)) <= tol
            checked += 1
            bad += not ok
            lines.append(f"| {part} | {label} | {want} | {got} | {'ok' if ok else '**DIFFERS**'} |")
    out = common.RESULTS / "comparison.md"
    out.write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    print(f"\n{checked - bad} of {checked} report numbers reproduced" + (f", {bad} differ" if bad else "")
          + f" (table: {out})")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
