#!/usr/bin/env python3
import argparse
import csv
from pathlib import Path

DEFAULT_WEIGHTS = {
    "fundamental": 0.35,
    "technical": 0.30,
    "flow": 0.20,
    "event": 0.15,
}

RISK_PENALTY_CAP = 0.30


def parse_weights(text: str):
    weights = {}
    for chunk in text.split(","):
        chunk = chunk.strip()
        if not chunk:
            continue
        if "=" not in chunk:
            raise ValueError(f"invalid weight item: {chunk}")
        key, value = chunk.split("=", 1)
        key = key.strip()
        if key not in DEFAULT_WEIGHTS:
            raise ValueError(f"unknown factor: {key}")
        weights[key] = float(value)
    merged = dict(DEFAULT_WEIGHTS)
    merged.update(weights)
    total = sum(merged.values())
    if total <= 0:
        raise ValueError("weight sum must be > 0")
    return {k: v / total for k, v in merged.items()}


def clamp01(value: float) -> float:
    return max(0.0, min(1.0, value))


def to_float(row, key):
    raw = row.get(key, "")
    if raw is None or str(raw).strip() == "":
        raise ValueError(f"missing value in column: {key}")
    return float(raw)


def compute_score(row, weights):
    factor = 0.0
    for key, w in weights.items():
        factor += clamp01(to_float(row, key)) * w
    risk_flag = clamp01(float(row.get("risk_flag", 0) or 0))
    penalty = risk_flag * RISK_PENALTY_CAP
    final_score = max(0.0, factor - penalty)
    return factor, penalty, final_score


def run(input_path: Path, output_path: Path, weights):
    with input_path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    required = ["ticker", "name", "fundamental", "technical", "flow", "event"]
    missing = [c for c in required if c not in (reader.fieldnames or [])]
    if missing:
        raise ValueError(f"missing required columns: {', '.join(missing)}")

    scored = []
    for row in rows:
        factor, penalty, final_score = compute_score(row, weights)
        out = dict(row)
        out["factor_score"] = f"{factor:.6f}"
        out["risk_penalty"] = f"{penalty:.6f}"
        out["final_score"] = f"{final_score:.6f}"
        scored.append(out)

    scored.sort(key=lambda r: float(r["final_score"]), reverse=True)

    for i, row in enumerate(scored, start=1):
        row["rank"] = str(i)

    out_cols = ["rank", "ticker", "name", "final_score", "factor_score", "risk_penalty"]
    dynamic_cols = [c for c in (reader.fieldnames or []) if c not in out_cols]
    fieldnames = out_cols + dynamic_cols

    with output_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(scored)


def main():
    parser = argparse.ArgumentParser(description="Rank A-share candidates by multi-factor scoring.")
    parser.add_argument("--input", required=True, help="Input CSV path")
    parser.add_argument("--output", required=True, help="Output CSV path")
    parser.add_argument(
        "--weights",
        default="",
        help="Override weights, e.g. fundamental=0.4,technical=0.3,flow=0.2,event=0.1",
    )
    args = parser.parse_args()

    weights = parse_weights(args.weights) if args.weights else dict(DEFAULT_WEIGHTS)
    run(Path(args.input), Path(args.output), weights)


if __name__ == "__main__":
    main()
