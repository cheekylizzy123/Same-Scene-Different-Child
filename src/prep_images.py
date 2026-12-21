"""Prepare your phone photos: fix rotation, shrink to 1024 px on the long side, strip all
metadata (phone photos carry GPS location), and save as images/S01.jpg ... S24.jpg.

Put the raw photos in images/raw/ named by scene, e.g. S01.jpg, S02.heic->convert first, S03.png.
  python src/prep_images.py
"""
from __future__ import annotations

from PIL import Image, ImageOps

from common import IMAGES

RAW = IMAGES / "raw"
MAX_SIDE = 1024


def main() -> None:
    if not RAW.exists():
        RAW.mkdir(parents=True)
        print(f"Put your photos in {RAW} named S01.jpg ... S24.jpg, then run again.")
        return
    done = 0
    for p in sorted(RAW.iterdir()):
        if p.suffix.lower() not in (".jpg", ".jpeg", ".png", ".webp"):
            continue
        img = ImageOps.exif_transpose(Image.open(p)).convert("RGB")
        img.thumbnail((MAX_SIDE, MAX_SIDE))
        clean = Image.new("RGB", img.size)
        clean.paste(img)                        # copying pixels drops every metadata field
        out = IMAGES / f"{p.stem.upper()}.jpg"
        clean.save(out, "JPEG", quality=88)
        done += 1
        print(f"{p.name} -> {out.name} {clean.size[0]}x{clean.size[1]}")
    print(f"Prepared {done} images. Now run: python src/build_items.py")


if __name__ == "__main__":
    main()
