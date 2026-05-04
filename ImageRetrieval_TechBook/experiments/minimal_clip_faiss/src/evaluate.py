from __future__ import annotations

import argparse
import math
from collections import defaultdict

from ir_common import load_config, load_csv, load_json, load_jsonl, resolve_path, write_json


def load_relevance(path: str) -> dict[str, dict[str, int]]:
    rows = load_csv(path)
    rel: dict[str, dict[str, int]] = defaultdict(dict)
    for row in rows:
        rel[row["query_id"]][row["image_id"]] = int(row["grade"])
    return rel


def dcg(grades: list[int]) -> float:
    return sum((2**g - 1) / math.log2(i + 2) for i, g in enumerate(grades))


def recall_at_k(results: list[dict], relevance: dict[str, dict[str, int]], k: int) -> float:
    scores = []
    for row in results:
        qid = row["query_id"]
        gold = {iid for iid, grade in relevance.get(qid, {}).items() if grade > 0}
        if not gold:
            continue
        pred = {r["image_id"] for r in row["results"][:k]}
        scores.append(len(pred & gold) / len(gold))
    return sum(scores) / max(1, len(scores))


def ndcg_at_k(results: list[dict], relevance: dict[str, dict[str, int]], k: int) -> float:
    scores = []
    for row in results:
        qid = row["query_id"]
        gold_map = relevance.get(qid, {})
        if not gold_map:
            continue
        grades = [gold_map.get(r["image_id"], 0) for r in row["results"][:k]]
        ideal = sorted([g for g in gold_map.values() if g > 0], reverse=True)[:k]
        denom = dcg(ideal)
        scores.append(dcg(grades) / denom if denom > 0 else 0.0)
    return sum(scores) / max(1, len(scores))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/baseline.yaml")
    parser.add_argument("--run-name", default=None)
    args = parser.parse_args()

    cfg = load_config(args.config)
    run_name = args.run_name or cfg["run"]["name"]
    run_dir = resolve_path(cfg["paths"]["runs_dir"]) / run_name
    results = load_jsonl(run_dir / "results.jsonl")
    relevance = load_relevance(cfg["paths"]["relevance"])
    latency = load_json(run_dir / "latency.json")

    metrics = {
        "run_name": run_name,
        "queries": len(results),
        "evaluated_queries": sum(1 for r in results if relevance.get(r["query_id"])),
        "mean_latency_ms": latency.get("mean_ms", 0.0),
        "p95_latency_ms": latency.get("p95_ms", 0.0),
    }
    for k in cfg["evaluation"].get("ks", [1, 5, 10]):
        metrics[f"recall_at_{k}"] = recall_at_k(results, relevance, int(k))
    ndcg_k = int(cfg["evaluation"].get("ndcg_k", 10))
    metrics[f"ndcg_at_{ndcg_k}"] = ndcg_at_k(results, relevance, ndcg_k)
    write_json(run_dir / "metrics.json", metrics)
    print(f"Wrote metrics: {run_dir / 'metrics.json'}")


if __name__ == "__main__":
    main()
