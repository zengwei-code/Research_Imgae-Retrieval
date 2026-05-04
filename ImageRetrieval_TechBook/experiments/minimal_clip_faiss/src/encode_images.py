from __future__ import annotations

import argparse

import numpy as np
from PIL import Image
from tqdm import tqdm

from ir_common import batched, choose_device, load_config, load_csv, require_columns, resolve_path, write_jsonl


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/baseline.yaml")
    args = parser.parse_args()

    try:
        import open_clip
        import torch
        import torch.nn.functional as F
    except ImportError as exc:
        raise SystemExit("Please install dependencies first: pip install -r requirements.txt") from exc

    cfg = load_config(args.config)
    rows = load_csv(cfg["paths"]["manifest"])
    require_columns(rows, ["image_id", "path"], cfg["paths"]["manifest"])

    device = choose_device(cfg)
    model_name = cfg["model"]["name"]
    pretrained = cfg["model"]["pretrained"]
    batch_size = int(cfg["model"].get("batch_size", 16))
    normalize = bool(cfg["model"].get("normalize", True))

    model, _, preprocess = open_clip.create_model_and_transforms(model_name, pretrained=pretrained, device=device)
    model.eval()

    ids: list[dict[str, str]] = []
    vectors: list[np.ndarray] = []
    with torch.no_grad():
        for batch in tqdm(list(batched(rows, batch_size)), desc="encode images"):
            images = []
            kept_rows = []
            for row in batch:
                path = resolve_path(row["path"])
                try:
                    image = Image.open(path).convert("RGB")
                except Exception as exc:
                    raise RuntimeError(f"Failed to load image {path}") from exc
                images.append(preprocess(image))
                kept_rows.append(row)
            x = torch.stack(images).to(device)
            z = model.encode_image(x)
            if normalize:
                z = F.normalize(z, dim=-1)
            vectors.append(z.detach().cpu().numpy().astype("float32"))
            ids.extend(kept_rows)

    if not vectors:
        raise RuntimeError("No image vectors were produced.")
    matrix = np.concatenate(vectors, axis=0).astype("float32")
    out_vec = resolve_path(cfg["paths"]["image_vectors"])
    out_vec.parent.mkdir(parents=True, exist_ok=True)
    np.save(out_vec, matrix)
    write_jsonl(cfg["paths"]["image_ids"], ids)
    print(f"Wrote {matrix.shape[0]} image vectors: {out_vec}")


if __name__ == "__main__":
    main()
