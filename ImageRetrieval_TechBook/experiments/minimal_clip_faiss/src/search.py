from __future__ import annotations

import argparse

import numpy as np

from ir_common import ensure_dir, load_config, load_jsonl, now_ms, percentile, resolve_path, write_json, write_jsonl


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/baseline.yaml")
    parser.add_argument("--run-name", default=None)
    parser.add_argument("--top-k", type=int, default=None)
    args = parser.parse_args()

    try:
        import faiss
    except ImportError as exc:
        raise SystemExit("Please install dependencies first: pip install -r requirements.txt") from exc

    cfg = load_config(args.config)
    run_name = args.run_name or cfg["run"]["name"]
    top_k = args.top_k or int(cfg["search"].get("top_k", 10))

    index = faiss.read_index(str(resolve_path(cfg["paths"]["index"])))
    if hasattr(index, "hnsw"):
        ef_search = int(cfg["index"].get("hnsw", {}).get("efSearch", 64))
        index.hnsw.efSearch = ef_search

    xq = np.load(resolve_path(cfg["paths"]["query_vectors"])).astype("float32")
    image_rows = load_jsonl(cfg["paths"]["image_ids"])
    query_rows = load_jsonl(cfg["paths"]["query_ids"])

    if xq.shape[0] != len(query_rows):
        raise ValueError("Query vector count does not match query_ids.")

    run_dir = ensure_dir(resolve_path(cfg["paths"]["runs_dir"]) / run_name)
    results = []
    latencies = []
    for qi, qrow in enumerate(query_rows):
        q = xq[qi : qi + 1]
        t0 = now_ms()
        scores, indices = index.search(q, top_k)
        elapsed = now_ms() - t0
        latencies.append(elapsed)
        ranked = []
        for rank, (score, idx) in enumerate(zip(scores[0], indices[0]), start=1):
            if idx < 0:
                continue
            image_row = image_rows[int(idx)]
            ranked.append(
                {
                    "rank": rank,
                    "image_id": image_row["image_id"],
                    "score": float(score),
                    "path": image_row.get("path", ""),
                    "caption": image_row.get("caption", ""),
                    "category": image_row.get("category", ""),
                }
            )
        results.append({"query_id": qrow["query_id"], "query": qrow, "latency_ms": elapsed, "results": ranked})

    write_jsonl(run_dir / "results.jsonl", results)
    write_json(
        run_dir / "latency.json",
        {
            "queries": len(latencies),
            "mean_ms": sum(latencies) / max(1, len(latencies)),
            "p95_ms": percentile(latencies, 0.95),
            "top_k": top_k,
        },
    )
    print(f"Wrote search results: {run_dir / 'results.jsonl'}")


if __name__ == "__main__":
    main()
