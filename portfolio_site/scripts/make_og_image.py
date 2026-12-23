import os
import sys
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE_DIR))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

import django

django.setup()

from PIL import Image, ImageDraw, ImageFont, ImageOps

from core.models import SiteProfile


WIDTH, HEIGHT = 1200, 630
OUTPUT = BASE_DIR / "static" / "img" / "og-default.jpg"


def load_font(size, bold=False):
    candidates = (
        (r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\arialbd.ttf")
        if bold
        else (r"C:\Windows\Fonts\segoeui.ttf", r"C:\Windows\Fonts\arial.ttf")
    )
    for candidate in candidates:
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size)
    return ImageFont.load_default()


def main():
    profile = SiteProfile.objects.filter(pk=1).first()
    name = profile.name if profile else "Portfolio"
    role = profile.role_title if profile else ""

    image = Image.new("RGB", (WIDTH, HEIGHT))
    pixels = image.load()
    start = (8, 111, 137)
    end = (64, 189, 224)
    for x in range(WIDTH):
        ratio = x / (WIDTH - 1)
        color = tuple(round(start[channel] + (end[channel] - start[channel]) * ratio) for channel in range(3))
        for y in range(HEIGHT):
            pixels[x, y] = color

    draw = ImageDraw.Draw(image)
    draw.text((82, 210), name, fill="white", font=load_font(62, bold=True))
    draw.rounded_rectangle((84, 307, 330, 314), radius=3, fill=(207, 139, 85))
    draw.text((84, 345), role, fill=(233, 247, 250), font=load_font(30))

    if profile and profile.photo and Path(profile.photo.path).is_file():
        with Image.open(profile.photo.path) as source:
            portrait = ImageOps.fit(source.convert("RGB"), (330, 330), centering=(0.5, 0.28))
        mask = Image.new("L", portrait.size, 0)
        ImageDraw.Draw(mask).ellipse((0, 0, 329, 329), fill=255)
        image.paste(portrait, (790, 150), mask)
        ImageDraw.Draw(image).ellipse((790, 150, 1120, 480), outline=(255, 255, 255), width=8)

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    image.save(OUTPUT, format="JPEG", quality=90, optimize=True)
    print(f"Generated {OUTPUT.relative_to(BASE_DIR)} ({WIDTH}x{HEIGHT}).")


if __name__ == "__main__":
    main()
