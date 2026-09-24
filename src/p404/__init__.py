import argparse
import glob
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps


def main() -> None:
    ap = argparse.ArgumentParser(
        description="Overlay random nearby coordinates and a city name on every image in input/."
    )
    ap.add_argument("--lat", type=float, default=0, help="base latitude")
    ap.add_argument("--lon", type=float, default=0, help="base longitude")
    ap.add_argument("--city", default="Ceará", help="city label for the second line")
    ap.add_argument("--radius", type=float, default=10, help="scatter radius in meters")
    ap.add_argument("--seed", type=int, default=123, help="random seed")
    ap.add_argument("--input", default="input", help="directory with source images")
    ap.add_argument("--output", default="output", help="directory for processed images")
    args = ap.parse_args()

    lat0, lon0 = args.lat, args.lon
    m_per_deg_lat = 111000.0
    m_per_deg_lon = 111000.0 * np.cos(np.radians(lat0))
    src = os.path.abspath(args.input)
    out = os.path.abspath(args.output)
    os.makedirs(out, exist_ok=True)
    files = sorted(glob.glob(os.path.join(src, "*.jpeg")) + glob.glob(os.path.join(src, "*.jpg")))

    np.random.seed(args.seed)
    coords = []
    for _ in range(len(files)):
        r = np.sqrt(np.random.uniform(0, 1)) * args.radius
        theta = np.random.uniform(0, 2 * np.pi)
        dx, dy = r * np.cos(theta), r * np.sin(theta)
        coords.append(f"{lat0 + dy / m_per_deg_lat:.6f}, {lon0 + dx / m_per_deg_lon:.6f}")

    font_path = os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts", "Roboto-Regular.ttf")

    for f, c in zip(files, coords):
        im = ImageOps.exif_transpose(Image.open(f)).convert("RGB")
        w, h = im.size
        size = max(22, int(min(w, h) * 0.06))
        font = ImageFont.truetype(font_path, size)
        d = ImageDraw.Draw(im)
        margin = int(w * 0.03)
        y = int(h * 0.03)
        for line in [c, args.city]:
            tw = d.textlength(line, font=font)
            d.text((w - margin - tw, y), line, font=font, fill="white")
            y += int(size * 1.3)
        im.save(os.path.join(out, os.path.basename(f)), quality=95)
        print(os.path.basename(f), "->", c)


if __name__ == "__main__":
    main()
