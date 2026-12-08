"""Draw the Coverfold pixel-art logo on a 16x16 grid, then scale it with nearest-neighbour.
Outputs: assets/coverfold.ico (16-256 px), ui/logo.png (256 px), assets/logo_preview.png
Run: python -P assets/make_logo.py
"""
import os
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

C = {
    ".": (0, 0, 0, 0),
    "K": (18, 15, 13, 255),     # outline, warm black
    "B": (237, 233, 226, 255),  # bone
    "b": (201, 193, 181, 255),  # bone shade
    "d": (160, 151, 139, 255),  # bone deep shade
    "R": (224, 53, 43, 255),    # vermilion poster
    "r": (166, 34, 25, 255),    # poster shade
    "W": (255, 255, 255, 255),  # highlight / play mark
}

# 16 x 16. A folder with a vermilion poster (white play mark) sliding out of it.
GRID = [
    ".......KKKKKKK..",
    ".......KRRRRrK..",
    ".KKKKK.KRWRRrK..",
    "KdddddKKRWWRrKK.",
    "KbbbbbbKRWWWrKbK",
    "KbbbbbbKRWWRrKbK",
    "KbbbbbbKRWRRrKbK",
    "KbbbbbbKRRRRrKbK",
    "KKKKKKKKKKKKKKKK",
    "KBWWWWWWWWWWWWBK",
    "KBBBBBBBBBBBBBBK",
    "KBBBBBBBBBBBBBBK",
    "KBBBBBBBBBBBBBBK",
    "KBBBBBBBBBBBBBbK",
    "KbbbbbbbbbbbbbbK",
    ".KKKKKKKKKKKKKK.",
]


def base():
    im = Image.new("RGBA", (16, 16))
    for y, row in enumerate(GRID):
        assert len(row) == 16, (y, row)
        for x, ch in enumerate(row):
            im.putpixel((x, y), C[ch])
    return im


def main():
    im = base()
    sizes = [256, 128, 64, 48, 32, 16]
    frames = [im.resize((s, s), Image.NEAREST) for s in sizes]
    frames[0].save(os.path.join(HERE, "coverfold.ico"), format="ICO", sizes=[(s, s) for s in sizes], append_images=frames[1:])
    frames[0].save(os.path.join(ROOT, "ui", "logo.png"))
    # preview: the icon on dark and light at a few sizes
    prev = Image.new("RGBA", (720, 300), (18, 15, 13, 255))
    light = Image.new("RGBA", (360, 300), (237, 233, 226, 255))
    prev.paste(light, (360, 0))
    for ox in (0, 360):
        prev.alpha_composite(frames[0], (ox + 20, 22))
        prev.alpha_composite(frames[2], (ox + 290, 30))
        prev.alpha_composite(frames[4], (ox + 306, 110))
        prev.alpha_composite(frames[5], (ox + 314, 160))
    prev.save(os.path.join(HERE, "logo_preview.png"))
    print("ok")


if __name__ == "__main__":
    main()
