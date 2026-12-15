"""Drawing shared by every team: canvas, lettering, the event card and file writing.

Nothing here knows about a particular team or event. See teams/base.py for what a team supplies.
"""

from PIL import Image, ImageDraw

W, H = 64, 32
FRAME_MS = 80
BLACK = (0, 0, 0)
# Highest average channel level a frame may have, so full-panel colour doesn't spike power draw.
POWER_LIMIT = 110


def canvas(colour=BLACK):
    return Image.new("RGB", (W, H), colour)


# --- Lettering -----------------------------------------------------------------------------------

LH, S = 20, 4


def _block(ch):
    """A 20 px high block letter with 4 px strokes, as a 1-bit mask."""
    width = {"-": 8, "I": 8, "1": 8, "W": 18, "N": 13}.get(ch, 12)
    mask = Image.new("1", (width, LH), 0)
    d = ImageDraw.Draw(mask)
    box = lambda x0, y0, x1, y1: d.rectangle([x0, y0, x1, y1], fill=1)
    right, bottom, mid = width - 1, LH - 1, LH // 2
    if ch in "GO":
        box(0, 0, right, S - 1)
        box(0, LH - S, right, bottom)
        box(0, 0, S - 1, bottom)
        if ch == "O":
            box(width - S, 0, right, bottom)
        else:
            box(width - S, mid - 1, right, bottom)
            box(width // 2, mid - 1, right, mid + 2)
    elif ch in "AP":
        box(0, 0, right, S - 1)
        box(0, 0, S - 1, bottom)
        box(width - S, 0, right, bottom if ch == "A" else mid + 2)
        box(0, mid - 1, right, mid + 2)
    elif ch == "L":
        box(0, 0, S - 1, bottom)
        box(0, LH - S, right, bottom)
    elif ch == "U":
        box(0, 0, S - 1, bottom)
        box(width - S, 0, right, bottom)
        box(0, LH - S, right, bottom)
    elif ch == "-":
        box(0, mid - 2, right, mid + 1)
    elif ch == "I":
        box(0, 0, right, S - 1)
        box(0, LH - S, right, bottom)
        box(2, 0, 5, bottom)
    elif ch == "1":
        box(2, 0, 5, bottom)
        box(0, 3, 2, 6)
        box(0, LH - S, right, bottom)
    elif ch == "W":
        box(0, 0, S - 1, bottom)
        box(width - S, 0, right, bottom)
        box(7, 6, 10, bottom)
        box(0, LH - S, right, bottom)
        d.polygon([(6, bottom), (8, bottom - 4), (9, bottom - 4), (11, bottom)], fill=0)
    elif ch == "N":
        box(0, 0, S - 1, bottom)
        box(width - S, 0, right, bottom)
        d.polygon([(0, 0), (4, 0), (right, bottom - 3), (right, bottom), (width - 5, bottom), (0, 3)], fill=1)
    else:
        raise ValueError(f"no block letter for {ch!r}; add it to kit._block")
    # Round the outside corners. L and 1 have no stroke in some of them.
    for corner in [(0, 0), (right, 0), (0, bottom), (right, bottom)]:
        if mask.getpixel(corner):
            mask.putpixel(corner, 0)
    return mask


# 5x7 letters, drawn at double size for two-line cards.
_SMALL = {
    "A": "01110 10001 10001 11111 10001 10001 10001",
    "E": "11111 10000 10000 11110 10000 10000 11111",
    "L": "10000 10000 10000 10000 10000 10000 11111",
    "O": "01110 10001 10001 10001 10001 10001 01110",
    "P": "11110 10001 10001 11110 10000 10000 10000",
    "R": "11110 10001 10001 11110 10100 10010 10001",
    "W": "10001 10001 10001 10101 10101 11011 10001",
    "Y": "10001 10001 01010 00100 00100 00100 00100",
}


def _small(ch):
    if ch not in _SMALL:
        raise ValueError(f"no small letter for {ch!r}; add it to kit._SMALL")
    mask = Image.new("1", (5, 7), 0)
    for y, row in enumerate(_SMALL[ch].split()):
        for x, bit in enumerate(row):
            mask.putpixel((x, y), int(bit))
    return mask.resize((10, 14), Image.NEAREST)


def word_mask(lines, dy=0):
    """A full-panel mask of the words, centred. One line uses block letters, two use small ones."""
    glyph, gap, spacing = (_block, 3, 0) if len(lines) == 1 else (_small, 2, 2)
    rows = [[glyph(ch) for ch in line] for line in lines]
    height = sum(r[0].height for r in rows) + spacing * (len(rows) - 1)
    mask = Image.new("1", (W, H), 0)
    y = (H - height) // 2 + dy
    for row in rows:
        width = sum(g.width for g in row) + gap * (len(row) - 1)
        if width > W - 2:
            raise ValueError(f"{lines} is wider than the panel")
        x = (W - width + 1) // 2
        for g in row:
            mask.paste(g, (x, y))
            x += g.width + gap
        y += row[0].height + spacing
    return mask


def draw_word(img, mask, fill, outline, glint=None, tick=0):
    """Paint the masked letters with a one-pixel outline and, optionally, a sweeping glint."""
    on = mask.load()
    for y in range(H):
        for x in range(W):
            if on[x, y]:
                lit = glint and 0 <= (x + y // 2) - (tick * 6 % 110) < 3
                img.putpixel((x, y), glint if lit else fill)
            elif any(0 <= x + i < W and 0 <= y + j < H and on[x + i, y + j] for i in (-1, 0, 1) for j in (-1, 0, 1)):
                img.putpixel((x, y), outline)


def draw_small_word(img, mask, fill, shadow):
    """Paint two-line text with a drop shadow; an outline would close the gaps between letters."""
    on = mask.load()
    for y in range(H):
        for x in range(W):
            if on[x, y]:
                img.putpixel((x, y), fill)
            elif x and y and on[x - 1, y - 1]:
                img.putpixel((x, y), shadow)


# --- Effects -------------------------------------------------------------------------------------


def fireworks(img, tick, bursts, colours):
    """Rings of sparks. `bursts` is a list of (x, y, start tick)."""
    d = ImageDraw.Draw(img)
    for n, (cx, cy, start) in enumerate(bursts):
        age = (tick - start) % 16
        if tick < start or age > 8:
            continue
        colour = colours[n % len(colours)]
        for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1), (0.7, 0.7), (-0.7, 0.7), (0.7, -0.7), (-0.7, -0.7)]:
            for trail in (0, 1) if age < 6 else (0,):
                r = 1 + age - trail * 1.5
                x, y = round(cx + dx * r), round(cy + dy * r + age * age * 0.04)
                if 0 <= x < W and 0 <= y < H:
                    d.point((x, y), fill=colour)


