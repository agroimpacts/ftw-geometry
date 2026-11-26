"""PowerPoint-ready legend matching descriptor_map's HSL palette exactly."""

import argparse
import colorsys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


def run(out):
    out = Path(out).expanduser().resolve()
    if out.exists():
        raise ValueError("Use a fresh output directory")
    out.mkdir(parents=True)
    width, height = 1800, 260
    left, top, bar_width, bar_height = 80, 32, 1640, 100
    image = Image.new("RGBA", (width, height), (255, 255, 255, 0))
    draw = ImageDraw.Draw(image)
    for index in range(bar_width):
        t = index / (bar_width - 1)
        rgb = tuple(round(255 * c) for c in colorsys.hls_to_rgb((240 * (1 - t)) / 360, .55, .85))
        draw.line([(left + index, top), (left + index, top + bar_height - 1)], fill=(*rgb, 255))
    draw.rectangle((left, top, left + bar_width - 1, top + bar_height - 1), outline="#333333", width=2)
    font = ImageFont.truetype("/Applications/Microsoft PowerPoint.app/Contents/Resources/DFonts/Aptos.ttf", 56)
    draw.text((left, 158), "Low", font=font, fill="#222222")
    draw.text((left + bar_width, 158), "High", font=font, fill="#222222", anchor="ra")
    image.save(out / "descriptor-color-legend.png", dpi=(300, 300))
    stops = "\n".join(f'<stop offset="{i / 240:.8f}" stop-color="hsl({240-i},85%,55%)"/>' for i in range(241))
    (out / "descriptor-color-legend.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="1800" height="260" viewBox="0 0 1800 260">'
        '<title>Polygon descriptor value: low blue to high red</title>'
        f'<defs><linearGradient id="scale">{stops}</linearGradient></defs>'
        '<rect x="80" y="32" width="1640" height="100" fill="url(#scale)" stroke="#333" stroke-width="2"/>'
        '<g font-family="Aptos, sans-serif" font-size="56" fill="#222">'
        '<text x="80" y="210">Low</text><text x="1720" y="210" text-anchor="end">High</text></g></svg>'
    )
    (out / "README.md").write_text(
        "# Polygon descriptor legend\n\nTransparent PNG (1800 × 260, 300 dpi) and SVG with Aptos labels. "
        "Exact map hue rule: hsl(240*(1-t),85%,55%). Low/high refer to the selected "
        "descriptor's displayed scale, not good/bad quality. No numeric limits are implied. "
        "Area/length common scales may be logarithmic; local scales may clip tails. "
        "Narrow-neck flags are categorical and should use separate false/true swatches. "
        "The legend uses opaque colors; map fills use 70% opacity over imagery, so apparent colors vary.\n"
    )
    print(out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out_dir", required=True)
    run(parser.parse_args().out_dir)
