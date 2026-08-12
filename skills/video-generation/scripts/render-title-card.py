import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps


def fit_font(draw, text, font_path, max_width, start_size):
    size = start_size
    while size >= 18:
        font = ImageFont.truetype(str(font_path), size)
        if draw.textbbox((0, 0), text, font=font, stroke_width=1)[2] <= max_width:
            return font
        size -= 2
    return ImageFont.truetype(str(font_path), 18)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("background", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--title", required=True)
    parser.add_argument("--subtitle", required=True)
    parser.add_argument("--size", default="480x864")
    parser.add_argument(
        "--font", type=Path, default=Path(r"C:\Windows\Fonts\msjhbd.ttc")
    )
    args = parser.parse_args()

    width, height = (int(value) for value in args.size.lower().split("x", 1))
    scale_x = width / 480.0
    scale_y = height / 864.0
    scale = min(scale_x, scale_y)
    image = ImageOps.fit(
        Image.open(args.background).convert("RGB"),
        (width, height),
        Image.Resampling.LANCZOS,
    )
    glow = Image.new("RGBA", image.size, (0, 0, 0, 0))
    glow_draw = ImageDraw.Draw(glow)
    glow_draw.rounded_rectangle(
        (
            round(42 * scale_x),
            round(314 * scale_y),
            width - round(42 * scale_x),
            round(552 * scale_y),
        ),
        radius=round(28 * scale),
        fill=(0, 8, 35, 146),
        outline=(75, 193, 255, 150),
        width=max(2, round(2 * scale)),
    )
    image = Image.alpha_composite(
        image.convert("RGBA"), glow.filter(ImageFilter.GaussianBlur(4 * scale))
    )
    draw = ImageDraw.Draw(image)
    title_stroke = max(2, round(2 * scale))
    subtitle_stroke = max(1, round(scale))
    title_font = fit_font(draw, args.title, args.font, width - round(100 * scale_x), round(72 * scale))
    subtitle_font = fit_font(draw, args.subtitle, args.font, width - round(110 * scale_x), round(30 * scale))
    title_box = draw.textbbox((0, 0), args.title, font=title_font, stroke_width=title_stroke)
    subtitle_box = draw.textbbox((0, 0), args.subtitle, font=subtitle_font, stroke_width=subtitle_stroke)
    draw.text(
        ((width - (title_box[2] - title_box[0])) / 2, round(365 * scale_y)),
        args.title,
        font=title_font,
        fill=(255, 255, 255, 255),
        stroke_width=title_stroke,
        stroke_fill=(20, 35, 90, 255),
    )
    draw.text(
        ((width - (subtitle_box[2] - subtitle_box[0])) / 2, round(464 * scale_y)),
        args.subtitle,
        font=subtitle_font,
        fill=(214, 231, 255, 255),
        stroke_width=subtitle_stroke,
        stroke_fill=(30, 10, 70, 255),
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    image.convert("RGB").save(args.output, quality=95)


if __name__ == "__main__":
    main()
