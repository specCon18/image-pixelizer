#!/usr/bin/env python3
# avg_blocks_to_other.py
# Requires: Pillow (pip install pillow)

from PIL import Image, ImageStat
import argparse
from pathlib import Path

def average_rgb(img: Image.Image, box):
    """Return (R,G,B) average for the given crop box."""
    # Work in RGB to ignore alpha for the average color
    crop = img.crop(box).convert("RGB")
    r, g, b = ImageStat.Stat(crop).mean
    return (int(round(r)), int(round(g)), int(round(b)))

def apply_block_averages(src_path, dst_path, out_path, block=20):
    src = Image.open(src_path).convert("RGBA")  # keep alpha just in case
    dst = Image.open(dst_path).convert("RGBA")

    sw, sh = src.size
    dw, dh = dst.size

    # Number of whole 20px steps we can paint in the overlapping region
    cols = min(sw, dw) // block
    rows = min(sh, dh) // block

    # Work on a copy of the destination
    out = dst.copy()

    for row in range(rows):
        y0s = row * block
        y1s = min(y0s + block, sh)
        y0d = row * block
        y1d = min(y0d + block, dh)

        for col in range(cols):
            x0s = col * block
            x1s = min(x0s + block, sw)
            x0d = col * block
            x1d = min(x0d + block, dw)

            src_box = (x0s, y0s, x1s, y1s)
            dst_box = (x0d, y0d, x1d, y1d)

            color = average_rgb(src, src_box)
            tile_w = x1d - x0d
            tile_h = y1d - y0d
            if tile_w <= 0 or tile_h <= 0:
                continue

            tile = Image.new("RGBA", (tile_w, tile_h), color + (255,))
            out.paste(tile, dst_box)

    # Save with a sensible format based on output suffix
    out = out.convert("RGB") if Path(out_path).suffix.lower() in {".jpg", ".jpeg"} else out
    out.save(out_path)
    print(f"Saved: {out_path}")

def main():
    ap = argparse.ArgumentParser(
        description="Paint each 20px block of TARGET with the average color of the corresponding block in SOURCE."
    )
    ap.add_argument("source", help="Path to source image (where averages come from)")
    ap.add_argument("target", help="Path to target image (to be painted)")
    ap.add_argument("-o", "--out", default="out.png", help="Output image path (default: out.png)")
    ap.add_argument("-b", "--block", type=int, default=20, help="Block size in pixels (default: 20)")
    args = ap.parse_args()

    apply_block_averages(args.source, args.target, args.out, block=args.block)

if __name__ == "__main__":
    main()

