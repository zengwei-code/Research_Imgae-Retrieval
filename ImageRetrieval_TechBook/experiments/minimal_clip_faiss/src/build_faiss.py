from __future__ import annotations

import argparse
import time

import numpy as np

from ir_common import load_config, resolve_path, write_json


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/baseline.yaml")
    parser.add_argument("--index-type", choices=["flat", "hnsw"], default=None)
    args = parser.parse_args()

    try:
        import faiss
    except ImportError as exc:
        raise SystemExit("Please install dependencies first: pip install -r requirements.txt") from exc

    cfg = load_config(args.config)
    index_type = args.index_type or cfg["index"].get("type", "flat")
    metric = cfg["index"].get("metric", "ip")
    if metric != "ip":
        raise ValueError("This baseline currently supports metric=ip with normalized vectors.")

    xb = np.load(resolve_path(cfg["paths"]["image_vectors"])).astype("float32")
    if xb.ndim != 2:
        raise ValueError("Image vectors must be a 2D matrix.")
    d = xb.shape[1]

    t0 = time.perf_counter()
    if index_type == "flat":
        index = faiss.IndexFlatIP(d)
    elif index_type == "hnsw":
        params = cfg["index"].get("hnsw", {})
        index = faiss.IndexHNSWFlat(d, int(params.get("M", 32)), faiss.METRIC_INNER_PRODUCT)
        index.hnsw.efConstruction = int(params.get("efConstruction", 200))
    else:
        raise ValueError(f"Unsupported index type: {index_type}")
    index.add(xb)
    build_seconds = time.perf_counter() - t0

    out_index = resolve_path(cfg["paths"]["index"])
    out_index.parent.mkdir(parents=True, exist_ok=True)
    faiss.write_index(index, str(out_index))

    meta = {
        "index_type": index_type,
        "metric": metric,
        "vectors": int(xb.shape[0]),
        "dim": int(d),
        "build_seconds": build_seconds,
        "index_path": str(out_index),
        "config": cfg["index"],
    }
    write_json(cfg["paths"]["index_meta"], meta)
    print(f"Wrote FAISS {index_type} index with {xb.shape[0]} vectors: {out_index}")


if __name__ == "__main__":
    main()
