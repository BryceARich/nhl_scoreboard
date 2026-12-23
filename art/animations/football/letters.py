"""Football's lettering: tall narrow letters that fit six to a panel, and small ones for a line below."""

from PIL import Image

from kit import H, W

# 4x7 bitmaps (M, N and W are 5 wide), doubled to give 2 px strokes.
_TALL = {
    "A": "0110 1001 1001 1111 1001 1001 1001",
    "B": "1110 1001 1001 1110 1001 1001 1110",
    "C": "0111 1000 1000 1000 1000 1000 0111",
    "D": "1110 1001 1001 1001 1001 1001 1110",
    "E": "1111 1000 1000 1110 1000 1000 1111",
    "F": "1111 1000 1000 1110 1000 1000 1000",
    "G": "0111 1000 1000 1011 1001 1001 0111",
    "H": "1001 1001 1001 1111 1001 1001 1001",
    "I": "111 010 010 010 010 010 111",
    "K": "1001 1010 1100 1100 1010 1010 1001",
    "L": "1000 1000 1000 1000 1000 1000 1111",
    "M": "10001 11011 10101 10101 10001 10001 10001",
    "N": "10001 11001 11001 10101 10011 10011 10001",
    "O": "0110 1001 1001 1001 1001 1001 0110",
    "P": "1110 1001 1001 1110 1000 1000 1000",
    "S": "0111 1000 1000 0110 0001 0001 1110",
    "T": "11111 00100 00100 00100 00100 00100 00100",
    "U": "1001 1001 1001 1001 1001 1001 0110",
    "W": "10001 10001 10001 10101 10101 11011 10001",
    "Y": "10001 10001 01010 00100 00100 00100 00100",
    "!": "1 1 1 1 1 0 1",
}

_SMALL = {
    "A": "010 101 101 111 101 101 101",
    "B": "110 101 101 110 101 101 110",
    "I": "111 010 010 010 010 010 111",
    "L": "100 100 100 100 100 100 111",
    "N": "1001 1101 1101 1011 1011 1001 1001",
    "O": "010 101 101 101 101 101 010",
    "P": "110 101 101 110 100 100 100",
    "R": "110 101 101 110 101 101 101",
    "S": "011 100 100 010 001 001 110",
    "T": "111 010 010 010 010 010 010",
    "U": "101 101 101 101 101 101 111",
    "2": "110 001 001 010 100 100 111",
    "3": "110 001 001 110 001 001 110",
    "+": "000 000 010 111 010 000 000",
    "-": "000 000 000 111 000 000 000",
    " ": "00 00 00 00 00 00 00",
}


def _mask(text, font, scale, gap):
    glyphs = []
    for ch in text:
        if ch not in font:
            raise ValueError(f"no letter for {ch!r}; add it to football/letters.py")
        rows = font[ch].split()
        glyph = Image.new("1", (len(rows[0]), len(rows)), 0)
        for y, row in enumerate(rows):
            for x, bit in enumerate(row):
                glyph.putpixel((x, y), int(bit))
        glyphs.append(glyph.resize((glyph.width * scale, glyph.height * scale), Image.NEAREST))
    out = Image.new("1", (sum(g.width for g in glyphs) + gap * (len(glyphs) - 1), 7 * scale), 0)
    x = 0
    for glyph in glyphs:
        out.paste(glyph, (x, 0))
        x += glyph.width + gap
    if out.width > W - 2:
        raise ValueError(f"{text!r} is wider than the panel")
    return out


def _place(mask, y):
    full = Image.new("1", (W, H), 0)
    full.paste(mask, ((W - mask.width + 1) // 2, y))
    return full


def tall(text, y):
    """A full-panel mask of 14 px high letters, centred, with its top at `y`."""
    return _place(_mask(text, _TALL, 2, 2), y)


def small(text, y):
    """A full-panel mask of 7 px high letters, centred, with its top at `y`."""
    return _place(_mask(text, _SMALL, 1, 1), y)
