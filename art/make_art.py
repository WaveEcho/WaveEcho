#!/usr/bin/env python3
"""Draw the animated ASCII pictures in the profile README.

    python3 art/make_art.py     # rewrites art/*.svg

Standard library only. Every character is placed on a fixed grid, so the
pictures line up whatever monospace font the reader has.
"""
import random
from html import escape
from pathlib import Path

OUT = Path(__file__).parent
BG, INK, DIM, FAINT = "#101113", "#F3F3F4", "#A3A7AE", "#4A4E57"
RED, ORANGE = "#FC0030", "#FC6000"

# 8 x 7 letters with two-character strokes.
FONT = {
    "W": ["##    ##", "##    ##", "##    ##", "## ## ##", "## ## ##", "########", " ##  ## "],
    "A": [" ###### ", "##    ##", "##    ##", "########", "##    ##", "##    ##", "##    ##"],
    "V": ["##    ##", "##    ##", "##    ##", "##    ##", " ##  ## ", " ##  ## ", "   ##   "],
    "E": ["########", "##      ", "##      ", "######  ", "##      ", "##      ", "########"],
    "C": [" #######", "##      ", "##      ", "##      ", "##      ", "##      ", " #######"],
    "H": ["##    ##", "##    ##", "##    ##", "########", "##    ##", "##    ##", "##    ##"],
    "O": [" ###### ", "##    ##", "##    ##", "##    ##", "##    ##", "##    ##", " ###### "],
}


class Grid:
    """Text on a character grid, collected into layers of one style each."""

    def __init__(self, cols, rows, cw, ch, title):
        self.cols, self.rows, self.cw, self.ch = cols, rows, cw, ch
        self.title, self.body, self.css = title, [], []

    def layer(self, cells, fill, cls="", style=""):
        """cells: {(col, row): character}"""
        rows = {}
        for (c, r), char in sorted(cells.items(), key=lambda kv: (kv[0][1], kv[0][0])):
            if char != " ":
                rows.setdefault(r, []).append((c, char))
        attrs = f' class="{cls}"' if cls else ""
        attrs += f' style="{style}"' if style else ""
        self.body.append(f'<g fill="{fill}"{attrs}>')
        for r, run in rows.items():
            xs = " ".join(f"{(c + .5) * self.cw:g}" for c, _ in run)
            text = escape("".join(char for _, char in run))
            self.body.append(f'<text x="{xs}" y="{(r + .74) * self.ch:g}">{text}</text>')
        self.body.append("</g>")

    def save(self, name):
        w, h = self.cols * self.cw, self.rows * self.ch
        css = "\n".join(self.css)
        (OUT / name).write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:g} {h:g}" '
            f'width="{w:g}" height="{h:g}" role="img">\n<title>{escape(self.title)}</title>\n'
            f"<style>\ntext {{ font: 600 {self.ch * .8:g}px ui-monospace, SFMono-Regular, Menlo, "
            f"Consolas, 'Liberation Mono', monospace; text-anchor: middle }}\n{css}\n"
            "@media (prefers-reduced-motion: reduce) { * { animation: none !important } }\n"
            f'</style>\n<rect width="{w:g}" height="{h:g}" rx="10" fill="{BG}"/>\n'
            + "\n".join(self.body) + "\n</svg>\n")


def write(col, row, text):
    return {(col + i, row): char for i, char in enumerate(text)}