# --- Output --------------------------------------------------------------------------------------


def cap(frame, limit=POWER_LIMIT):
    """Scale down any frame whose average channel level is over the limit."""
    data = frame.tobytes()
    mean = sum(data) / len(data)
    return frame if mean <= limit else frame.point(lambda v: int(v * limit / mean))


def led(frame, scale=10):
    """An enlarged frame drawn as round LEDs, for previews."""
    big = Image.new("RGB", (W * scale, H * scale), (8, 8, 8))
    d = ImageDraw.Draw(big)
    px = frame.load()
    for y in range(H):
        for x in range(W):
            colour = px[x, y] if px[x, y] != BLACK else (22, 22, 22)
            d.ellipse([x * scale + 1, y * scale + 1, x * scale + scale - 2, y * scale + scale - 2], fill=colour)
    return big


def indexed(frames):
    """The frames on one palette of exactly their own colours.

    Left to itself, Pillow rounds every colour to a generic 216 and speckles the ones in between.
    """
    index = {}
    pixels = []
    for frame in frames:
        data = frame.tobytes()
        pixels.append([index.setdefault(data[i : i + 3], len(index)) for i in range(0, len(data), 3)])
    if len(index) > 256:
        raise ValueError(f"{len(index)} colours; a GIF palette holds 256")
    palette = b"".join(index).ljust(768, b"\0")
    images = []
    for values in pixels:
        img = Image.new("P", (W, H))
        img.putpalette(palette)
        img.putdata(values)
        images.append(img)
    return images


def save(frames, path, exact=False):
    """Write the frames as a looping GIF. `exact` keeps every colour as drawn."""
    if exact:
        frames = indexed(frames)
    frames[0].save(path, save_all=True, append_images=frames[1:], duration=FRAME_MS, loop=0, optimize=False)
