from __future__ import annotations

import argparse

import numpy as np
from PIL import Image
from tqdm import tqdm

from ir_common import choose_device, load_config, load_csv, require_columns, resolve_path, write_jsonl


def encode_text(model, tokenizer, text: str, device: str, normalize: bool):
    import torch
    import torch.nn.functional as F

    tokens = tokenizer([text]).to(device)
    with torch.no_grad():
        z = model.encode_text(tokens)
        if normalize:
            z = F.normalize(z, dim=-1)
    return z


def encode_image(model, preprocess, path: str, device: str, normalize: bool):
    import torch
    import torch.nn.functional as F

    image = Image.open(resolve_path(path)).convert("RGB")
    x = preprocess(image).unsqueeze(0).to(device)
    with torch.no_grad():
        z = model.encode_image(x)
        if normalize:
            z = F.normalize(z, dim=-1)
    return z


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/baseline.yaml")
    args = parser.parse_args()

    try:
        import open_clip
        import torch.nn.functional as F
    except ImportError as exc:
        raise SystemExit("Please install dependencies first: pip install -r requirements.txt") from exc

    cfg = load_config(args.config)
    rows = load_csv(cfg["paths"]["queries"])
    require_columns(rows, ["query_id", "query_type", "text", "image_path"], cfg["paths"]["queries"])

    device = choose_device(cfg)
    model_name = cfg["model"]["name"]
    pretrained = cfg["model"]["pretrained"]
    normalize = bool(cfg["model"].get("normalize", True))

    model, _, preprocess = open_clip.create_model_and_transforms(model_name, pretrained=pretrained, device=device)
    tokenizer = open_clip.get_tokenizer(model_name)
    model.eval()

    ids: list[dict[str, str]] = []
    vectors: list[np.ndarray] = []
    for row in tqdm(rows, desc="encode queries"):
        qtype = row["query_type"].strip().lower()
        text = row.get("text", "").strip()
        image_path = row.get("image_path", "").strip()
        if qtype == "text":
            if not text:
                raise ValueError(f"Text query {row['query_id']} has empty text.")
            z = encode_text(model, tokenizer, text, device, normalize)
        elif qtype == "image":
            if not image_path:
                raise ValueError(f"Image query {row['query_id']} has empty image_path.")
            z = encode_image(model, preprocess, image_path, device, normalize)
        elif qtype == "composed":
            if not text or not image_path:
                raise ValueError(f"Composed query {row['query_id']} needs both text and image_path.")
            z_text = encode_text(model, tokenizer, text, device, normalize)
            z_image = encode_image(model, preprocess, image_path, device, normalize)
            z = z_text + z_image
            if normalize:
                z = F.normalize(z, dim=-1)
        else:
            raise ValueError(f"Unsupported query_type: {qtype}")
        vectors.append(z.detach().cpu().numpy().astype("float32"))
        ids.append(row)

    if not vectors:
        raise RuntimeError("No query vectors were produced.")
    matrix = np.concatenate(vectors, axis=0).astype("float32")
    out_vec = resolve_path(cfg["paths"]["query_vectors"])
    out_vec.parent.mkdir(parents=True, exist_ok=True)
    np.save(out_vec, matrix)
    write_jsonl(cfg["paths"]["query_ids"], ids)
    print(f"Wrote {matrix.shape[0]} query vectors: {out_vec}")


if __name__ == "__main__":
    main()