def banner(name, words, cols, rows, footer):
    """The name rises out of the noise; one cell of it is not quite right."""
    rng = random.Random(24)
    g = Grid(cols, rows, 10, 18, "WAVEECHO, written in characters, rising out of noise")
    g.css += [
        "@keyframes flick { 0%, 100% { opacity: 1 } 50% { opacity: .15 } }",
        "@keyframes rise { from { opacity: 0 } to { opacity: 1 } }",
        "@keyframes odd { 0%, 70%, 100% { opacity: 1 } 80% { opacity: .2 } 90% { opacity: 1 } }",
        ".n { animation: flick 2.4s steps(3) infinite }",
        ".s { animation: rise .7s steps(4) both }",
        ".o { animation: odd 4s 5s infinite }",
    ]
    signal = {}
    for word, top in words:
        left = (cols - len(word) * 10 + 2) // 2
        for i, letter in enumerate(word):
            # W and E: the two initials, and "we".
            initial = (letter == "W") or (letter == "E" and word[i:i + 2] == "EC")
            for r, line in enumerate(FONT[letter]):
                for c, char in enumerate(line):
                    if char == "#":
                        signal[left + i * 10 + c, top + r] = (letter, initial)
    # The deviation: two cells in the bar of the H.
    hs = sorted((r, c) for (c, r), (letter, _) in signal.items() if letter == "H")
    bar = hs[0][0] + 3
    first = min(c for r, c in hs if r == bar)
    odd = {(first + 4, bar): "?", (first + 5, bar): "!"}

    noise = [{} for _ in range(4)]
    for r in range(rows - 2):
        for c in range(cols):
            if (c, r) not in signal and rng.random() < .24:
                rng.choice(noise)[c, r] = rng.choices(".:'+", [6, 3, 2, 1])[0]
    for i, cells in enumerate(noise):
        g.layer(cells, FAINT, "n", f"animation-delay:-{i * .6:.1f}s")

    groups = {}
    for (c, r), (_, initial) in signal.items():
        if (c, r) not in odd:
            groups.setdefault((rng.randrange(9), initial), {})[c, r] = rng.choices("#%@", [8, 1, 1])[0]
    for (i, initial), cells in sorted(groups.items()):
        g.layer(cells, RED if initial else INK, "s", f"animation-delay:{.6 + i * .4:.1f}s")
    g.layer(odd, ORANGE, "o")
    g.layer(write((cols - len(footer)) // 2, rows - 2, footer), DIM)
    g.save(name)


STATIONS = [
    ("VOLTS", [" .-.     .-", "/   \\   /  ", "     '-'   "], "sensors", "RF"),
    ("BITS", [" _   ___   ", "| | |   |  ", "| |_|   |__"], "firmware", "control"),
    ("PACKETS", ["+---+-----+", "|ID | DATA|", "+---+-----+"], "field bus", "wireless"),
    ("MEANING", [". . . . . .", ". . . ! . .", ". . . . . ."], "software", "AI"),
    ("WORDS", [".--------. ", "| hello. | ", "'-v------' "], "people", "stories"),
]


def chain(name, tall):
    """One pulse, five shapes: a station lights up as the pulse reaches it."""
    n, beat = len(STATIONS), 2
    cols, rows = (36, 32) if tall else (80, 12)
    g = Grid(cols, rows, 11, 20, "From volts to words: " + ", ".join(s[0].lower() for s in STATIONS))
    share = 100 / n
    g.css += [
        f"@keyframes red {{ 2%, {share - 2:g}% {{ fill: {RED} }} {share + 2:g}%, 100% {{ fill: var(--rest) }} }}",
        f"@keyframes lit {{ 2%, {share - 2:g}% {{ fill: {INK} }} {share + 2:g}%, 100% {{ fill: var(--rest) }} }}",
        f".red {{ animation: red {n * beat}s infinite }}",
        f".lit {{ animation: lit {n * beat}s infinite }}",
    ]
    for i, (head, art, one, two) in enumerate(STATIONS):
        if tall:
            x, y = 3, 1 + i * 6
            side = {**write(x + 16, y + 2, one), **write(x + 16, y + 3, two)}
            arrow = {**write(x + 5, y + 4, "|"), **write(x + 5, y + 5, "v")} if i < n - 1 else {}
        else:
            x, y = 2 + i * 16, 1
            side = {**write(x, y + 6, one), **write(x, y + 7, two)}
            arrow = write(x + 12, y + 3, "-->") if i < n - 1 else {}
        title, shape, mark = write(x, y, head), {}, {}
        for r, line in enumerate(art):
            for cell, char in write(x, y + (1 if tall else 2) + r, line).items():
                (mark if char == "!" else shape)[cell] = char
        when = f"animation-delay:{i * beat}s;--rest:"
        g.layer(title, INK, "red", when + INK)
        g.layer(shape, DIM, "lit", when + DIM)
        g.layer(arrow, FAINT, "red", when + FAINT)
        g.layer(side, DIM)
        g.layer(mark, ORANGE)
    x, y = (3 if tall else 2), rows - 2
    track = cols - 2 * x
    g.layer(write(x, y, "." * track), FAINT)
    g.css += [
        f"@keyframes run {{ to {{ transform: translateX({(track - 1) * g.cw}px) }} }}",
        f".run {{ animation: run {n * beat}s steps({track - 1}) infinite }}",
    ]
    g.layer({(x, y): "#"}, RED, "run")
    g.save(name)


if __name__ == "__main__":
    banner("banner.svg", [("WAVEECHO", 3)], 88, 15, "2.4 GHz  |  noise floor: acceptable  |  one thing looks odd")
    banner("banner-phone.svg", [("WAVE", 2), ("ECHO", 10)], 44, 21, "2.4 GHz | one thing looks odd")
    chain("volts-to-words.svg", tall=False)
    chain("volts-to-words-phone.svg", tall=True)
