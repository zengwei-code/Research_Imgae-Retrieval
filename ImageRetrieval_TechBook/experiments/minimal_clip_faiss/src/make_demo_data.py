from __future__ import annotations

import argparse
from datetime import date

from PIL import Image, ImageDraw, ImageFont

from ir_common import ensure_dir, load_config, resolve_path, write_csv


def draw_card(path: str, bg: tuple[int, int, int], label: str) -> None:
    image = Image.new("RGB", (512, 512), bg)
    draw = ImageDraw.Draw(image)
    font = ImageFont.load_default()
    draw.rectangle((64, 176, 448, 336), outline=(255, 255, 255), width=8)
    draw.text((96, 232), label, fill=(255, 255, 255), font=font)
    image.save(resolve_path(path), quality=95)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/baseline.yaml")
    args = parser.parse_args()

    cfg = load_config(args.config)
    ensure_dir("data/images")
    ensure_dir("data/query_images")

    today = date.today().isoformat()
    images = [
        ("img_red_shoe", "data/images/red_shoe.jpg", "red running shoe", "shoe", (190, 30, 40)),
        ("img_blue_shoe", "data/images/blue_shoe.jpg", "blue running shoe", "shoe", (40, 80, 190)),
        ("img_white_sofa", "data/images/white_sofa.jpg", "white sofa in living room", "furniture", (220, 220, 210)),
        ("img_gray_sofa", "data/images/gray_sofa.jpg", "light gray sofa", "furniture", (150, 150, 150)),
        ("img_black_logo", "data/images/black_logo.jpg", "black logo on white card", "logo", (25, 25, 25)),
        ("img_green_bag", "data/images/green_bag.jpg", "green shopping bag", "bag", (40, 150, 80)),
    ]

    for image_id, path, caption, category, color in images:
        draw_card(path, color, caption)

    draw_card("data/query_images/query_sofa.jpg", (210, 210, 200), "query sofa")

    manifest = [
        {
            "image_id": image_id,
            "path": path,
            "caption": caption,
            "category": category,
            "source": "demo",
            "updated_at": today,
        }
        for image_id, path, caption, category, _ in images
    ]
    write_csv(cfg["paths"]["manifest"], manifest, ["image_id", "path", "caption", "category", "source", "updated_at"])

    queries = [
        {"query_id": "q_red_shoe", "query_type": "text", "text": "red running shoe", "image_path": ""},
        {"query_id": "q_white_sofa", "query_type": "text", "text": "white sofa in living room", "image_path": ""},
        {"query_id": "q_sofa_image", "query_type": "image", "text": "", "image_path": "data/query_images/query_sofa.jpg"},
        {"query_id": "q_sofa_composed", "query_type": "composed", "text": "make it light gray", "image_path": "data/query_images/query_sofa.jpg"},
    ]
    write_csv(cfg["paths"]["queries"], queries, ["query_id", "query_type", "text", "image_path"])

    relevance = [
        {"query_id": "q_red_shoe", "image_id": "img_red_shoe", "grade": 2},
        {"query_id": "q_white_sofa", "image_id": "img_white_sofa", "grade": 2},
        {"query_id": "q_sofa_image", "image_id": "img_white_sofa", "grade": 2},
        {"query_id": "q_sofa_image", "image_id": "img_gray_sofa", "grade": 1},
        {"query_id": "q_sofa_composed", "image_id": "img_gray_sofa", "grade": 2},
        {"query_id": "q_sofa_composed", "image_id": "img_white_sofa", "grade": 1},
    ]
    write_csv(cfg["paths"]["relevance"], relevance, ["query_id", "image_id", "grade"])
    print("Demo data written under data/.")


if __name__ == "__main__":
    main()
