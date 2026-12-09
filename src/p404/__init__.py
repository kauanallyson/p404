import argparse
import glob
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

M_PER_DEG_LAT = 111000.0
RANDOM_SEED = 123123
IMAGE_EXTENSIONS = ("*.jpeg", "*.jpg")


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(
        description="Overlay random nearby coordinates and a city name on every image in input/."
    )
    ap.add_argument("--lat", type=float, default=0, help="base latitude")
    ap.add_argument("--lon", type=float, default=0, help="base longitude")
    ap.add_argument("--city", default="Sobral-CE", help="city label for the second line")
    ap.add_argument("--radius", type=float, default=10, help="scatter radius in meters")
    ap.add_argument("--input", default="input", help="directory with source images")
    ap.add_argument("--output", default="output", help="directory for processed images")
    return ap.parse_args()


def list_images(src: str) -> list[str]:
    files: list[str] = []
    for pattern in IMAGE_EXTENSIONS:
        files.extend(glob.glob(os.path.join(src, pattern)))
    return sorted(files)


def random_offset_meters(radius: float) -> tuple[float, float]:
    """Return a (dx, dy) offset uniformly distributed inside a circle of `radius` meters."""
    r = np.sqrt(np.random.uniform(0, 1)) * radius
    theta = np.random.uniform(0, 2 * np.pi)
    return r * np.cos(theta), r * np.sin(theta)


def random_coordinate(lat0: float, lon0: float, radius: float) -> str:
    m_per_deg_lon = M_PER_DEG_LAT * np.cos(np.radians(lat0))
    dx, dy = random_offset_meters(radius)
    return f"{lat0 + dy / M_PER_DEG_LAT:.6f}, {lon0 + dx / m_per_deg_lon:.6f}"


def generate_coordinates(count: int, lat0: float, lon0: float, radius: float) -> list[str]:
    np.random.seed(RANDOM_SEED)
    return [random_coordinate(lat0, lon0, radius) for _ in range(count)]


def default_font_path() -> str:
    """Return the path to the installed Roboto font; raise if it is not installed."""
    home = os.path.expanduser("~")
    font_dirs = [
        os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts"),
        os.path.join(home, "Library", "Fonts"),
        "/Library/Fonts",
        os.path.join(home, ".local", "share", "fonts"),
        "/usr/share/fonts/truetype/roboto",
    ]
    # The variable font's default instance is Regular.
    roboto_names = ["Roboto-Regular.ttf", "Roboto-VariableFont_wdth,wght.ttf"]
    for name in roboto_names:
        for font_dir in font_dirs:
            path = os.path.join(font_dir, name)
            if os.path.isfile(path):
                return path
    raise FileNotFoundError("Roboto font not found; install Roboto-Regular.ttf")


def load_image(path: str) -> Image.Image:
    return ImageOps.exif_transpose(Image.open(path)).convert("RGB")


def draw_overlay(im: Image.Image, lines: list[str], font_path: str) -> None:
    """Draw `lines` right-aligned in the top-right corner of `im`, in place."""
    w, h = im.size
    size = max(22, int(min(w, h) * 0.06))
    font = ImageFont.truetype(font_path, size)
    d = ImageDraw.Draw(im)
    margin = int(w * 0.03)
    y = int(h * 0.03)
    for line in lines:
        tw = d.textlength(line, font=font)
        d.text((w - margin - tw, y), line, font=font, fill="white")
        y += int(size * 1.3)


def process_image(src_path: str, out_dir: str, coord: str, city: str, font_path: str) -> None:
    im = load_image(src_path)
    draw_overlay(im, [coord, city], font_path)
    name = os.path.basename(src_path)
    im.save(os.path.join(out_dir, name), quality=95)
    print(name, "->", coord)


def main() -> None:
    args = parse_args()
    src = os.path.abspath(args.input)
    out = os.path.abspath(args.output)
    os.makedirs(out, exist_ok=True)

    files = list_images(src)
    coords = generate_coordinates(len(files), args.lat, args.lon, args.radius)
    font_path = default_font_path()

    for f, c in zip(files, coords):
        process_image(f, out, c, args.city, font_path)


if __name__ == "__main__":
    main()
