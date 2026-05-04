from __future__ import annotations

import argparse
import csv
from collections import defaultdict

from ir_common import ensure_dir, load_config, load_csv, load_json, load_jsonl, resolve_path


def load_relevance(path: str) -> dict[str, dict[str, int]]:
    rows = load_csv(path)
    rel: dict[str, dict[str, int]] = defaultdict(dict)
    for row in rows:
        rel[row["query_id"]][row["image_id"]] = int(row["grade"])
    return rel


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/baseline.yaml")
    parser.add_argument("--run-name", default=None)
    parser.add_argument("--top-k", type=int, default=10)
    args = parser.parse_args()

    cfg = load_config(args.config)
    run_name = args.run_name or cfg["run"]["name"]
    run_dir = resolve_path(cfg["paths"]["runs_dir"]) / run_name
    report_dir = ensure_dir(resolve_path(cfg["paths"]["reports_dir"]) / run_name)
    results = load_jsonl(run_dir / "results.jsonl")
    relevance = load_relevance(cfg["paths"]["relevance"])
    metrics_path = run_dir / "metrics.json"
    metrics = load_json(metrics_path) if metrics_path.exists() else {}

    bad_rows = []
    for row in results:
        qid = row["query_id"]
        gold = {iid for iid, grade in relevance.get(qid, {}).items() if grade > 0}
        top = row["results"][: args.top_k]
        hit = any(r["image_id"] in gold for r in top)
        if hit:
            continue
        for r in top:
            bad_rows.append(
                {
                    "query_id": qid,
                    "query_type": row["query"].get("query_type", ""),
                    "query_text": row["query"].get("text", ""),
                    "rank": r["rank"],
                    "image_id": r["image_id"],
                    "score": f"{r['score']:.6f}",
                    "candidate_caption": r.get("caption", ""),
                    "candidate_path": r.get("path", ""),
                    "error_type": "miss_top_k",
                    "action": "inspect query, relevance labels, embedding, and filters",
                }
            )

    bad_csv = report_dir / "bad_cases.csv"
    with bad_csv.open("w", encoding="utf-8", newline="") as f:
        fieldnames = [
            "query_id",
            "query_type",
            "query_text",
            "rank",
            "image_id",
            "score",
            "candidate_caption",
            "candidate_path",
            "error_type",
            "action",
        ]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(bad_rows)

    summary = report_dir / "summary.md"
    with summary.open("w", encoding="utf-8") as f:
        f.write(f"# Error report: {run_name}\n\n")
        if metrics:
            f.write("## Metrics\n\n")
            for key, value in metrics.items():
                f.write(f"- `{key}`: {value}\n")
            f.write("\n")
        f.write("## Bad cases\n\n")
        f.write(f"- missed queries in Top-{args.top_k}: {len({r['query_id'] for r in bad_rows})}\n")
        f.write(f"- rows in `bad_cases.csv`: {len(bad_rows)}\n\n")
        f.write("Use `bad_cases.csv` to manually fill more specific `error_type` values.\n")

    print(f"Wrote report: {summary}")


if __name__ == "__main__":
    main()
