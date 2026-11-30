"""Post-sharpen the baked bench renders (source DOF leaves them soft at display size).

Applies a conservative unsharp mask and re-encodes the WebP/JPG/AVIF derivatives.
Run from web/:  python sharpen_renders.py
"""
import glob
import pathlib

from PIL import Image, ImageFilter

WEBP_Q = 82
JPG_Q = 84
AVIF_Q = 55

def sharpen(img: Image.Image) -> Image.Image:
    return img.convert("RGB").filter(
        ImageFilter.UnsharpMask(radius=1.4, percent=55, threshold=3)
    )

def save_set(img: Image.Image, stem: pathlib.Path, formats=("webp",)) -> None:
    if "webp" in formats:
        img.save(stem.with_suffix(".webp"), "WEBP", quality=WEBP_Q, method=6)
    if "jpg" in formats:
        img.save(stem.with_suffix(".jpg"), "JPEG", quality=JPG_Q, optimize=True, progressive=True)
    if "avif" in formats:
        img.save(stem.with_suffix(".avif"), "AVIF", quality=AVIF_Q, speed=4)

def main() -> None:
    bench = pathlib.Path("assets/3d/bench")
    frames = sorted(bench.glob("frame-*.webp"))
    for f in frames:
        save_set(sharpen(Image.open(f)), f.with_suffix(""), ("webp",))
    # posters + section stills: regenerate all derivatives from the sharpened image
    for stem in [bench / "poster", pathlib.Path("assets/3d/architecture"), pathlib.Path("assets/3d/security")]:
        src = stem.with_suffix(".webp")
        if not src.exists():
            continue
        save_set(sharpen(Image.open(src)), stem, ("webp", "jpg", "avif"))
    total = sum(p.stat().st_size for p in frames)
    print(f"sharpened {len(frames)} frames ({total/1024:.0f} KB total)")

if __name__ == "__main__":
    main()
