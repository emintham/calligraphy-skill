"""compare OUT.pdf TITLE STEM=LABEL STEM=LABEL ... [--copy STEM=LABEL ...]

Several versions of one work in one document, a row per character: other rubbings, an older attempt, or a later hand's copies (臨).
The first STEM sets the text and the order. With --copy, only the characters that some copy has are shown. Reads chars/.

Characters are matched by their place in the text, not by the character alone: 之 appears dozens of times and each is written
differently. 〻 is skipped, because versions do not all count repeat marks.
"""
import difflib
import sys

import store
import page
from page import cell, font, mm

if len(sys.argv) < 5:
    sys.exit(__doc__)
out, title, *rest = sys.argv[1:]
at = rest.index('--copy') if '--copy' in rest else len(rest)
versions, copies = rest[:at], [w for w in rest[at:] if w != '--copy']
names = [w.partition('=')[::2] for w in versions + copies]
works = [[c for c in store.read(stem)[1] if c.ch != '〻'] for stem, _ in names]
base = ''.join(c.ch for c in works[0])


def match(work):
    """{place in the base text: character}"""
    found = {}
    for i, j, n in difflib.SequenceMatcher(None, base, ''.join(c.ch for c in work), False).get_matching_blocks():
        for k in range(n):
            found[i + k] = j + k
    # A copyist may swap neighbours (然之諾信 for 然諾之信): pair what is left over with the same character close by.
    for j, c in enumerate(work):
        if j in found.values():
            continue
        near = [i for i, used in found.items() if used in (j - 1, j + 1)]
        free = [i for i in range(len(base)) if i not in found and base[i] == c.ch and any(abs(i - n) < 4 for n in near)]
        if free:
            found[free[0]] = j
    return {i: work[j] for i, j in found.items()}


matched = [match(work) for work in works]
for (stem, _), work, found in zip(names, works, matched):
    used = {id(c) for c in found.values()}
    print(f'{stem}: {len(found)} of {len(work)} characters matched. Not shown:', ''.join(c.ch for c in work if id(c) not in used) or 'none')
rows = [i for i in range(len(base)) if not copies or any(i in found for found in matched[len(versions):])]

n = len(names)
SQUARE = mm(min(28, 176 / 2 / n))
GAP, ROW = mm(8), SQUARE + mm(6)
PER = 2 * ((page.HEIGHT - mm(38)) // ROW)      # two blocks a page, the right one first
LEFT, TOP = (page.WIDTH - 2 * n * SQUARE - GAP) // 2, mm(26)


def draw(number):
    sheet, d = page.new()
    d.text((page.WIDTH - LEFT, mm(12)), f'{title}　{number + 1} / {-(-len(rows) // PER)}', font=font(4), fill=90, anchor='rt')
    for block in range(2):
        for k, (stem, label) in enumerate(names):
            x = LEFT + (1 - block) * (n * SQUARE + GAP) + k * SQUARE + SQUARE // 2
            d.text((x, mm(21.5)), label or stem, font=font(3.6, page.BOLD), fill=60, anchor='mm')
    for i, place in enumerate(rows[number * PER:(number + 1) * PER]):
        x, y = LEFT + (1 - i // (PER // 2)) * (n * SQUARE + GAP), TOP + (i % (PER // 2)) * ROW
        for k, found in enumerate(matched):
            page.practice_square(d, x + k * SQUARE, y, SQUARE)
            c = found.get(place)
            if c and (c.canvas < 128).any():
                page.put(sheet, cell(page.as_float(c.canvas), SQUARE, c.crop)[0], x + k * SQUARE, y)
            d.text((x + k * SQUARE + SQUARE // 2, y + SQUARE + mm(2.4)), page.show(base[place]) + (' *' if c and c.bad else ''),
                   font=font(3.2), fill=90, anchor='mm')
    return sheet


page.save([lambda i=i: draw(i) for i in range(-(-len(rows) // PER))], out)
